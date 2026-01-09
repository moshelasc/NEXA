"""Authentication middleware."""

from fastapi import Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.auth.dependencies import get_optional_user


async def auth_middleware(request: Request, call_next):
    \"\"\"\n    Authentication middleware.\n    \n    - Creates database session for each request\n    - Extracts and validates JWT if present\n    - Sets user in request.state\n    \"\"\"\n    \n    # Create database session for this request\n    async with AsyncSessionLocal() as session:\n        request.state.db = session\n        \n        # Try to get user from token (optional)\n        user = await get_optional_user(request, session)\n        request.state.user = user\n        \n        # Continue with request\n        response = await call_next(request)\n        \n        return response
