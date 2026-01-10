"""NEXA AI Engine - Unified interface for AI operations."""

import logging
from typing import Optional, Dict, Any
from uuid import UUID

from app.nexa_ai.providers.base import BaseAIProvider, ClassificationResult
from app.nexa_ai.providers.emergent_gateway_provider import EmergentGatewayProvider
from app.config import settings

logger = logging.getLogger(__name__)


class NexaAIEngine:
    """
    NEXA AI Engine - Unified AI interface.
    
    This is the ONLY interface that services should use.
    Provider selection is internal and transparent.
    
    Benefits:
    - Single API for all AI operations
    - Provider can be changed per tenant
    - Easy to add new providers
    - Fallback mechanisms
    """
    
    def __init__(
        self,
        provider: Optional[str] = None,
        tenant_settings: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize NEXA AI Engine.
        
        Args:
            provider: Provider name (openai, claude, emergent) or None for auto
            tenant_settings: Tenant-specific settings (overrides defaults)
        """
        self.tenant_settings = tenant_settings or {}
        self._provider = self._initialize_provider(provider)
    
    def _initialize_provider(self, provider: Optional[str] = None) -> BaseAIProvider:
        """Initialize AI provider based on config."""
        
        # Determine which provider to use
        # Priority: explicit parameter > tenant settings > global settings
        provider_name = (
            provider or
            self.tenant_settings.get('llm', {}).get('provider') or
            settings.DEFAULT_AI_PROVIDER
        )
        
        # Get API key for provider
        api_key = self._get_api_key(provider_name)
        
        # Get model config
        model = self.tenant_settings.get('llm', {}).get('model', settings.OPENAI_MODEL)
        
        # Initialize provider
        if provider_name == 'emergent':
            # Emergent Gateway (uses universal key)
            return EmergentGatewayProvider(
                api_key=api_key,
                model=model,
                temperature=settings.OPENAI_TEMPERATURE
            )
        elif provider_name == 'openai':
            # Direct OpenAI (if OPENAI_API_KEY is set)
            if not settings.OPENAI_API_KEY:
                logger.warning("OPENAI_API_KEY not set, falling back to Emergent Gateway")
                return EmergentGatewayProvider(api_key=settings.EMERGENT_LLM_KEY)
            # TODO: Implement direct OpenAI provider
            logger.warning("Direct OpenAI not yet implemented, using Emergent Gateway")
            return EmergentGatewayProvider(api_key=settings.EMERGENT_LLM_KEY)
        elif provider_name == 'claude':
            # Direct Claude (if ANTHROPIC_API_KEY is set)
            if not settings.ANTHROPIC_API_KEY:
                logger.warning("ANTHROPIC_API_KEY not set, falling back to Emergent Gateway")
                return EmergentGatewayProvider(api_key=settings.EMERGENT_LLM_KEY)
            # TODO: Implement Claude provider
            logger.warning("Claude provider not yet implemented, using Emergent Gateway")
            return EmergentGatewayProvider(api_key=settings.EMERGENT_LLM_KEY)
        else:
            logger.warning(f"Unknown provider {provider_name}, using Emergent Gateway")
            return EmergentGatewayProvider(api_key=settings.EMERGENT_LLM_KEY)
    
    def _get_api_key(self, provider: str) -> str:
        """Get API key for provider."""
        if provider == 'openai':
            return settings.EMERGENT_LLM_KEY  # Using Emergent universal key
        elif provider == 'claude':
            return settings.EMERGENT_LLM_KEY
        elif provider == 'emergent':
            return settings.EMERGENT_LLM_KEY
        else:
            return settings.EMERGENT_LLM_KEY
    
    async def classify_message(
        self,
        message_text: str,
        sender_name: str,
        subject: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ClassificationResult:
        """
        Classify a message using NEXA.
        
        This is the main classification method that services should call.
        Provider is abstracted away.
        
        Args:
            message_text: Message content
            sender_name: Sender name
            subject: Subject (for emails)
            context: Additional context
        
        Returns:
            ClassificationResult
        """
        try:
            result = await self._provider.classify_message(
                message_text=message_text,
                sender_name=sender_name,
                subject=subject,
                context=context
            )
            
            logger.info(
                f"NEXA classified message: category={result.category}, "
                f"priority={result.priority}, provider={self._provider.provider_name}"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"NEXA classification error: {e}")
            raise
    
    async def generate_summary(
        self,
        message_text: str,
        max_length: int = 100
    ) -> str:
        """
        Generate summary using NEXA.
        
        Args:
            message_text: Text to summarize
            max_length: Max length
        
        Returns:
            Summary string
        """
        return await self._provider.generate_summary(message_text, max_length)
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check NEXA health.
        
        Returns:
            Status dict with provider and route info
        """
        is_healthy = await self._provider.health_check()
        
        route_type = getattr(self._provider, 'route_type', 'direct')
        
        return {
            "status": "healthy" if is_healthy else "unhealthy",
            "provider": self._provider.provider_name,
            "route": route_type,  # "gateway" or "direct"
            "message": "NEXA AI Engine operational" if is_healthy else "Provider unavailable"
        }
    
    @property
    def current_provider(self) -> str:
        """Get current provider name (for debugging)."""
        return self._provider.provider_name
