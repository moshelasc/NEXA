"""
Permission system for tenant roles.

Roles:
- owner: Full control of tenant
- admin: Can manage most things except deleting tenant
- member: Can use features, limited management
- viewer: Read-only access
"""

from typing import List, Dict

# Tenant role permissions
TENANT_ROLE_PERMISSIONS: Dict[str, List[str]] = {
    "owner": [
        "view_messages",
        "send_messages",
        "reclassify_messages",
        "connect_integrations",
        "disconnect_integrations",
        "manage_members",
        "manage_roles",
        "manage_billing",
        "manage_settings",
        "delete_tenant",
    ],
    "admin": [
        "view_messages",
        "send_messages",
        "reclassify_messages",
        "connect_integrations",
        "disconnect_integrations",
        "manage_members",
        "manage_settings",
    ],
    "member": [
        "view_messages",
        "send_messages",
        "reclassify_messages",
    ],
    "viewer": [
        "view_messages",
    ],
}


def check_permission(role: str, permission: str) -> bool:
    """
    Check if role has permission.
    
    Args:
        role: User's role in tenant
        permission: Permission to check
    
    Returns:
        True if role has permission, False otherwise
    """
    permissions = TENANT_ROLE_PERMISSIONS.get(role, [])
    return permission in permissions


def get_role_permissions(role: str) -> List[str]:
    """
    Get all permissions for a role.
    
    Args:
        role: Role name
    
    Returns:
        List of permissions
    """
    return TENANT_ROLE_PERMISSIONS.get(role, [])
