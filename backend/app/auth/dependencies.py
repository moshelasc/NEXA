from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from uuid import UUID
from typing import Optional
from contextvars import ContextVar

from app.database import get_db
from app.auth.models import User, Tenant, Membership
from app.utils.security import verify_access_token

# Context variables for tenant isolation
current_tenant_id: ContextVar[Optional[UUID]] = ContextVar('current_tenant_id', default=None)
current_user: ContextVar[Optional[User]] = ContextVar('current_user', default=None)
current_membership: ContextVar[Optional[Membership]] = ContextVar('current_membership', default=None)

# Security scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Extract and validate user from JWT token.
    
    Returns:
        User object if authenticated
    
    Raises:
        HTTPException: If token is invalid or user not found
    """
    try:
        token = credentials.credentials
        payload = verify_access_token(token)
        user_id = UUID(payload.get("sub"))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    result = await db.execute(
        select(User).where(User.id == user_id, User.is_active == True)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user


async def get_current_tenant(request: Request) -> Tenant:
    """
    Get current tenant from request state (set by middleware).
    
    Returns:
        Tenant object
    
    Raises:
        HTTPException: If tenant context not set
    """
    tenant = getattr(request.state, 'tenant', None)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=\"Tenant context not set\"
        )
    return tenant


async def get_current_membership(request: Request) -> Membership:
    """
    Get current user's membership in this tenant.
    
    Returns:
        Membership object
    
    Raises:
        HTTPException: If membership context not set
    """
    membership = getattr(request.state, 'membership', None)
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Membership context not set"
        )
    return membership


def require_permission(permission: str):
    """
    Dependency to check if current user has specific permission in tenant.
    
    Usage:
        @router.post("/tenants/{tenant_id}/integrations")
        async def connect_integration(
            ...,
            _: None = Depends(require_permission("connect_integrations"))
        ):
    """
    from app.auth.permissions import check_permission
    
    async def permission_checker(
        membership: Membership = Depends(get_current_membership)
    ):
        if not check_permission(membership.role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission}' required"
            )
    
    return Depends(permission_checker)


async def require_superadmin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to require superadmin access.
    
    Returns:
        User if superadmin
    
    Raises:
        HTTPException: If user is not superadmin
    """
    if not current_user.is_superadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Superadmin access required"
        )
    return current_user


async def get_optional_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    Get user from token if present, otherwise return None.
    Useful for endpoints that work with or without auth.
    """
    try:
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return None
        
        token = auth_header.replace("Bearer ", "")
        payload = verify_access_token(token)
        user_id = UUID(payload.get("sub"))
        
        result = await db.execute(
            select(User).where(User.id == user_id, User.is_active == True)
        )
        return result.scalar_one_or_none()
    except:
        return None
