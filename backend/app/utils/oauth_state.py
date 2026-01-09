import hmac
import hashlib
import json
import base64
import secrets
from datetime import datetime, timedelta
from uuid import UUID
from typing import Optional, Dict, Any

from app.config import settings


class OAuthStateInvalid(Exception):
    pass


class OAuthStateExpired(Exception):
    pass


class OAuthStateManager:
    """
    Manage OAuth state parameter with cryptographic signing.
    
    State includes:
    - tenant_id: Which tenant is connecting
    - user_id: Who initiated the connection
    - provider: Which provider (gmail, instagram, etc.)
    - nonce: Random value for CSRF protection
    - timestamp: When state was created (for expiry)
    
    State is signed with HMAC to prevent tampering.
    """
    
    def __init__(self):
        self.secret_key = settings.OAUTH_STATE_SECRET.encode()
    
    def generate_state(
        self,
        tenant_id: UUID,
        user_id: UUID,
        provider: str,
        nonce: Optional[str] = None
    ) -> str:
        """
        Generate signed OAuth state parameter.
        
        Returns:
            Base64-encoded signed state string
        """
        
        if not nonce:
            nonce = secrets.token_urlsafe(16)
        
        # Build payload
        payload = {
            'tenant_id': str(tenant_id),
            'user_id': str(user_id),
            'provider': provider,
            'nonce': nonce,
            'timestamp': datetime.utcnow().isoformat(),
        }
        
        # Serialize
        payload_json = json.dumps(payload, sort_keys=True)
        payload_b64 = base64.urlsafe_b64encode(payload_json.encode()).decode()
        
        # Sign with HMAC
        signature = hmac.new(
            self.secret_key,
            payload_b64.encode(),
            hashlib.sha256
        ).hexdigest()
        
        # Combine: payload.signature
        state = f"{payload_b64}.{signature}"
        
        return state
    
    def verify_state(self, state: str, max_age_seconds: int = 600) -> Dict[str, Any]:
        """
        Verify and parse OAuth state parameter.
        
        Args:
            state: State string from OAuth callback
            max_age_seconds: Maximum age in seconds (default 10 minutes)
        
        Returns:
            Parsed payload dict
        
        Raises:
            OAuthStateInvalid: If signature invalid or expired
        """
        
        try:
            # Split payload and signature
            payload_b64, signature = state.split('.')
            
            # Verify signature
            expected_signature = hmac.new(
                self.secret_key,
                payload_b64.encode(),
                hashlib.sha256
            ).hexdigest()
            
            if not hmac.compare_digest(signature, expected_signature):
                raise OAuthStateInvalid("Invalid signature")
            
            # Decode payload
            payload_json = base64.urlsafe_b64decode(payload_b64).decode()
            payload = json.loads(payload_json)
            
            # Verify timestamp (prevent replay attacks)
            timestamp = datetime.fromisoformat(payload['timestamp'])
            age = (datetime.utcnow() - timestamp).total_seconds()
            
            if age > max_age_seconds:
                raise OAuthStateExpired(f"State expired ({age}s > {max_age_seconds}s)")
            
            # Parse UUIDs
            payload['tenant_id'] = UUID(payload['tenant_id'])
            payload['user_id'] = UUID(payload['user_id'])
            
            return payload
            
        except (ValueError, KeyError, json.JSONDecodeError) as e:
            raise OAuthStateInvalid(f"Malformed state: {e}")
