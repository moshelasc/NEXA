"""Add messaging tables

Revision ID: 003_messaging
Revises: 002_rls_policies
Create Date: 2025-01-09 21:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_messaging'
down_revision = '002_rls_policies'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create integrations table
    op.create_table(
        'integrations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('connected_by_user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('provider_account_id', sa.String(255), nullable=False),
        sa.Column('provider_account_email', sa.String(255), nullable=True),
        sa.Column('access_token_encrypted', sa.Text(), nullable=False),
        sa.Column('refresh_token_encrypted', sa.Text(), nullable=True),
        sa.Column('token_expires_at', sa.DateTime(), nullable=True),
        sa.Column('scopes', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='[]'),
        sa.Column('is_active', sa.Boolean(), default=True, nullable=False),
        sa.Column('last_sync_at', sa.DateTime(), nullable=True),
        sa.Column('sync_cursor', sa.Text(), nullable=True),
        sa.Column('metadata', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['connected_by_user_id'], ['users.id']),
        sa.UniqueConstraint('tenant_id', 'provider', 'provider_account_id', name='uq_tenant_provider_account'),
    )
    
    op.create_index('idx_integrations_tenant', 'integrations', ['tenant_id', 'provider'])
    op.create_index('idx_integrations_active', 'integrations', ['is_active'], postgresql_where=sa.text('is_active = true'))
    
    # Create conversations table
    op.create_table(
        'conversations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('integration_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source', sa.String(50), nullable=False),
        sa.Column('external_thread_id', sa.String(255), nullable=True),
        sa.Column('participant_name', sa.String(255), nullable=True),
        sa.Column('participant_email', sa.String(255), nullable=True),
        sa.Column('participant_username', sa.String(255), nullable=True),
        sa.Column('participant_platform_id', sa.String(255), nullable=True),
        sa.Column('last_message_at', sa.DateTime(), nullable=True),
        sa.Column('message_count', sa.Integer(), default=0, nullable=False),
        sa.Column('unread_count', sa.Integer(), default=0, nullable=False),
        sa.Column('is_archived', sa.Boolean(), default=False, nullable=False),
        sa.Column('metadata', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['integration_id'], ['integrations.id'], ondelete='CASCADE'),
    )
    
    op.create_index('idx_conversations_tenant', 'conversations', ['tenant_id', 'last_message_at'])
    op.create_index('idx_conversations_unread', 'conversations', ['tenant_id', 'unread_count'], postgresql_where=sa.text('unread_count > 0'))
    
    # Create messages table
    op.create_table(
        'messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('conversation_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('integration_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('source', sa.String(50), nullable=False),
        sa.Column('external_id', sa.String(500), nullable=False),
        sa.Column('sender_name', sa.String(255), nullable=True),
        sa.Column('sender_email', sa.String(255), nullable=True),
        sa.Column('sender_username', sa.String(255), nullable=True),
        sa.Column('sender_platform_id', sa.String(255), nullable=True),
        sa.Column('recipient_name', sa.String(255), nullable=True),
        sa.Column('recipient_email', sa.String(255), nullable=True),
        sa.Column('recipient_username', sa.String(255), nullable=True),
        sa.Column('subject', sa.Text(), nullable=True),
        sa.Column('body_text', sa.Text(), nullable=False),
        sa.Column('body_html', sa.Text(), nullable=True),
        sa.Column('sent_at', sa.DateTime(), nullable=False),
        sa.Column('received_at', sa.DateTime(), nullable=False),
        sa.Column('is_from_user', sa.Boolean(), default=False, nullable=False),
        sa.Column('attachments', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='[]'),
        sa.Column('platform_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='{}'),
        sa.Column('is_read', sa.Boolean(), default=False, nullable=False),
        sa.Column('is_archived', sa.Boolean(), default=False, nullable=False),
        sa.Column('is_reply', sa.Boolean(), default=False, nullable=False),
        sa.Column('reply_to_message_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['integration_id'], ['integrations.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['reply_to_message_id'], ['messages.id']),
        sa.UniqueConstraint('integration_id', 'external_id', name='uq_integration_external_id'),
    )
    
    # Performance indexes for messages
    op.create_index('idx_messages_tenant_sent', 'messages', ['tenant_id', 'sent_at'])
    op.create_index('idx_messages_tenant_inbox', 'messages', ['tenant_id', 'sent_at'], postgresql_where=sa.text('is_archived = false'))
    op.create_index('idx_messages_unread', 'messages', ['tenant_id', 'is_read'], postgresql_where=sa.text('is_read = false AND is_archived = false'))
    op.create_index('idx_messages_conversation', 'messages', ['conversation_id', 'sent_at'])
    op.create_index('idx_messages_source', 'messages', ['tenant_id', 'source', 'sent_at'])
    
    # Create classifications table
    op.create_table(
        'classifications',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('message_id', postgresql.UUID(as_uuid=True), unique=True, nullable=False),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('priority', sa.String(50), nullable=False),
        sa.Column('needs_reply', sa.Boolean(), default=False, nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('rationale', sa.Text(), nullable=True),
        sa.Column('confidence_score', sa.DECIMAL(3, 2), nullable=True),
        sa.Column('ai_model_version', sa.String(50), nullable=True),
        sa.Column('ai_provider', sa.String(50), nullable=True),
        sa.Column('is_manual_override', sa.Boolean(), default=False, nullable=False),
        sa.Column('overridden_by_user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('overridden_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['message_id'], ['messages.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['overridden_by_user_id'], ['users.id']),
    )
    
    op.create_index('idx_classifications_tenant_category', 'classifications', ['tenant_id', 'category', 'created_at'])
    op.create_index('idx_classifications_tenant_priority', 'classifications', ['tenant_id', 'priority', 'needs_reply'])
    op.create_index('idx_classifications_needs_reply', 'classifications', ['tenant_id', 'needs_reply'], postgresql_where=sa.text('needs_reply = true'))
    
    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('resource_type', sa.String(50), nullable=True),
        sa.Column('resource_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('details', postgresql.JSON(astext_type=sa.Text()), nullable=False, server_default='{}'),
        sa.Column('impersonated_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['impersonated_by'], ['users.id']),
    )
    
    op.create_index('idx_audit_logs_tenant', 'audit_logs', ['tenant_id', 'created_at'])
    op.create_index('idx_audit_logs_action', 'audit_logs', ['action', 'created_at'])


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('classifications')
    op.drop_table('messages')
    op.drop_table('conversations')
    op.drop_table('integrations')
