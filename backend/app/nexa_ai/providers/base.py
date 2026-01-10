"""Base AI Provider interface."""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from enum import Enum


class MessageCategory(str, Enum):
    """Message category."""
    FAN = "fan"
    BUSINESS = "business"
    UNKNOWN = "unknown"


class MessagePriority(str, Enum):
    """Message priority."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ClassificationResult(BaseModel):
    """Result of message classification."""
    category: MessageCategory
    priority: MessagePriority
    needs_reply: bool
    summary: str
    rationale: str
    confidence_score: float = 0.0


class AIResponse(BaseModel):
    """Generic AI response."""
    content: str
    model: str
    tokens_used: int
    metadata: Dict[str, Any] = {}


class BaseAIProvider(ABC):
    """
    Base class for AI providers.
    
    All providers (OpenAI, Claude, Emergent) implement this interface.
    This allows NEXA to switch providers transparently.
    """
    
    def __init__(self, api_key: str, **kwargs):
        self.api_key = api_key
        self.config = kwargs
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Name of the provider (openai, claude, emergent)."""
        pass
    
    @abstractmethod
    async def classify_message(
        self,
        message_text: str,
        sender_name: str,
        subject: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ClassificationResult:
        """
        Classify a message.
        
        Args:
            message_text: Content of the message
            sender_name: Name of the sender
            subject: Subject line (for emails)
            context: Additional context (conversation history, user preferences)
        
        Returns:
            ClassificationResult with category, priority, summary
        """
        pass
    
    @abstractmethod
    async def generate_summary(
        self,
        message_text: str,
        max_length: int = 100
    ) -> str:
        """
        Generate a brief summary of a message.
        
        Args:
            message_text: Content to summarize
            max_length: Max length in characters
        
        Returns:
            Summary string
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if provider is available.
        
        Returns:
            True if provider is healthy
        """
        pass
