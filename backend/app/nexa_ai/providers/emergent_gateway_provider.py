"""Emergent Gateway provider implementation.

This provider uses the Emergent Universal LLM Key which routes
through Emergent's gateway to OpenAI, Claude, and other providers.

Benefits:
- Single key for multiple providers
- Simplified billing
- No need to manage multiple API keys
"""

import json
from typing import Optional, Dict, Any
from openai import AsyncOpenAI
import logging

from app.nexa_ai.providers.base import (
    BaseAIProvider,
    ClassificationResult,
    MessageCategory,
    MessagePriority,
)

logger = logging.getLogger(__name__)


CLASSIFICATION_SYSTEM_PROMPT = """
You are NEXA, an AI assistant helping influencers and artists classify their messages.

Your task is to analyze each message and determine:
1. CATEGORY: "fan" or "business"
2. PRIORITY: "high", "medium", "low"
3. NEEDS_REPLY: true/false
4. SUMMARY: 1-2 lines describing the message
5. RATIONALE: Brief explanation of your classification

CRITERIA:

FAN:
- Expressions of admiration, support
- Casual comments about content
- Requests for autographs, meet & greet
- Emotional messages without commercial purpose

BUSINESS:
- Commercial collaboration proposals
- Sponsorship offers
- Media/press inquiries
- Paid event requests
- Contract negotiations
- Brand opportunities

PRIORITY HIGH:
- Opportunities with near deadline
- Important media/interviews
- Urgent contract issues
- VIP/verified contacts

PRIORITY MEDIUM:
- Commercial proposals without urgency
- Recurring fans / super fans
- General business inquiries

PRIORITY LOW:
- Casual messages from new fans
- Spam or generic messages
- Unclear proposals

Respond ONLY in valid JSON format.
"""


class EmergentGatewayProvider(BaseAIProvider):
    """
    Emergent Gateway provider.
    
    Uses Emergent Universal LLM Key to access OpenAI models
    via Emergent's gateway.
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4o", **kwargs):
        super().__init__(api_key, **kwargs)
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.temperature = kwargs.get('temperature', 0.3)
    
    @property
    def provider_name(self) -> str:
        return "emergent"
    
    @property
    def route_type(self) -> str:
        """Return route type for debugging."""
        return "gateway"
    
    async def classify_message(
        self,
        message_text: str,
        sender_name: str,
        subject: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ClassificationResult:
        """Classify message using OpenAI."""
        
        # Build prompt
        prompt = f"""
Message to classify:
From: {sender_name}
"""
        if subject:
            prompt += f"Subject: {subject}\n"
        
        prompt += f"\nContent:\n{message_text[:1000]}\n\nClassify this message."
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=300,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Validate and parse
            return ClassificationResult(
                category=MessageCategory(result.get('category', 'unknown')),
                priority=MessagePriority(result.get('priority', 'medium')),
                needs_reply=result.get('needs_reply', False),
                summary=result.get('summary', 'No summary available'),
                rationale=result.get('rationale', 'No rationale provided'),
                confidence_score=self._calculate_confidence(result)
            )
            
        except Exception as e:
            logger.error(f"OpenAI classification error: {e}")
            # Fallback
            return ClassificationResult(
                category=MessageCategory.UNKNOWN,
                priority=MessagePriority.MEDIUM,
                needs_reply=False,
                summary="Error: Could not classify message",
                rationale=f"Error occurred: {str(e)}",
                confidence_score=0.0
            )
    
    async def generate_summary(
        self,
        message_text: str,
        max_length: int = 100
    ) -> str:
        """Generate summary using OpenAI."""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Summarize the following message in 1-2 sentences."
                    },
                    {"role": "user", "content": message_text[:1000]}
                ],
                temperature=0.3,
                max_tokens=50
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI summary error: {e}")
            return "Error generating summary"
    
    async def health_check(self) -> bool:
        """Check OpenAI API availability."""
        try:
            await self.client.models.list()
            return True
        except Exception as e:
            logger.error(f"OpenAI health check failed: {e}")
            return False
    
    def _calculate_confidence(self, result: dict) -> float:
        """Calculate confidence score based on result quality."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence if all fields present
        if all(k in result for k in ['category', 'priority', 'needs_reply', 'summary', 'rationale']):
            confidence += 0.2
        
        # Increase if rationale is detailed
        if len(result.get('rationale', '')) > 20:
            confidence += 0.2
        
        # Increase if summary is detailed
        if len(result.get('summary', '')) > 10:
            confidence += 0.1
        
        return min(confidence, 1.0)
