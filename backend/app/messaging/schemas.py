"""Messaging schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


# ================================================================
# MESSAGE SCHEMAS
# ================================================================

class MessageResponse(BaseModel):
    """Response schema for message."""
    id: UUID
    tenant_id: UUID
    source: str
    external_id: str
    
    # Sender
    sender_name: Optional[str]
    sender_email: Optional[str]
    sender_username: Optional[str]
    
    # Content
    subject: Optional[str]
    body_text: str
    
    # Timestamps
    sent_at: datetime
    received_at: datetime
    
    # State
    is_read: bool
    is_archived: bool
    is_from_user: bool
    
    # Attachments
    attachments: List[Dict[str, Any]] = []
    
    # Classification (if available)
    classification: Optional['ClassificationResponse'] = None
    
    class Config:
        from_attributes = True


class MessageListResponse(BaseModel):
    """Paginated message list response."""
    items: List[MessageResponse]
    total: int
    page: int
    page_size: int
    has_next: bool


# ================================================================
# CLASSIFICATION SCHEMAS
# ================================================================

class ClassificationResponse(BaseModel):
    """Response schema for classification."""
    id: UUID
    message_id: UUID
    category: str
    priority: str
    needs_reply: bool
    summary: Optional[str]
    rationale: Optional[str]
    confidence_score: Optional[float]
    is_manual_override: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReclassifyRequest(BaseModel):
    """Request to reclassify a message."""
    category: str = Field(..., pattern="^(fan|business|unknown)$")
    priority: Optional[str] = Field(None, pattern="^(high|medium|low)$")
    comment: Optional[str] = None


# ================================================================
# INTEGRATION SCHEMAS
# ================================================================

class IntegrationResponse(BaseModel):
    """Response schema for integration."""
    id: UUID
    tenant_id: UUID
    provider: str
    provider_account_email: Optional[str]
    is_active: bool
    last_sync_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ================================================================
# INBOX FILTERS
# ================================================================

class InboxFilters(BaseModel):
    """Filters for inbox queries."""
    tab: Optional[str] = "all"  # 'all', 'fans', 'business', 'needs_reply'
    source: Optional[str] = None  # Filter by source
    is_read: Optional[bool] = None
    is_archived: Optional[bool] = False
    search: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# Forward reference
MessageResponse.model_rebuild()
