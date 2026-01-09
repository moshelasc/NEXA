from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from uuid import UUID
from typing import Optional
import re

from app.auth.models import User, Tenant, Membership
from app.auth.schemas import UserCreate, TenantCreate
from app.utils.security import hash_password, verify_password


def generate_slug(name: str) -> str:
    """Generate URL-friendly slug from name."""
    slug = name.lower()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_user_with_tenant(
        self,
        user_data: UserCreate,
        tenant_name: Optional[str] = None
    ) -> tuple[User, Tenant, Membership]:
        """
        Create a new user with their personal tenant.
        
        Args:
            user_data: User registration data
            tenant_name: Optional tenant name (defaults to user's name)
        
        Returns:
            Tuple of (User, Tenant, Membership)
        
        Raises:
            ValueError: If email already exists
        """
        # Check if user exists
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none():
            raise ValueError("Email already registered")
        
        # Create user
        user = User(
            email=user_data.email,
            password_hash=hash_password(user_data.password),
            full_name=user_data.full_name,
            email_verified=False,
            is_active=True,
        )
        self.db.add(user)
        await self.db.flush()  # Get user.id
        
        # Create personal tenant
        tenant_name = tenant_name or f"{user_data.full_name}'s Workspace"
        base_slug = generate_slug(tenant_name)
        
        # Ensure unique slug
        slug = base_slug
        counter = 1
        while True:
            result = await self.db.execute(
                select(Tenant).where(Tenant.slug == slug)
            )
            if not result.scalar_one_or_none():
                break
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        tenant = Tenant(
            name=tenant_name,
            slug=slug,
            type='personal',
            is_active=True,
            settings={}
        )
        self.db.add(tenant)
        await self.db.flush()  # Get tenant.id
        
        # Create owner membership
        membership = Membership(
            user_id=user.id,
            tenant_id=tenant.id,
            role='owner',
            is_active=True,
            accepted_at=None,  # Auto-accepted for owner
        )
        self.db.add(membership)
        
        await self.db.commit()
        await self.db.refresh(user)
        await self.db.refresh(tenant)
        await self.db.refresh(membership)
        
        return user, tenant, membership
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user by email and password.
        
        Args:
            email: User email
            password: Plain text password
        
        Returns:
            User if authenticated, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.email == email, User.is_active == True)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        return user
    
    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_tenants(self, user_id: UUID) -> list[tuple[Tenant, Membership]]:
        """Get all tenants for a user."""
        result = await self.db.execute(
            select(Tenant, Membership)
            .join(Membership, Membership.tenant_id == Tenant.id)
            .where(
                Membership.user_id == user_id,
                Membership.is_active == True,
                Tenant.is_active == True
            )
            .order_by(Membership.created_at)
        )
        return result.all()
