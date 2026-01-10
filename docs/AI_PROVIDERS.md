# NEXA AI Engine - Provider Configuration Guide

## LLM Providers and API Keys

### Available Providers

NEXA supports multiple LLM providers. The provider selection is transparent to end-users (they only see "NEXA").

#### 1. **Emergent Gateway (Recommended)**
- **Provider ID:** `emergent`
- **Key:** `EMERGENT_LLM_KEY` (Universal key for OpenAI, Claude, Gemini)
- **Models:** All OpenAI models (gpt-4o, gpt-4-turbo, etc.)
- **Route:** Via Emergent platform gateway
- **Cost:** Managed by Emergent billing

#### 2. **Direct OpenAI**
- **Provider ID:** `openai`
- **Key:** `OPENAI_API_KEY` (Direct from OpenAI)
- **Models:** All OpenAI models
- **Route:** Direct to OpenAI API
- **Cost:** Your OpenAI account

#### 3. **Direct Claude**
- **Provider ID:** `claude`
- **Key:** `ANTHROPIC_API_KEY` (Direct from Anthropic)
- **Models:** Claude 3 family
- **Route:** Direct to Anthropic API
- **Cost:** Your Anthropic account

---

## Configuration

### Environment Variables (.env)

```bash
# Emergent Gateway (Universal Key)
EMERGENT_LLM_KEY=your-emergent-universal-key-here

# Direct OpenAI (Optional - if using direct route)
OPENAI_API_KEY=sk-...

# Direct Claude (Optional - if using direct route)
ANTHROPIC_API_KEY=sk-ant-...

# Default Provider (used if tenant doesn't specify)
DEFAULT_AI_PROVIDER=emergent  # emergent | openai | claude
DEFAULT_AI_MODEL=gpt-4o
```

### Tenant Settings (per-tenant provider selection)

```json
{
  "llm": {
    "provider": "emergent",  // "emergent" | "openai" | "claude"
    "model": "gpt-4o",
    "temperature": 0.3
  }
}
```

---

## Current Implementation (MVP)

### Default Configuration
- **Provider:** Emergent Gateway (`emergent`)
- **Key:** `EMERGENT_LLM_KEY`
- **Route:** Emergent → OpenAI API
- **User sees:** "NEXA" (provider is invisible)

### File Structure
```
app/nexa_ai/providers/
├── base.py                          # Base interface
├── emergent_gateway_provider.py     # Emergent universal key (OpenAI-compatible)
├── openai_direct_provider.py        # Direct OpenAI (if needed)
└── claude_direct_provider.py        # Direct Claude (future)
```

### Health Check Response
```json
{
  "status": "healthy",
  "provider": "emergent",
  "route": "gateway",  // "gateway" | "direct"
  "message": "NEXA AI Engine operational"
}
```

---

## Provider Selection Logic

### Priority Order:
1. **Explicit parameter** (API call override)
2. **Tenant settings** (`tenant.settings.llm.provider`)
3. **Global default** (`DEFAULT_AI_PROVIDER` env var)
4. **Fallback** (emergent)

### Example Flow:
```python
# Service call
engine = NexaAIEngine(tenant_settings=tenant.settings)
result = await engine.classify_message(...)

# Engine checks:
# 1. tenant.settings.llm.provider → "emergent"
# 2. Uses EMERGENT_LLM_KEY
# 3. Routes via Emergent Gateway
# 4. User sees: "NEXA classified your message"
```

---

## Migration Path (Future)

### When tenant needs direct OpenAI:
1. Add `OPENAI_API_KEY` to .env
2. Update tenant settings:
   ```json
   {"llm": {"provider": "openai", "model": "gpt-4o"}}
   ```
3. Engine automatically uses direct route
4. No code changes needed

### When adding Claude:
1. Implement `ClaudeDirectProvider` (extends `BaseAIProvider`)
2. Add `ANTHROPIC_API_KEY` to .env
3. Tenant can select `"provider": "claude"`
4. Engine factory creates Claude provider
5. User still only sees "NEXA"

---

## Cost Tracking

All AI usage is logged in `classifications` table:
- `ai_provider`: "emergent" | "openai" | "claude"
- `ai_model_version`: "gpt-4o", "claude-3-opus", etc.

Admin can query costs per tenant/provider.

---

## Security Notes

1. **Never expose provider details to frontend**
   - Frontend only sees "NEXA"
   - Provider info is backend-only

2. **Keys are environment variables**
   - Never commit keys to git
   - Use secrets management in production

3. **Tenant isolation**
   - Each tenant can have different provider
   - Billing is per-tenant

---

**Last Updated:** January 2025
**Status:** MVP uses Emergent Gateway exclusively
