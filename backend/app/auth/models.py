from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base


class User(Base):
    """User model - individuals who can belong to multiple tenants."""
    
    __tablename__ = "users"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Auth
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Profile
    full_name = Column(String(255), nullable=False)
    avatar_url = Column(Text, nullable=True)
    
    # GLOBAL ROLE (for NEXA team only)
    is_superadmin = Column(Boolean, default=False, index=True)
    superadmin_granted_at = Column(DateTime, nullable=True)
    superadmin_granted_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    
    # Auth state
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    last_login_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    memberships = relationship("Membership", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.email}>"


class Tenant(Base):
    """Tenant model - organizations/accounts."""
    
    __tablename__ = "tenants"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Identity
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    
    # Type
    type = Column(String(50), nullable=False, default='personal')  # 'personal', 'team', 'agency'
    
    # Settings
    settings = Column(JSON, default={}, nullable=False)
    
    # State
    is_active = Column(Boolean, default=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    
    # Relationships
    memberships = relationship("Membership", back_populates="tenant", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Tenant {self.name} ({self.slug})>"


class Membership(Base):
    """Membership model - users ↔ tenants with roles."""
    
    __tablename__ = "memberships"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign keys
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Role
    role = Column(String(50), nullable=False)  # 'owner', 'admin', 'member', 'viewer'
    
    # Permissions (for fine-grained control)
    permissions = Column(JSON, default={}, nullable=False)
    
    # State
    is_active = Column(Boolean, default=True, index=True)
    
    # Invitation tracking
    invited_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    invited_at = Column(DateTime, nullable=True)
    accepted_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="memberships")
    tenant = relationship("Tenant", back_populates="memberships")
    
    # Unique constraint: one user can have one role per tenant
    __table_args__ = (
        {'schema': None},
    )
    
    def __repr__(self):
        return f"<Membership user={self.user_id} tenant={self.tenant_id} role={self.role}>"
