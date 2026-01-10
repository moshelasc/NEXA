"""Core messaging models."""

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, DECIMAL
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base


class Integration(Base):
    """Integration model - OAuth connections to external services."""
    
    __tablename__ = "integrations"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Tenant (multi-tenant isolation)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Connected by
    connected_by_user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    
    # Provider info
    provider = Column(String(50), nullable=False)  # 'gmail', 'instagram', 'facebook', 'whatsapp_business'
    provider_account_id = Column(String(255), nullable=False)
    provider_account_email = Column(String(255), nullable=True)
    
    # OAuth tokens (ENCRYPTED)
    access_token_encrypted = Column(Text, nullable=False)
    refresh_token_encrypted = Column(Text, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
    
    # Scopes
    scopes = Column(JSON, default=[], nullable=False)
    
    # State
    is_active = Column(Boolean, default=True, index=True)
    last_sync_at = Column(DateTime, nullable=True)
    sync_cursor = Column(Text, nullable=True)  # For incremental sync
    
    # Metadata (platform-specific data, including platform_account_id for webhooks)
    metadata = Column(JSON, default={}, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    conversations = relationship("Conversation", back_populates="integration", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="integration")
    
    __table_args__ = (
        {'schema': None},
    )
    
    def __repr__(self):
        return f"<Integration {self.provider} for tenant={self.tenant_id}>"


class Conversation(Base):
    """Conversation/Thread model."""
    
    __tablename__ = "conversations"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Tenant (multi-tenant isolation)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Integration
    integration_id = Column(UUID(as_uuid=True), ForeignKey('integrations.id', ondelete='CASCADE'), nullable=False)
    
    # Source
    source = Column(String(50), nullable=False)  # 'gmail', 'instagram', etc.
    external_thread_id = Column(String(255), nullable=True)  # Platform's thread ID
    
    # Participant (the other person)
    participant_name = Column(String(255), nullable=True)
    participant_email = Column(String(255), nullable=True)
    participant_username = Column(String(255), nullable=True)
    participant_platform_id = Column(String(255), nullable=True)
    
    # Stats
    last_message_at = Column(DateTime, nullable=True)
    message_count = Column(Integer, default=0, nullable=False)
    unread_count = Column(Integer, default=0, nullable=False)
    
    # State
    is_archived = Column(Boolean, default=False, nullable=False)
    
    # Metadata
    metadata = Column(JSON, default={}, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    integration = relationship("Integration", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    
    __table_args__ = (
        {'schema': None},
    )
    
    def __repr__(self):
        return f"<Conversation {self.source} with {self.participant_name}>"


class Message(Base):
    """Unified message model - messages from all sources."""
    
    __tablename__ = "messages"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Tenant (multi-tenant isolation)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Relationships
    conversation_id = Column(UUID(as_uuid=True), ForeignKey('conversations.id', ondelete='CASCADE'), nullable=True)
    integration_id = Column(UUID(as_uuid=True), ForeignKey('integrations.id', ondelete='SET NULL'), nullable=True)
    
    # Source
    source = Column(String(50), nullable=False, index=True)  # 'gmail', 'instagram', etc.
    external_id = Column(String(500), nullable=False)  # Platform's message ID
    
    # Sender
    sender_name = Column(String(255), nullable=True)
    sender_email = Column(String(255), nullable=True)
    sender_username = Column(String(255), nullable=True)
    sender_platform_id = Column(String(255), nullable=True)
    
    # Recipient
    recipient_name = Column(String(255), nullable=True)
    recipient_email = Column(String(255), nullable=True)
    recipient_username = Column(String(255), nullable=True)
    
    # Content
    subject = Column(Text, nullable=True)
    body_text = Column(Text, nullable=False)
    body_html = Column(Text, nullable=True)
    
    # Timestamps
    sent_at = Column(DateTime, nullable=False, index=True)
    received_at = Column(DateTime, nullable=False)
    
    # Direction
    is_from_user = Column(Boolean, default=False, nullable=False)  # Did user send this?
    
    # Attachments
    attachments = Column(JSON, default=[], nullable=False)
    
    # Platform-specific data
    platform_metadata = Column(JSON, default={}, nullable=False)
    
    # State
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    is_archived = Column(Boolean, default=False, nullable=False)
    
    # Thread/Reply
    is_reply = Column(Boolean, default=False, nullable=False)
    reply_to_message_id = Column(UUID(as_uuid=True), ForeignKey('messages.id'), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    integration = relationship("Integration", back_populates="messages")
    classification = relationship("Classification", back_populates="message", uselist=False)
    
    __table_args__ = (
        {'schema': None},
    )
    
    def __repr__(self):
        return f"<Message {self.source} from {self.sender_name}>"


class Classification(Base):
    """AI classification results for messages."""
    
    __tablename__ = "classifications"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Relationships
    message_id = Column(UUID(as_uuid=True), ForeignKey('messages.id', ondelete='CASCADE'), unique=True, nullable=False)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Classification
    category = Column(String(50), nullable=False, index=True)  # 'fan', 'business', 'unknown'
    priority = Column(String(50), nullable=False, index=True)  # 'high', 'medium', 'low'
    needs_reply = Column(Boolean, default=False, nullable=False, index=True)
    
    # AI output
    summary = Column(Text, nullable=True)
    rationale = Column(Text, nullable=True)
    
    # Metadata
    confidence_score = Column(DECIMAL(3, 2), nullable=True)  # 0.00 to 1.00
    ai_model_version = Column(String(50), nullable=True)
    ai_provider = Column(String(50), nullable=True)  # 'openai', 'claude', 'emergent'
    
    # Manual override
    is_manual_override = Column(Boolean, default=False, nullable=False)
    overridden_by_user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    overridden_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    message = relationship("Message", back_populates="classification")
    
    __table_args__ = (
        {'schema': None},
    )
    
    def __repr__(self):
        return f"<Classification {self.category}/{self.priority} for message={self.message_id}>"


class AuditLog(Base):
    """Audit log for tracking actions."""
    
    __tablename__ = "audit_logs"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Tenant (can be null for system actions)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=True, index=True)
    
    # User (can be null for system actions)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    
    # Action
    action = Column(String(100), nullable=False, index=True)  # 'LOGIN', 'CONNECT_INTEGRATION', etc.
    resource_type = Column(String(50), nullable=True)  # 'user', 'integration', 'message'
    resource_id = Column(UUID(as_uuid=True), nullable=True)
    
    # Request info
    ip_address = Column(String(45), nullable=True)  # IPv6 max length
    user_agent = Column(Text, nullable=True)
    
    # Details
    details = Column(JSON, default={}, nullable=False)
    
    # Impersonation
    impersonated_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    __table_args__ = (
        {'schema': None},
    )
    
    def __repr__(self):
        return f"<AuditLog {self.action} by user={self.user_id}>"
