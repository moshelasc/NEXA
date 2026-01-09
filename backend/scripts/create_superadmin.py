"""Create initial superadmin user."""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.auth.models import User, Tenant, Membership
from app.utils.security import hash_password
from uuid import uuid4
from datetime import datetime


async def create_superadmin():
    """Create initial superadmin user if not exists."""
    
    async with AsyncSessionLocal() as db:
        # Check if superadmin already exists
        result = await db.execute(
            select(User).where(User.is_superadmin == True)
        )
        if result.scalar_one_or_none():
            print("✅ Superadmin already exists")
            return
        
        # Create superadmin user
        superadmin = User(
            id=uuid4(),
            email="admin@nexa.app",
            password_hash=hash_password("admin123"),  # CHANGE IN PRODUCTION!
            full_name="NEXA Admin",
            is_superadmin=True,
            superadmin_granted_at=datetime.utcnow(),
            email_verified=True,
            is_active=True,
        )
        db.add(superadmin)
        await db.flush()
        
        # Create admin tenant
        admin_tenant = Tenant(
            id=uuid4(),
            name="NEXA Admin",
            slug="nexa-admin",
            type="agency",
            is_active=True,
            settings={}
        )
        db.add(admin_tenant)
        await db.flush()
        
        # Create owner membership
        membership = Membership(
            id=uuid4(),
            user_id=superadmin.id,
            tenant_id=admin_tenant.id,
            role="owner",
            is_active=True,
        )
        db.add(membership)
        
        await db.commit()
        
        print("✅ Superadmin created successfully!")
        print("📧 Email: admin@nexa.app")
        print("🔑 Password: admin123")
        print("⚠️  IMPORTANT: Change password in production!")


if __name__ == "__main__":
    asyncio.run(create_superadmin())
