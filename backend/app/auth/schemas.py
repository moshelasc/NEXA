from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID
import re


# ================================================================
# USER SCHEMAS
# ================================================================

class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=255)
    
    @field_validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: UUID
    email: str
    full_name: str
    avatar_url: Optional[str] = None
    is_superadmin: bool = False
    email_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """Schema for user update."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    avatar_url: Optional[str] = None


# ================================================================
# TENANT SCHEMAS
# ================================================================

class TenantCreate(BaseModel):
    """Schema for tenant creation."""
    name: str = Field(..., min_length=2, max_length=255)
    type: str = Field(default='personal')  # 'personal', 'team', 'agency'
    
    @field_validator('type')
    def validate_type(cls, v):
        if v not in ['personal', 'team', 'agency']:
            raise ValueError('Type must be personal, team, or agency')
        return v


class TenantResponse(BaseModel):
    """Schema for tenant response."""
    id: UUID
    name: str
    slug: str
    type: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TenantUpdate(BaseModel):
    """Schema for tenant update."""
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    settings: Optional[Dict[str, Any]] = None


# ================================================================
# MEMBERSHIP SCHEMAS
# ================================================================

class MembershipResponse(BaseModel):
    """Schema for membership response."""
    id: UUID
    user_id: UUID
    tenant_id: UUID
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class MemberInvite(BaseModel):
    """Schema for inviting a member to tenant."""
    email: EmailStr
    role: str = Field(default='member')
    
    @field_validator('role')
    def validate_role(cls, v):
        if v not in ['owner', 'admin', 'member', 'viewer']:
            raise ValueError('Role must be owner, admin, member, or viewer')
        return v


# ================================================================
# AUTH SCHEMAS
# ================================================================

class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefresh(BaseModel):
    """Schema for token refresh."""
    refresh_token: str
