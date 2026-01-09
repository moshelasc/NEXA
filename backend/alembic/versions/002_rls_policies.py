"""Add RLS policies (fail-closed)

Revision ID: 002_rls_policies
Revises: 001_initial
Create Date: 2025-01-09 20:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '002_rls_policies'
down_revision = '001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Note: RLS policies will be applied to tenant-scoped tables
    # For now, we only have users, tenants, and memberships
    # Memberships needs RLS since it's tenant-scoped
    
    # Enable RLS on memberships table
    op.execute("""
        ALTER TABLE memberships ENABLE ROW LEVEL SECURITY;
    """)
    
    # Create RESTRICTIVE policy for memberships (fail-closed)
    # Users can only see memberships for tenants they belong to
    op.execute("""
        CREATE POLICY memberships_tenant_isolation ON memberships
            AS RESTRICTIVE
            FOR ALL
            USING (
                -- Allow if user is querying their own memberships
                user_id = (SELECT id FROM users WHERE id = CAST(current_setting('app.current_user_id', TRUE) AS uuid))
                OR
                -- Allow if user has membership in the tenant being queried
                tenant_id IN (
                    SELECT tenant_id FROM memberships
                    WHERE user_id = CAST(current_setting('app.current_user_id', TRUE) AS uuid)
                    AND is_active = true
                )
            );
    """)
    
    # Create policy for superadmin bypass
    op.execute("""
        CREATE POLICY memberships_superadmin_bypass ON memberships
            FOR ALL
            USING (
                CAST(current_setting('app.superadmin_mode', TRUE) AS boolean) = TRUE
            );
    """)
    
    # Add trigger to auto-update updated_at column
    op.execute("""
        CREATE TRIGGER update_users_updated_at
            BEFORE UPDATE ON users
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)
    
    op.execute("""
        CREATE TRIGGER update_tenants_updated_at
            BEFORE UPDATE ON tenants
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)
    
    op.execute("""
        CREATE TRIGGER update_memberships_updated_at
            BEFORE UPDATE ON memberships
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)


def downgrade() -> None:
    # Drop triggers
    op.execute("DROP TRIGGER IF EXISTS update_memberships_updated_at ON memberships;")
    op.execute("DROP TRIGGER IF EXISTS update_tenants_updated_at ON tenants;")
    op.execute("DROP TRIGGER IF EXISTS update_users_updated_at ON users;")
    
    # Drop policies
    op.execute("DROP POLICY IF EXISTS memberships_superadmin_bypass ON memberships;")
    op.execute("DROP POLICY IF EXISTS memberships_tenant_isolation ON memberships;")
    
    # Disable RLS
    op.execute("ALTER TABLE memberships DISABLE ROW LEVEL SECURITY;")
