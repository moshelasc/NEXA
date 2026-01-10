"""RLS policies for messaging tables (fail-closed)

Revision ID: 004_rls_messaging
Revises: 003_messaging
Create Date: 2025-01-09 21:30:00.000000

"""
from alembic import op

# revision identifiers, used by Alembic.
revision = '004_rls_messaging'
down_revision = '003_messaging'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Enable RLS on messaging tables with FAIL-CLOSED policies.
    
    CRITICAL: All policies are RESTRICTIVE, meaning they MUST pass.
    Without app.current_tenant_id set, queries return 0 rows.
    """
    
    # ================================================================
    # INTEGRATIONS
    # ================================================================
    op.execute("ALTER TABLE integrations ENABLE ROW LEVEL SECURITY;")
    
    op.execute("""
        CREATE POLICY integrations_tenant_isolation ON integrations
            AS RESTRICTIVE
            FOR ALL
            USING (
                tenant_id = CAST(current_setting('app.current_tenant_id', TRUE) AS uuid)
                AND current_setting('app.current_tenant_id', TRUE) IS NOT NULL
                AND current_setting('app.current_tenant_id', TRUE) != ''
            );
    """)
    
    # Superadmin bypass
    op.execute("""
        CREATE POLICY integrations_superadmin_bypass ON integrations
            FOR ALL
            USING (
                CAST(current_setting('app.superadmin_mode', TRUE) AS boolean) = TRUE
            );
    """)
    
    # ================================================================
    # CONVERSATIONS
    # ================================================================
    op.execute("ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;")
    
    op.execute("""
        CREATE POLICY conversations_tenant_isolation ON conversations
            AS RESTRICTIVE
            FOR ALL
            USING (
                tenant_id = CAST(current_setting('app.current_tenant_id', TRUE) AS uuid)
                AND current_setting('app.current_tenant_id', TRUE) IS NOT NULL
                AND current_setting('app.current_tenant_id', TRUE) != ''
            );
    """)
    
    # Superadmin bypass
    op.execute("""
        CREATE POLICY conversations_superadmin_bypass ON conversations
            FOR ALL
            USING (
                CAST(current_setting('app.superadmin_mode', TRUE) AS boolean) = TRUE
            );
    """)
    
    # ================================================================
    # MESSAGES (MOST CRITICAL)
    # ================================================================
    op.execute("ALTER TABLE messages ENABLE ROW LEVEL SECURITY;")
    
    op.execute("""
        CREATE POLICY messages_tenant_isolation ON messages
            AS RESTRICTIVE
            FOR ALL
            USING (
                tenant_id = CAST(current_setting('app.current_tenant_id', TRUE) AS uuid)
                AND current_setting('app.current_tenant_id', TRUE) IS NOT NULL
                AND current_setting('app.current_tenant_id', TRUE) != ''
            );
    """)
    
    # Superadmin bypass
    op.execute("""
        CREATE POLICY messages_superadmin_bypass ON messages
            FOR ALL
            USING (
                CAST(current_setting('app.superadmin_mode', TRUE) AS boolean) = TRUE
            );
    """)
    
    # ================================================================
    # CLASSIFICATIONS
    # ================================================================
    op.execute("ALTER TABLE classifications ENABLE ROW LEVEL SECURITY;")
    
    op.execute("""
        CREATE POLICY classifications_tenant_isolation ON classifications
            AS RESTRICTIVE
            FOR ALL
            USING (
                tenant_id = CAST(current_setting('app.current_tenant_id', TRUE) AS uuid)
                AND current_setting('app.current_tenant_id', TRUE) IS NOT NULL
                AND current_setting('app.current_tenant_id', TRUE) != ''
            );
    """)
    
    # Superadmin bypass
    op.execute("""
        CREATE POLICY classifications_superadmin_bypass ON classifications
            FOR ALL
            USING (
                CAST(current_setting('app.superadmin_mode', TRUE) AS boolean) = TRUE
            );
    """)
    
    # ================================================================
    # AUDIT_LOGS
    # ================================================================
    op.execute("ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;")
    
    # Audit logs can be tenant-specific OR system-wide (tenant_id = NULL)
    op.execute("""
        CREATE POLICY audit_logs_tenant_isolation ON audit_logs
            AS RESTRICTIVE
            FOR ALL
            USING (
                (
                    tenant_id = CAST(current_setting('app.current_tenant_id', TRUE) AS uuid)
                    AND current_setting('app.current_tenant_id', TRUE) IS NOT NULL
                    AND current_setting('app.current_tenant_id', TRUE) != ''
                )
                OR
                (
                    tenant_id IS NULL  -- System-wide audit logs
                )
            );
    """)
    
    # Superadmin bypass for audit logs
    op.execute("""
        CREATE POLICY audit_logs_superadmin_bypass ON audit_logs
            FOR ALL
            USING (
                CAST(current_setting('app.superadmin_mode', TRUE) AS boolean) = TRUE
            );
    """)


def downgrade() -> None:
    """Disable RLS and drop policies."""
    
    # Drop policies
    op.execute("DROP POLICY IF EXISTS audit_logs_superadmin_bypass ON audit_logs;")
    op.execute("DROP POLICY IF EXISTS audit_logs_tenant_isolation ON audit_logs;")
    op.execute("DROP POLICY IF EXISTS classifications_superadmin_bypass ON classifications;")
    op.execute("DROP POLICY IF EXISTS classifications_tenant_isolation ON classifications;")
    op.execute("DROP POLICY IF EXISTS messages_superadmin_bypass ON messages;")
    op.execute("DROP POLICY IF EXISTS messages_tenant_isolation ON messages;")
    op.execute("DROP POLICY IF EXISTS conversations_superadmin_bypass ON conversations;")
    op.execute("DROP POLICY IF EXISTS conversations_tenant_isolation ON conversations;")
    op.execute("DROP POLICY IF EXISTS integrations_superadmin_bypass ON integrations;")
    op.execute("DROP POLICY IF EXISTS integrations_tenant_isolation ON integrations;")
    
    # Disable RLS
    op.execute("ALTER TABLE audit_logs DISABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE classifications DISABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE messages DISABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE conversations DISABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE integrations DISABLE ROW LEVEL SECURITY;")
