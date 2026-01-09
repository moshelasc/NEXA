# 🏗️ NEXA - Arquitectura Técnica del Sistema
## Asistente AI para Influencers y Artistas

**Versión:** 1.0  
**Fecha:** Enero 2025  
**Autor:** Sistema de Arquitectura NEXA

---

## 📋 Tabla de Contenidos

1. [Stack Tecnológico](#1-stack-tecnológico)
2. [Arquitectura por Módulos](#2-arquitectura-por-módulos)
3. [Modelo de Datos](#3-modelo-de-datos)
4. [Diseño Multi-Tenant](#4-diseño-multi-tenant)
5. [Plan de Expansión Meta](#5-plan-de-expansión-meta)
6. [Buenas Prácticas](#6-buenas-prácticas)
7. [Seguridad](#7-seguridad)

---

## 1. Stack Tecnológico

### Backend
- **Lenguaje:** Python 3.11+
- **Framework:** FastAPI 0.109+
- **Justificación:** 
  - Alto rendimiento (async/await nativo)
  - Validación automática con Pydantic
  - Documentación OpenAPI auto-generada
  - Excelente ecosistema para IA/ML
  - Type hints nativos

### Frontend
- **Framework:** React 18+ con TypeScript
- **Styling:** Tailwind CSS 3+
- **Estado:** React Context + Custom Hooks
- **Routing:** React Router v6
- **Justificación:**
  - TypeScript: type safety, mejor DX, menos bugs
  - Tailwind: desarrollo rápido, consistencia de diseño
  - React: ecosistema maduro, performance

### Base de Datos
- **Principal:** PostgreSQL 15+
- **Cache:** Redis 7+
- **Justificación Postgres sobre MongoDB:**
  - ✅ Relaciones complejas (users, messages, classifications)
  - ✅ Transacciones ACID críticas para billing
  - ✅ JSONB para flexibilidad cuando sea necesario
  - ✅ Full-text search nativo
  - ✅ Row-level security para multi-tenancy
  - ✅ Mejor para auditoría y compliance
  - ✅ Migrations más robustas (Alembic)

### Sistema de Colas y Jobs
- **Message Broker:** Redis
- **Task Queue:** Celery 5+
- **Scheduler:** Celery Beat
- **Justificación:**
  - Procesamiento asíncrono de sincronizaciones
  - Retry automático con backoff exponencial
  - Rate limiting por integración
  - Escalabilidad horizontal

### IA y ML
- **Proveedor:** OpenAI GPT-5.2
- **Clave:** Emergent LLM Universal Key
- **Caching:** Redis (embeddings y clasificaciones)
- **Justificación:**
  - GPT-5.2: mejor comprensión contextual
  - Emergent Key: simplifica gestión de claves
  - Caching: reduce costos y latencia

### Hosting y DevOps
- **Contenedores:** Docker
- **Orquestación:** Kubernetes (actual)
- **CI/CD:** GitHub Actions
- **Monitoring:** Prometheus + Grafana (recomendado)
- **Logging:** ELK Stack o Loki

### Dependencias Críticas
```python
# Backend Core
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.0
sqlalchemy==2.0.25
alembic==1.13.1
psycopg2-binary==2.9.9

# Auth & Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
cryptography==42.0.0

# Integrations
google-auth==2.27.0
google-auth-oauthlib==1.2.0
google-auth-httplib2==0.2.0
googleapis-common-protos==1.62.0

# AI
openai==1.10.0
emergentintegrations==latest

# Tasks & Cache
celery==5.3.4
redis==5.0.1

# Utils
httpx==0.26.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
```

```json
// Frontend Core
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "typescript": "^5.3.0",
  "react-router-dom": "^6.21.0",
  
  // Styling
  "tailwindcss": "^3.4.0",
  "autoprefixer": "^10.4.16",
  "postcss": "^8.4.33",
  
  // State & Data
  "axios": "^1.6.5",
  "react-query": "^3.39.3",
  
  // UI Components
  "lucide-react": "^0.307.0",
  "date-fns": "^3.0.0",
  
  // Forms & Validation
  "react-hook-form": "^7.49.0",
  "zod": "^3.22.4"
}
```

---

## 2. Arquitectura por Módulos

### 2.1 Visión General

```
┌─────────────────────────────────────────────────────────────┐
│                      FRONTEND (React)                        │
│  Landing Page │ Dashboard │ Admin Panel │ Settings           │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTPS/REST API
                     │
┌────────────────────▼────────────────────────────────────────┐
│                   API GATEWAY (FastAPI)                      │
│  Auth Middleware │ Rate Limiting │ CORS │ Logging            │
└────────┬───────────────────────────┬─────────────────────────┘
         │                           │
    ┌────▼────┐                 ┌────▼────────────────────────┐
    │  Auth   │                 │    Business Logic Layer      │
    │ Service │                 │                              │
    └────┬────┘                 │  ┌──────────────────────┐   │
         │                      │  │ Integration Service  │   │
         │                      │  │ - Gmail Connector    │   │
    ┌────▼────────┐             │  │ - Calendar Connector│   │
    │  PostgreSQL │◄────────────┤  │ - Meta Connector    │   │
    │             │             │  │   (Instagram/FB/WA) │   │
    │  - users    │             │  └──────────┬───────────┘   │
    │  - messages │             │             │               │
    │  - oauth    │             │  ┌──────────▼───────────┐   │
    │  - classifications         │  │ Ingestion Engine    │   │
    └──────┬──────┘             │  │ - Normalizer        │   │
           │                    │  │ - Deduplicator      │   │
           │                    │  └──────────┬───────────┘   │
           │                    │             │               │
    ┌──────▼──────┐             │  ┌──────────▼───────────┐   │
    │    Redis    │             │  │ AI Classification    │   │
    │             │◄────────────┤  │ - GPT-5.2           │   │
    │ - Cache     │             │  │ - Prompt Engine     │   │
    │ - Sessions  │             │  │ - Result Cache      │   │
    │ - Jobs      │             │  └──────────┬───────────┘   │
    └──────┬──────┘             └─────────────┼───────────────┘
           │                                   │
    ┌──────▼──────────────────────────────────▼───────┐
    │            Celery Workers + Beat                 │
    │  - Sync Scheduler (Gmail/Calendar every 5min)    │
    │  - Webhook Processor (Meta real-time)            │
    │  - AI Classification Queue                       │
    │  - Retry Logic with Exponential Backoff          │
    └──────────────────────────────────────────────────┘
           │
    ┌──────▼──────┐
    │  External   │
    │  APIs       │
    │             │
    │ - Google    │
    │ - Meta      │
    │ - OpenAI    │
    └─────────────┘
```

### 2.2 Módulos Detallados

#### **A. Auth + RBAC (User/Admin)**

**Ubicación:** `/app/backend/app/auth/`

**Componentes:**
- `auth_service.py`: Lógica de autenticación
- `jwt_handler.py`: Generación y validación de tokens
- `dependencies.py`: FastAPI dependencies para auth
- `models.py`: User, Role models
- `schemas.py`: Pydantic schemas para auth

**Funcionalidades:**
- Registro de usuarios con email + password
- Login con JWT (access + refresh tokens)
- RBAC: 2 roles fijos (User, Admin)
- Middleware para proteger endpoints
- Password hashing con bcrypt
- Token refresh automático

**Endpoints:**
```
POST   /api/auth/register
POST   /api/auth/login
POST   /api/auth/refresh
POST   /api/auth/logout
GET    /api/auth/me
PATCH  /api/auth/me
```

---

#### **B. Integrations (Connectors por Canal)**

**Ubicación:** `/app/backend/app/integrations/`

**Estructura:**
```
integrations/
├── base_connector.py          # Abstract base class
├── gmail/
│   ├── connector.py           # Gmail implementation
│   ├── oauth_flow.py          # OAuth 2.0 flow
│   ├── message_parser.py      # Parse Gmail API response
│   └── scopes.py              # Required scopes
├── calendar/
│   ├── connector.py           # Google Calendar impl
│   └── event_parser.py
├── meta/
│   ├── instagram_connector.py # Instagram DM
│   ├── facebook_connector.py  # Facebook Messenger
│   ├── whatsapp_connector.py  # WhatsApp Business
│   ├── webhook_handler.py     # Real-time webhooks
│   └── graph_api_client.py    # Shared Meta Graph API
└── registry.py                # Connector registry pattern
```

**BaseConnector Interface:**
```python
class BaseConnector(ABC):
    @abstractmethod
    async def authenticate(self, user_id: str, code: str) -> OAuthAccount
    
    @abstractmethod
    async def fetch_messages(self, account_id: str, since: datetime) -> List[RawMessage]
    
    @abstractmethod
    async def send_message(self, account_id: str, to: str, content: str) -> bool
    
    @abstractmethod
    async def validate_webhook(self, payload: dict, signature: str) -> bool
```

**Endpoints:**
```
GET    /api/integrations                    # List available
GET    /api/integrations/gmail/auth-url     # Get OAuth URL
GET    /api/integrations/gmail/callback     # OAuth callback
POST   /api/integrations/gmail/disconnect
GET    /api/integrations/accounts           # User's connected accounts
POST   /api/integrations/meta/webhook       # Meta webhook endpoint
```

---

#### **C. Ingestion + Webhooks + Sync Scheduler**

**Ubicación:** `/app/backend/app/ingestion/`

**Componentes:**

1. **Sync Scheduler (Celery Beat):**
```python
# celery_beat_schedule.py
CELERYBEAT_SCHEDULE = {
    'sync-gmail-messages': {
        'task': 'app.ingestion.tasks.sync_gmail_messages',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'sync-calendar-events': {
        'task': 'app.ingestion.tasks.sync_calendar_events',
        'schedule': crontab(minute='*/10'),  # Every 10 minutes
    },
}
```

2. **Webhook Handler:**
```python
# webhook_handler.py
async def process_meta_webhook(payload: dict):
    # 1. Validate signature (HMAC)
    # 2. Parse event type
    # 3. Queue for processing
    # 4. Return 200 immediately (within 20s)
    await celery_app.send_task('process_meta_event', args=[payload])
```

3. **Message Normalizer:**
```python
# normalizer.py
class MessageNormalizer:
    def normalize(self, raw_message: RawMessage, source: str) -> UnifiedMessage:
        # Transform platform-specific format to unified schema
        # Handle attachments, threads, reactions
        # Extract metadata
```

**Flow:**
```
Gmail Sync (Poll) → Fetch new messages → Normalize → Deduplicate → Save → Queue AI Classification

Meta Webhook (Push) → Validate → Parse → Normalize → Deduplicate → Save → Queue AI Classification
```

---

#### **D. Normalización de Mensajes (Modelo Unificado)**

**Unified Message Schema:**
```python
class UnifiedMessage(BaseModel):
    id: UUID                          # Internal ID
    external_id: str                  # Platform's message ID
    source: MessageSource             # Enum: GMAIL, INSTAGRAM, FACEBOOK, WHATSAPP
    thread_id: UUID                   # Conversation thread
    user_id: UUID                     # Owner
    
    # Sender/Recipient
    sender_name: str
    sender_email: Optional[str]
    sender_username: Optional[str]
    sender_platform_id: str
    
    recipient_name: str
    recipient_email: Optional[str]
    recipient_username: Optional[str]
    
    # Content
    subject: Optional[str]            # For emails
    body_text: str                    # Plain text
    body_html: Optional[str]          # HTML (emails)
    
    # Metadata
    sent_at: datetime
    received_at: datetime
    is_from_user: bool                # User sent it
    
    # Attachments
    attachments: List[Attachment]
    
    # Thread context
    is_reply: bool
    reply_to_message_id: Optional[UUID]
    
    # Platform specific (JSONB)
    platform_metadata: dict
    
    # Processing
    processed: bool = False
    classification_id: Optional[UUID]
    
    created_at: datetime
    updated_at: datetime
```

---

#### **E. Clasificación IA + Scoring + Resúmenes**

**Ubicación:** `/app/backend/app/ai/`

**Componentes:**

1. **Classification Service:**
```python
# classification_service.py
class AIClassificationService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=EMERGENT_LLM_KEY)
        self.cache = RedisCache()
    
    async def classify_message(self, message: UnifiedMessage) -> Classification:
        # 1. Check cache (by content hash)
        cache_key = self._get_cache_key(message)
        if cached := await self.cache.get(cache_key):
            return cached
        
        # 2. Build prompt with context
        prompt = self._build_classification_prompt(message)
        
        # 3. Call GPT-5.2 with structured output
        response = await self.openai_client.chat.completions.create(
            model="gpt-5.2",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        # 4. Parse and validate
        classification = self._parse_response(response)
        
        # 5. Cache result (TTL: 7 days)
        await self.cache.set(cache_key, classification, ttl=604800)
        
        return classification
```

2. **Prompt Engineering:**
```python
SYSTEM_PROMPT = """
Eres un asistente experto que ayuda a influencers y artistas a clasificar sus mensajes.

Tu tarea es analizar cada mensaje y determinar:
1. CATEGORÍA: "fan" o "business"
2. PRIORIDAD: "high", "medium", "low"
3. NECESITA_RESPUESTA: true/false
4. RESUMEN: 1-2 líneas del mensaje
5. RAZÓN: Breve explicación de tu clasificación

CRITERIOS:

FAN:
- Expresiones de admiración, apoyo
- Comentarios casuales sobre contenido
- Solicitudes de autógrafos, meet & greet
- Mensajes emocionales sin propósito comercial

BUSINESS:
- Propuestas de colaboración comercial
- Ofertas de patrocinio
- Consultas de medios/prensa
- Solicitudes de eventos pagados
- Negociaciones de contratos
- Oportunidades de marca

PRIORIDAD ALTA:
- Oportunidades con deadline cercano
- Medios importantes / entrevistas
- Problemas urgentes de contratos
- Personas VIP / contactos verificados

PRIORIDAD MEDIA:
- Propuestas comerciales sin urgencia
- Fans recurrentes / súper fans
- Consultas generales de negocio

PRIORIDAD BAJA:
- Mensajes casuales de fans nuevos
- Spam o mensajes genéricos
- Propuestas poco claras

Responde siempre en formato JSON válido.
"""
```

3. **Guardrails y Validación:**
```python
# guardrails.py
class ClassificationGuardrails:
    def validate(self, classification: dict) -> Classification:
        # 1. Schema validation
        # 2. Business rules
        #    - Si tiene "$" o "€" → likely business
        #    - Si tiene "love", "fan", "admire" → likely fan
        #    - Si tiene "contract", "sponsor", "collab" → high priority
        # 3. Confidence scoring
        # 4. Fallback to "unknown" if uncertain
```

4. **Caching Strategy:**
- Cache Key: `SHA256(message.body_text + message.sender_id)`
- TTL: 7 días para clasificaciones
- Invalidación: cuando usuario reclasifica manualmente
- Warm cache: pre-clasificar mensajes históricos

**Endpoints:**
```
POST   /api/ai/classify           # Classify single message
POST   /api/ai/bulk-classify      # Batch classification
POST   /api/ai/reclassify         # Manual override
GET    /api/ai/suggestions        # Reply suggestions
```

---

#### **F. Inbox UI + Filtros + Búsqueda**

**Ubicación:** `/app/frontend/src/features/inbox/`

**Componentes:**
```
inbox/
├── InboxPage.tsx              # Main container
├── InboxTabs.tsx              # All/Fans/Business/NeedsReply
├── MessageList.tsx            # Virtualized list
├── MessageCard.tsx            # Individual message
├── MessageDetail.tsx          # Full view + reply
├── FilterSidebar.tsx          # Date, source, priority filters
├── SearchBar.tsx              # Full-text search
└── hooks/
    ├── useMessages.ts         # React Query hook
    ├── useClassification.ts
    └── useInboxFilters.ts
```

**Features:**
- Tabs: All / Fans / Business / Needs Reply
- Real-time updates (polling every 30s)
- Virtual scrolling (react-window) para performance
- Filtros:
  - Por fuente (Gmail, Instagram, etc.)
  - Por prioridad
  - Por fecha
  - Por thread/conversación
- Búsqueda full-text
- Acciones rápidas:
  - Marcar como leído
  - Reclasificar
  - Archivar
  - Responder
- Badge con resumen IA
- Indicador de prioridad (color-coded)

---

#### **G. Admin Panel + Impersonate + Métricas**

**Ubicación:** `/app/frontend/src/features/admin/`

**Páginas:**

1. **Dashboard:**
```typescript
// AdminDashboard.tsx
- Total users (con gráfica de crecimiento)
- Active subscriptions por plan
- Messages processed (last 24h, 7d, 30d)
- Integration status (uptime, errors)
- AI usage (requests, tokens, cost estimate)
- System health (API latency, queue depth)
```

2. **User Management:**
```typescript
// UserManagement.tsx
- Lista de usuarios con búsqueda
- Filtros: plan, status, fecha registro
- Acciones:
  - View details
  - Change plan
  - Suspend/Reactivate
  - Impersonate (genera JWT temporal)
  - View audit log
```

3. **Integration Monitor:**
```typescript
// IntegrationMonitor.tsx
- Estado por usuario:
  - Cuenta conectada
  - Última sincronización
  - Errores recientes
  - Rate limit status
- Acciones:
  - Force resync
  - View logs
  - Disconnect (como admin)
```

4. **Impersonate Function:**
```python
# admin_service.py
async def impersonate_user(admin_id: UUID, target_user_id: UUID) -> str:
    # 1. Verify admin has permission
    # 2. Log action for audit
    # 3. Generate JWT with special claim: "impersonated_by"
    # 4. Frontend shows banner: "Viewing as User X"
    # 5. All actions logged with impersonation context
```

**Endpoints:**
```
GET    /api/admin/dashboard/stats
GET    /api/admin/users
GET    /api/admin/users/:id
PATCH  /api/admin/users/:id
POST   /api/admin/users/:id/impersonate
GET    /api/admin/integrations/status
GET    /api/admin/audit-logs
```

---

#### **H. Billing/Plans (Stub para Stripe)**

**Ubicación:** `/app/backend/app/billing/`

**Modelos:**
```python
class Plan(Base):
    id: UUID
    name: str  # Free, Pro, Enterprise
    price_monthly: Decimal
    message_limit: int  # -1 = unlimited
    integrations_limit: int
    features: dict  # JSONB
    stripe_price_id: Optional[str]  # Para futura integración

class Subscription(Base):
    id: UUID
    user_id: UUID
    plan_id: UUID
    status: SubscriptionStatus  # active, cancelled, past_due
    current_period_start: datetime
    current_period_end: datetime
    stripe_subscription_id: Optional[str]
    stripe_customer_id: Optional[str]
```

**Funcionalidad MVP:**
- Asignar plan "Free" por defecto al registrarse
- Endpoints para cambiar plan (sin pago aún)
- Enforcement de límites (messages per month)
- Preparado para Stripe webhooks

**Endpoints (stub):**
```
GET    /api/billing/plans
GET    /api/billing/subscription
POST   /api/billing/subscription/upgrade   # TODO: Stripe integration
POST   /api/billing/portal                 # TODO: Stripe portal
```

---

#### **I. Logging/Audit + Seguridad + Retención**

**Logging:**
```python
# logging_config.py
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {...},
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/nexa/app.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 10,
        },
        'audit': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/nexa/audit.log',
            'maxBytes': 10485760,
            'backupCount': 50,  # Keep more audit logs
        }
    },
    'loggers': {
        'app': {'handlers': ['console', 'file'], 'level': 'INFO'},
        'audit': {'handlers': ['audit'], 'level': 'INFO'},
    }
}
```

**Audit Trail:**
```python
class AuditLog(Base):
    id: UUID
    user_id: Optional[UUID]      # Null para system actions
    action: str                  # LOGIN, MESSAGE_SYNC, CLASSIFY, RECLASSIFY, etc.
    resource_type: str           # user, message, integration, etc.
    resource_id: Optional[UUID]
    ip_address: str
    user_agent: str
    details: dict                # JSONB para contexto adicional
    impersonated_by: Optional[UUID]  # Si es acción de admin impersonating
    created_at: datetime

# Automatically log:
- All auth actions
- Integration connects/disconnects
- Manual reclassifications
- Admin actions
- Failed attempts
- Rate limit violations
```

**Retención de Datos:**
```python
# retention_policy.py
RETENTION_RULES = {
    'messages': 365,          # días - 1 año
    'classifications': 365,
    'audit_logs': 730,        # 2 años (compliance)
    'sync_runs': 90,
    'deleted_user_data': 30,  # Soft delete, purge after 30d
}

# Celery task - runs daily
@celery_app.task
def cleanup_old_data():
    # 1. Archive messages older than retention
    # 2. Purge soft-deleted users after 30d
    # 3. Compress old audit logs
```

---

## 3. Modelo de Datos

### 3.1 ERD - Entidades Principales

```
┌─────────────────┐
│     users       │
├─────────────────┤
│ id (PK, UUID)   │
│ email (unique)  │
│ password_hash   │
│ full_name       │
│ role            │◄──┐
│ subscription_id │   │
│ created_at      │   │
│ updated_at      │   │
└────────┬────────┘   │
         │            │
         │ 1:N        │
         │            │
┌────────▼──────────────────┐
│   oauth_accounts          │
├───────────────────────────┤
│ id (PK, UUID)             │
│ user_id (FK)              │
│ provider (enum)           │  Gmail, Calendar, Instagram, Facebook, WhatsApp
│ provider_account_id       │
│ access_token (encrypted)  │
│ refresh_token (encrypted) │
│ token_expires_at          │
│ scopes                    │
│ is_active                 │
│ last_sync_at              │
│ created_at                │
│ updated_at                │
└────────┬──────────────────┘
         │
         │ 1:N
         │
┌────────▼───────────────────┐
│   conversations            │
├────────────────────────────┤
│ id (PK, UUID)              │
│ user_id (FK)               │
│ source (enum)              │
│ external_thread_id         │
│ participant_name           │
│ participant_id             │
│ participant_email          │
│ participant_username       │
│ last_message_at            │
│ message_count              │
│ unread_count               │
│ is_archived                │
│ created_at                 │
│ updated_at                 │
└────────┬───────────────────┘
         │
         │ 1:N
         │
┌────────▼────────────────────────┐
│   messages                      │
├─────────────────────────────────┤
│ id (PK, UUID)                   │
│ conversation_id (FK)            │
│ user_id (FK)                    │
│ oauth_account_id (FK)           │
│ external_id (unique per source) │
│ source (enum)                   │
│                                 │
│ sender_name                     │
│ sender_email                    │
│ sender_username                 │
│ sender_platform_id              │
│                                 │
│ recipient_name                  │
│ recipient_email                 │
│ recipient_username              │
│                                 │
│ subject                         │
│ body_text                       │
│ body_html                       │
│                                 │
│ sent_at                         │
│ received_at                     │
│ is_from_user (bool)             │
│                                 │
│ attachments (JSONB)             │
│ platform_metadata (JSONB)       │
│                                 │
│ is_read                         │
│ is_archived                     │
│                                 │
│ is_reply                        │
│ reply_to_message_id (FK self)   │
│                                 │
│ created_at                      │
│ updated_at                      │
└─────────┬───────────────────────┘
          │
          │ 1:1
          │
┌─────────▼──────────────────────┐
│   classifications              │
├────────────────────────────────┤
│ id (PK, UUID)                  │
│ message_id (FK, unique)        │
│ user_id (FK)                   │
│                                │
│ category (enum)                │  fan, business, unknown
│ priority (enum)                │  high, medium, low
│ needs_reply (bool)             │
│                                │
│ summary                        │
│ rationale                      │
│                                │
│ confidence_score (0-1)         │
│ ai_model_version               │
│                                │
│ is_manual_override (bool)      │
│ overridden_by_user_id (FK)     │
│ overridden_at                  │
│                                │
│ created_at                     │
│ updated_at                     │
└────────────────────────────────┘

┌─────────────────────────────────┐
│   user_feedback                 │
├─────────────────────────────────┤
│ id (PK, UUID)                   │
│ user_id (FK)                    │
│ message_id (FK)                 │
│ original_classification_id (FK) │
│                                 │
│ original_category               │
│ new_category                    │
│                                 │
│ original_priority               │
│ new_priority                    │
│                                 │
│ feedback_type (enum)            │  correction, confirmation
│ comment                         │
│                                 │
│ created_at                      │
└─────────────────────────────────┘

┌──────────────────────────┐
│   sync_runs              │
├──────────────────────────┤
│ id (PK, UUID)            │
│ oauth_account_id (FK)    │
│ status (enum)            │  pending, running, success, failed
│ messages_fetched         │
│ messages_new             │
│ messages_updated         │
│ error_message            │
│ started_at               │
│ completed_at             │
│ duration_seconds         │
└──────────────────────────┘

┌──────────────────────────┐
│   integration_events     │
├──────────────────────────┤
│ id (PK, UUID)            │
│ oauth_account_id (FK)    │
│ event_type               │
│ payload (JSONB)          │
│ processed (bool)         │
│ processed_at             │
│ created_at               │
└──────────────────────────┘

┌──────────────────────────┐
│   audit_logs             │
├──────────────────────────┤
│ id (PK, UUID)            │
│ user_id (FK)             │
│ action                   │
│ resource_type            │
│ resource_id              │
│ ip_address               │
│ user_agent               │
│ details (JSONB)          │
│ impersonated_by (FK)     │
│ created_at               │
└──────────────────────────┘

┌──────────────────────────┐
│   plans                  │
├──────────────────────────┤
│ id (PK, UUID)            │
│ name                     │
│ price_monthly            │
│ message_limit            │
│ integrations_limit       │
│ features (JSONB)         │
│ stripe_price_id          │
│ is_active                │
│ created_at               │
│ updated_at               │
└────────┬─────────────────┘
         │
         │ 1:N
         │
┌────────▼──────────────────┐
│   subscriptions           │
├───────────────────────────┤
│ id (PK, UUID)             │
│ user_id (FK, unique)      │
│ plan_id (FK)              │
│ status (enum)             │  active, cancelled, past_due
│ current_period_start      │
│ current_period_end        │
│ messages_used_this_period │
│ stripe_subscription_id    │
│ stripe_customer_id        │
│ created_at                │
│ updated_at                │
└───────────────────────────┘
```

### 3.2 Índices Críticos

```sql
-- Performance indexes
CREATE INDEX idx_messages_user_id ON messages(user_id);
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_sent_at ON messages(sent_at DESC);
CREATE INDEX idx_messages_source ON messages(source);
CREATE INDEX idx_messages_is_read ON messages(is_read) WHERE is_read = false;

-- Unique constraint para evitar duplicados
CREATE UNIQUE INDEX idx_messages_external_id ON messages(source, external_id);

-- Full-text search
CREATE INDEX idx_messages_body_text_fts ON messages USING gin(to_tsvector('spanish', body_text));
CREATE INDEX idx_messages_subject_fts ON messages USING gin(to_tsvector('spanish', subject));

-- Classification queries
CREATE INDEX idx_classifications_category ON classifications(category);
CREATE INDEX idx_classifications_priority ON classifications(priority);
CREATE INDEX idx_classifications_needs_reply ON classifications(needs_reply) WHERE needs_reply = true;

-- Multi-tenant isolation
CREATE INDEX idx_messages_user_created ON messages(user_id, created_at DESC);
CREATE INDEX idx_conversations_user ON conversations(user_id);

-- OAuth accounts
CREATE INDEX idx_oauth_accounts_user_provider ON oauth_accounts(user_id, provider);
CREATE UNIQUE INDEX idx_oauth_accounts_provider_account ON oauth_accounts(provider, provider_account_id);
```

### 3.3 Enums

```python
class MessageSource(str, Enum):
    GMAIL = "gmail"
    GOOGLE_CALENDAR = "google_calendar"
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    WHATSAPP_BUSINESS = "whatsapp_business"
    TIKTOK = "tiktok"  # Future

class Category(str, Enum):
    FAN = "fan"
    BUSINESS = "business"
    UNKNOWN = "unknown"

class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    PAST_DUE = "past_due"
    TRIAL = "trial"

class SyncStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
```

---

## 4. Diseño Multi-Tenant

### 4.1 Estrategia: Row-Level Security (RLS)

**Principio:** Cada fila de datos pertenece a un `user_id`. Aislamiento garantizado por queries filtradas + DB constraints.

### 4.2 Implementación

**1. Todas las tablas principales tienen `user_id`:**
```sql
-- Ejemplo: messages table
CREATE TABLE messages (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    -- ... otros campos
);

-- Índice para performance
CREATE INDEX idx_messages_user_id ON messages(user_id);
```

**2. SQLAlchemy Query Filter Automático:**
```python
# database/base.py
from sqlalchemy.orm import DeclarativeMeta

class TenantMixin:
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)

# Auto-filter en queries
from contextvars import ContextVar

current_user_id: ContextVar[UUID] = ContextVar('current_user_id')

class TenantQuery(Query):
    def __new__(cls, *args, **kwargs):
        # Auto-inject user_id filter if model has user_id
        query = super().__new__(cls, *args, **kwargs)
        if hasattr(query.column_descriptions[0]['type'], 'user_id'):
            user_id = current_user_id.get(None)
            if user_id:
                query = query.filter_by(user_id=user_id)
        return query

# Middleware
@app.middleware("http")
async def set_tenant_context(request: Request, call_next):
    user = request.state.user  # From JWT
    token = current_user_id.set(user.id)
    try:
        response = await call_next(request)
        return response
    finally:
        current_user_id.reset(token)
```

**3. Database Constraints:**
```sql
-- Ejemplo: un usuario no puede acceder a conversaciones de otro
CREATE POLICY user_isolation ON messages
    FOR ALL
    USING (user_id = current_setting('app.current_user_id')::uuid);

-- Activar RLS
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
```

### 4.3 Ventajas

✅ **Aislamiento garantizado:** Imposible acceder a datos de otro tenant  
✅ **Performance:** Un solo esquema, índices compartidos eficientes  
✅ **Simplicidad:** No requiere múltiples DBs o schemas  
✅ **Backup/Restore:** Simple, un solo database  
✅ **Escalabilidad:** Horizontal con sharding por user_id si es necesario  

### 4.4 Testing Multi-Tenancy

```python
# tests/test_multi_tenant.py
async def test_user_cannot_access_other_messages():
    user1 = await create_user("user1@test.com")
    user2 = await create_user("user2@test.com")
    
    msg1 = await create_message(user_id=user1.id, content="Private user 1")
    msg2 = await create_message(user_id=user2.id, content="Private user 2")
    
    # User 1 trying to access user 2's message
    with pytest.raises(NotFoundError):
        await get_message(msg2.id, current_user=user1)
    
    # User 2 can access their own
    result = await get_message(msg2.id, current_user=user2)
    assert result.content == "Private user 2"
```

---

## 5. Plan de Expansión Meta

### 5.1 Instagram

**Permisos Requeridos:**
- `instagram_basic` - Perfil básico
- `instagram_manage_messages` - Leer/enviar DMs
- `pages_messaging` - Necesario para DMs

**Meta App Review:**
1. Crear app en Meta Developer Console
2. Configurar Business Verification
3. Solicitar permisos avanzados con caso de uso detallado:
   - "Herramienta de gestión de mensajes para influencers"
   - Screenshots del producto
   - Video demo
4. Tiempo estimado: 2-4 semanas

**Conector:**
```python
# integrations/meta/instagram_connector.py
class InstagramConnector(BaseConnector):
    BASE_URL = "https://graph.instagram.com/v18.0"
    
    async def fetch_messages(self, account_id: str, since: datetime):
        # 1. Get Instagram Business Account ID
        # 2. GET /{ig-user-id}/conversations
        # 3. For each conversation: GET /{conversation-id}/messages
        # 4. Return as List[RawMessage]
    
    async def setup_webhook(self, account_id: str):
        # Subscribe to instagram topic
        # Webhook events: messages, messaging_postbacks
```

**Webhook Handler:**
```python
@router.post("/integrations/meta/webhook")
async def meta_webhook(request: Request):
    # 1. Verify signature
    signature = request.headers.get("X-Hub-Signature-256")
    if not verify_meta_signature(await request.body(), signature):
        raise HTTPException(status_code=403)
    
    # 2. Handle verification challenge (initial setup)
    if request.query_params.get("hub.mode") == "subscribe":
        return {"hub.challenge": request.query_params.get("hub.challenge")}
    
    # 3. Process event
    payload = await request.json()
    await process_meta_event.delay(payload)  # Celery task
    
    return {"status": "ok"}  # Must respond within 20s
```

**Mapeo al Modelo Unificado:**
```python
def normalize_instagram_message(raw: dict) -> UnifiedMessage:
    return UnifiedMessage(
        external_id=raw["id"],
        source=MessageSource.INSTAGRAM,
        sender_name=raw["from"]["username"],
        sender_username=raw["from"]["username"],
        sender_platform_id=raw["from"]["id"],
        body_text=raw["message"],
        sent_at=datetime.fromisoformat(raw["created_time"]),
        platform_metadata={
            "instagram_conversation_id": raw["conversation_id"],
            "message_type": raw.get("type", "text"),
        }
    )
```

**Lo que cambia:**
- ✅ Activar conector en `registry.py`
- ✅ Webhook ya está preparado
- ✅ Normalizer ya soporta el source
- ✅ Frontend ya muestra el badge "Instagram"
- ❌ **Cero cambios en el modelo de datos**
- ❌ **Cero cambios en la clasificación IA**

### 5.2 Facebook Messenger

Similar a Instagram, usa el mismo Graph API.

**Permisos:**
- `pages_show_list`
- `pages_messaging`
- `pages_manage_metadata`

**Conector:**
```python
class FacebookConnector(BaseConnector):
    BASE_URL = "https://graph.facebook.com/v18.0"
    
    async def fetch_messages(self, account_id: str, since: datetime):
        # GET /{page-id}/conversations
        # GET /{conversation-id}/messages
```

### 5.3 WhatsApp Business

**Más complejo:**
1. Requiere Meta Business Verification (puede tomar 1-2 semanas)
2. Necesitas un número de teléfono dedicado
3. Costo: ~$0.005-0.05 por mensaje dependiendo del país
4. Requiere WhatsApp Business API (no personal)

**Setup:**
1. Crear Meta Business Account
2. Verificar negocio con documentos
3. Agregar número de teléfono
4. Configurar WhatsApp Business API
5. Configurar webhook

**Permisos:**
- `whatsapp_business_messaging`
- `whatsapp_business_management`

**Conector:**
```python
class WhatsAppConnector(BaseConnector):
    BASE_URL = "https://graph.facebook.com/v18.0"
    
    async def fetch_messages(self, account_id: str, since: datetime):
        # WhatsApp es push-only via webhooks
        # No hay polling, solo webhook events
        pass
    
    async def send_message(self, account_id: str, to: str, content: str):
        # POST /{phone-number-id}/messages
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": content}
        }
```

**Webhook Events:**
```python
async def process_whatsapp_event(payload: dict):
    entry = payload["entry"][0]
    changes = entry["changes"][0]
    value = changes["value"]
    
    if "messages" in value:
        for message in value["messages"]:
            # Normalize and save
            await ingest_message(normalize_whatsapp_message(message))
```

### 5.4 TikTok

**Estado actual:** TikTok no tiene API pública para mensajes directos (DMs).

**Opciones:**
1. Esperar a que lancen API oficial
2. Integración vía "comentarios" (TikTok tiene API para comentarios públicos)
3. "Coming soon" indefinido en MVP

---

## 6. Buenas Prácticas

### 6.1 Estructura de Repositorio

```
/app/
├── backend/
│   ├── alembic/                    # DB migrations
│   │   ├── versions/
│   │   └── env.py
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app entry
│   │   ├── config.py               # Settings (Pydantic)
│   │   ├── database.py             # DB session, base
│   │   ├── dependencies.py         # FastAPI dependencies
│   │   │
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   ├── router.py
│   │   │   └── dependencies.py
│   │   │
│   │   ├── integrations/
│   │   │   ├── __init__.py
│   │   │   ├── base_connector.py
│   │   │   ├── registry.py
│   │   │   ├── gmail/
│   │   │   ├── calendar/
│   │   │   ├── meta/
│   │   │   └── router.py
│   │   │
│   │   ├── ingestion/
│   │   │   ├── __init__.py
│   │   │   ├── normalizer.py
│   │   │   ├── deduplicator.py
│   │   │   ├── tasks.py           # Celery tasks
│   │   │   └── webhook_handler.py
│   │   │
│   │   ├── ai/
│   │   │   ├── __init__.py
│   │   │   ├── classification_service.py
│   │   │   ├── prompts.py
│   │   │   ├── cache.py
│   │   │   └── router.py
│   │   │
│   │   ├── inbox/
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   └── router.py
│   │   │
│   │   ├── admin/
│   │   │   ├── __init__.py
│   │   │   ├── service.py
│   │   │   └── router.py
│   │   │
│   │   ├── billing/
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   └── router.py
│   │   │
│   │   └── utils/
│   │       ├── encryption.py
│   │       ├── rate_limiter.py
│   │       └── audit_logger.py
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py            # Pytest fixtures
│   │   ├── test_auth.py
│   │   ├── test_integrations.py
│   │   ├── test_classification.py
│   │   └── test_multi_tenant.py
│   │
│   ├── scripts/
│   │   ├── create_admin.py
│   │   ├── seed_db.py
│   │   └── cleanup_old_data.py
│   │
│   ├── requirements.txt
│   ├── requirements-dev.txt       # pytest, black, mypy, etc.
│   ├── pyproject.toml             # Black, isort, mypy config
│   ├── .env.example
│   ├── .env
│   └── README.md
│
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   └── favicon.ico
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── vite-env.d.ts
│   │   │
│   │   ├── components/           # Shared components
│   │   │   ├── ui/              # Base UI components
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Modal.tsx
│   │   │   │   └── Badge.tsx
│   │   │   ├── Layout.tsx
│   │   │   └── ProtectedRoute.tsx
│   │   │
│   │   ├── features/            # Feature-based structure
│   │   │   ├── auth/
│   │   │   │   ├── components/
│   │   │   │   ├── hooks/
│   │   │   │   └── api.ts
│   │   │   ├── landing/
│   │   │   ├── inbox/
│   │   │   ├── integrations/
│   │   │   └── admin/
│   │   │
│   │   ├── hooks/               # Global hooks
│   │   │   ├── useAuth.ts
│   │   │   └── useApi.ts
│   │   │
│   │   ├── lib/                 # Utilities
│   │   │   ├── api-client.ts
│   │   │   ├── auth-storage.ts
│   │   │   └── constants.ts
│   │   │
│   │   ├── types/               # TypeScript types
│   │   │   ├── auth.types.ts
│   │   │   ├── message.types.ts
│   │   │   └── api.types.ts
│   │   │
│   │   └── styles/
│   │       └── globals.css
│   │
│   ├── tests/
│   │   └── setup.ts
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   ├── .env.example
│   └── README.md
│
├── docs/
│   ├── ARCHITECTURE.md           # Este documento
│   ├── API.md                    # API documentation
│   ├── DEPLOYMENT.md
│   ├── INTEGRATIONS.md
│   └── DEVELOPMENT.md
│
├── scripts/
│   ├── setup.sh                  # Initial setup
│   └── deploy.sh
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
│
├── docker-compose.yml            # Local development
├── Dockerfile.backend
├── Dockerfile.frontend
├── .gitignore
└── README.md
```

### 6.2 Patrones de Código

**Service Layer Pattern:**
```python
# app/inbox/service.py
class InboxService:
    def __init__(self, db: Session):
        self.db = db
        self.message_repo = MessageRepository(db)
        self.classification_repo = ClassificationRepository(db)
    
    async def get_messages(
        self, 
        user_id: UUID, 
        filters: InboxFilters
    ) -> PaginatedResponse[MessageWithClassification]:
        # Business logic aquí
        messages = await self.message_repo.find_by_user(user_id, filters)
        return PaginatedResponse(items=messages, total=len(messages))

# app/inbox/router.py
@router.get("/messages")
async def get_messages(
    filters: InboxFilters = Depends(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = InboxService(db)
    return await service.get_messages(current_user.id, filters)
```

**Repository Pattern:**
```python
# app/inbox/repository.py
class MessageRepository:
    def __init__(self, db: Session):
        self.db = db
    
    async def find_by_user(
        self, 
        user_id: UUID, 
        filters: InboxFilters
    ) -> List[Message]:
        query = self.db.query(Message).filter(Message.user_id == user_id)
        
        if filters.source:
            query = query.filter(Message.source == filters.source)
        if filters.category:
            query = query.join(Classification).filter(
                Classification.category == filters.category
            )
        
        return query.all()
```

### 6.3 TypeScript y Validación

**Backend (Pydantic):**
```python
from pydantic import BaseModel, EmailStr, Field, validator

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=100)
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain digit')
        return v
```

**Frontend (Zod):**
```typescript
import { z } from 'zod';

export const userCreateSchema = z.object({
  email: z.string().email('Email inválido'),
  password: z.string()
    .min(8, 'Mínimo 8 caracteres')
    .regex(/[A-Z]/, 'Debe contener mayúscula')
    .regex(/[0-9]/, 'Debe contener número'),
  fullName: z.string().min(2).max(100),
});

export type UserCreate = z.infer<typeof userCreateSchema>;
```

### 6.4 Tests

**Backend Tests:**
```python
# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def db_session():
    engine = create_engine("postgresql://test:test@localhost/test_db")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    yield session
    
    session.rollback()
    session.close()

@pytest.fixture
def test_user(db_session):
    user = User(email="test@example.com", ...)
    db_session.add(user)
    db_session.commit()
    return user

# tests/test_inbox.py
async def test_get_messages_returns_only_user_messages(db_session, test_user):
    # Arrange
    other_user = User(email="other@example.com", ...)
    db_session.add(other_user)
    
    msg1 = Message(user_id=test_user.id, content="User 1 message")
    msg2 = Message(user_id=other_user.id, content="User 2 message")
    db_session.add_all([msg1, msg2])
    db_session.commit()
    
    # Act
    service = InboxService(db_session)
    result = await service.get_messages(test_user.id, InboxFilters())
    
    # Assert
    assert len(result.items) == 1
    assert result.items[0].id == msg1.id
```

### 6.5 Linters y Formatters

**Python:**
```toml
# pyproject.toml
[tool.black]
line-length = 100
target-version = ['py311']

[tool.isort]
profile = "black"
line_length = 100

[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
```

**TypeScript:**
```json
// tsconfig.json
{
  "compilerOptions": {
    "strict": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "strictFunctionTypes": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "esModuleInterop": true
  }
}

// .eslintrc.json
{
  "extends": [
    "eslint:recommended",
    "plugin:@typescript-eslint/recommended",
    "plugin:react/recommended",
    "plugin:react-hooks/recommended"
  ],
  "rules": {
    "@typescript-eslint/explicit-function-return-type": "warn",
    "react/react-in-jsx-scope": "off"
  }
}
```

### 6.6 Migrations (Alembic)

```bash
# Crear migration
alembic revision --autogenerate -m "Add classifications table"

# Aplicar migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

```python
# alembic/versions/001_initial.py
def upgrade():
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('password_hash', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    op.create_index('idx_users_email', 'users', ['email'])

def downgrade():
    op.drop_index('idx_users_email')
    op.drop_table('users')
```

### 6.7 Documentación

**API Docs (automático con FastAPI):**
- Swagger UI: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc`
- OpenAPI JSON: `http://localhost:8001/openapi.json`

**README Template:**
```markdown
# NEXA - Asistente AI para Influencers

## Setup Rápido

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
yarn install
yarn dev
```

## Environment Variables

Ver `.env.example` para todas las variables requeridas.

## Testing

```bash
# Backend
pytest

# Frontend
yarn test
```

## Deployment

Ver `docs/DEPLOYMENT.md`
```

---

## 7. Seguridad

### 7.1 Cifrado de Tokens OAuth

**Problema:** Los tokens OAuth son credenciales sensibles que dan acceso a cuentas de usuario.

**Solución:** Cifrado simétrico con Fernet (AES-128)

```python
# app/utils/encryption.py
from cryptography.fernet import Fernet
import os

# Generar key: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY").encode()
cipher = Fernet(ENCRYPTION_KEY)

def encrypt_token(token: str) -> str:
    return cipher.encrypt(token.encode()).decode()

def decrypt_token(encrypted_token: str) -> str:
    return cipher.decrypt(encrypted_token.encode()).decode()

# Uso en models
class OAuthAccount(Base):
    access_token_encrypted = Column(String, nullable=False)
    
    @property
    def access_token(self) -> str:
        return decrypt_token(self.access_token_encrypted)
    
    @access_token.setter
    def access_token(self, value: str):
        self.access_token_encrypted = encrypt_token(value)
```

### 7.2 Rotación de Tokens

```python
# app/integrations/gmail/connector.py
async def refresh_access_token(self, account: OAuthAccount) -> str:
    if account.token_expires_at > datetime.utcnow() + timedelta(minutes=5):
        return account.access_token  # Still valid
    
    # Refresh
    response = await self.oauth_client.refresh_token(account.refresh_token)
    
    # Update in DB
    account.access_token = response["access_token"]
    account.token_expires_at = datetime.utcnow() + timedelta(seconds=response["expires_in"])
    await self.db.commit()
    
    # Log for audit
    logger.info(f"Token refreshed for account {account.id}")
    
    return account.access_token
```

### 7.3 Gestión de Secretos

```bash
# .env (NUNCA commitear)
DATABASE_URL=postgresql://user:pass@localhost/nexa
REDIS_URL=redis://localhost:6379
ENCRYPTION_KEY=<generated-key>
JWT_SECRET_KEY=<generated-key>
EMERGENT_LLM_KEY=<from-platform>

# Google OAuth
GOOGLE_CLIENT_ID=<from-google-console>
GOOGLE_CLIENT_SECRET=<from-google-console>

# Meta OAuth (cuando se obtenga)
META_APP_ID=<from-meta-console>
META_APP_SECRET=<from-meta-console>
META_WEBHOOK_SECRET=<generated-key>
```

**Kubernetes Secrets (producción):**
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: nexa-secrets
type: Opaque
data:
  database-url: <base64-encoded>
  encryption-key: <base64-encoded>
  jwt-secret: <base64-encoded>
```

### 7.4 Rate Limiting

```python
# app/utils/rate_limiter.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# En router
@router.post("/auth/login")
@limiter.limit("5/minute")  # Max 5 intentos por minuto
async def login(request: Request, credentials: LoginCredentials):
    ...

# Rate limit por usuario autenticado
@limiter.limit("1000/hour", key_func=lambda: current_user.id)
async def get_messages():
    ...
```

### 7.5 Protección de Endpoints

```python
# app/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    payload = decode_jwt(token)
    
    user = db.query(User).filter(User.id == payload["sub"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return user

async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# Uso
@router.get("/admin/users")
async def get_all_users(admin: User = Depends(require_admin)):
    ...
```

### 7.6 Auditoría

```python
# app/utils/audit_logger.py
async def log_audit_event(
    db: Session,
    user_id: Optional[UUID],
    action: str,
    resource_type: str,
    resource_id: Optional[UUID],
    request: Request,
    details: dict = None
):
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent"),
        details=details
    )
    db.add(audit_log)
    await db.commit()

# Uso en endpoints sensibles
@router.delete("/integrations/gmail/disconnect")
async def disconnect_gmail(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    request: Request = None
):
    # Disconnect logic...
    
    await log_audit_event(
        db=db,
        user_id=current_user.id,
        action="INTEGRATION_DISCONNECTED",
        resource_type="oauth_account",
        resource_id=account.id,
        request=request,
        details={"provider": "gmail"}
    )
```

### 7.7 Política de Retención y Borrado

```python
# app/utils/retention.py
from datetime import datetime, timedelta

RETENTION_POLICIES = {
    'messages': 365,          # días
    'classifications': 365,
    'audit_logs': 730,
    'deleted_user_data': 30,  # soft delete grace period
}

async def cleanup_old_messages(db: Session):
    cutoff = datetime.utcnow() - timedelta(days=RETENTION_POLICIES['messages'])
    
    # Archivar a cold storage (S3) antes de borrar
    old_messages = db.query(Message).filter(Message.created_at < cutoff).all()
    await archive_to_s3(old_messages)
    
    # Borrar de DB
    db.query(Message).filter(Message.created_at < cutoff).delete()
    db.commit()
    
    logger.info(f"Cleaned up {len(old_messages)} messages older than {cutoff}")

async def purge_deleted_users(db: Session):
    cutoff = datetime.utcnow() - timedelta(days=RETENTION_POLICIES['deleted_user_data'])
    
    users_to_purge = db.query(User).filter(
        User.deleted_at.isnot(None),
        User.deleted_at < cutoff
    ).all()
    
    for user in users_to_purge:
        # Cascade delete (messages, classifications, etc.)
        db.delete(user)
    
    db.commit()
    logger.info(f"Purged {len(users_to_purge)} deleted users")
```

### 7.8 CORS y Security Headers

```python
# app/main.py
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Dev
        "https://nexa.app",       # Production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security headers
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
```

### 7.9 Input Sanitization

```python
# app/utils/sanitization.py
import bleach

def sanitize_html(content: str) -> str:
    """Remove dangerous HTML tags but keep formatting"""
    allowed_tags = ['p', 'br', 'strong', 'em', 'u', 'a', 'ul', 'ol', 'li']
    allowed_attrs = {'a': ['href', 'title']}
    return bleach.clean(content, tags=allowed_tags, attributes=allowed_attrs)

def sanitize_text(content: str) -> str:
    """Strip all HTML"""
    return bleach.clean(content, tags=[], strip=True)

# Uso en schemas
class MessageCreate(BaseModel):
    content: str
    
    @validator('content')
    def sanitize_content(cls, v):
        return sanitize_text(v)  # o sanitize_html si permite HTML
```

---

## 📝 Resumen Ejecutivo

### ✅ Lo que este documento garantiza:

1. **Arquitectura Escalable:** Diseñada para crecer de 10 a 10,000+ usuarios
2. **Modularidad:** Agregar integraciones nuevas = activar conector, no reescribir
3. **Seguridad:** Cifrado, auditoría, rate limiting, RBAC desde día 1
4. **Multi-Tenancy:** Aislamiento garantizado por diseño
5. **Performance:** Caching, índices, queries optimizados
6. **Mantenibilidad:** Código limpio, tests, migrations, documentación
7. **Compliance:** Retención de datos, auditoría, borrado seguro

### 🎯 Próximos Pasos:

1. **Revisar y aprobar este documento**
2. **Implementar MVP (Fase 1):**
   - Backend skeleton + DB setup
   - Auth + RBAC
   - Gmail + Calendar integration (real)
   - AI classification con GPT-5.2
   - Dashboard + Admin panel
   - Mock para Meta integrations (UI lista)
3. **Testing y deployment**
4. **Aplicar para Meta App Review**
5. **Activar Instagram/Facebook/WhatsApp** (solo cambios de configuración)

### 📊 Estimación de Esfuerzo:

| Fase | Descripción | Tiempo Estimado |
|------|-------------|-----------------|
| 1A | Backend core + DB + Auth | 3-4 días |
| 1B | Gmail + Calendar integration | 2-3 días |
| 1C | AI classification service | 2 días |
| 1D | Frontend (Landing + Dashboard) | 4-5 días |
| 1E | Admin panel | 2 días |
| 1F | Testing + fixes | 2-3 días |
| **TOTAL MVP** | **Funcional end-to-end** | **2-3 semanas** |

---

**Documento preparado por:** Sistema de Arquitectura NEXA  
**Versión:** 1.0  
**Última actualización:** Enero 2025

---

## Apéndice A: Comandos Útiles

```bash
# Development
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
celery -A app.celery_app worker --loglevel=info
celery -A app.celery_app beat --loglevel=info

# Database
alembic upgrade head
alembic downgrade -1
alembic revision --autogenerate -m "Migration name"

# Testing
pytest -v
pytest --cov=app tests/

# Linting
black app/
isort app/
mypy app/
flake8 app/

# Frontend
yarn dev
yarn build
yarn test
yarn lint
```

## Apéndice B: Variables de Entorno Completas

```bash
# Backend (.env)
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/nexa
REDIS_URL=redis://localhost:6379/0

# Security
JWT_SECRET_KEY=<generate-with: openssl rand -hex 32>
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=30
ENCRYPTION_KEY=<generate-with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())">

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8001/api/integrations/gmail/callback

# Meta OAuth (future)
META_APP_ID=
META_APP_SECRET=
META_WEBHOOK_SECRET=
META_REDIRECT_URI=http://localhost:8001/api/integrations/meta/callback

# AI
EMERGENT_LLM_KEY=<from-platform>
OPENAI_MODEL=gpt-5.2
OPENAI_TEMPERATURE=0.3

# Celery
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# App Config
ENVIRONMENT=development  # development, staging, production
DEBUG=true
CORS_ORIGINS=http://localhost:3000,https://nexa.app
RATE_LIMIT_PER_MINUTE=60

# Frontend (.env)
REACT_APP_API_URL=http://localhost:8001/api
REACT_APP_ENVIRONMENT=development
```

---

**FIN DEL DOCUMENTO DE ARQUITECTURA**
