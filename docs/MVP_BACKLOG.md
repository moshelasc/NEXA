# 🎯 NEXA - MVP Backlog

**Objetivo:** Lanzar MVP funcional con Gmail real + IA clasificación + Arquitectura lista para Meta

**Timeline:** 2-3 semanas

---

## ✅ MUST-HAVE FEATURES (MVP)

### 🏗️ Week 1: Infrastructure & Auth

#### Database & Migrations
- [x] Alembic setup
- [ ] Migration 001: tenants, users, memberships
- [ ] Migration 002: integrations, conversations, messages
- [ ] Migration 003: classifications, feedback
- [ ] Migration 004: audit_logs, sync_runs, webhook_events
- [ ] Migration 005: subscriptions, plans
- [ ] Seed script: default plans (Free, Pro, Enterprise)
- [ ] Seed script: superadmin user

#### Authentication & Authorization
- [ ] JWT handler (access + refresh tokens)
- [ ] User registration endpoint
- [ ] User login endpoint
- [ ] Password hashing (bcrypt)
- [ ] OAuth state manager (signed states)
- [ ] Auth middleware
- [ ] Tenant context middleware
- [ ] RLS fail-closed policies
- [ ] Permission checker dependency

#### Core Services
- [ ] Encryption service (token encryption)
- [ ] Audit logging service
- [ ] Rate limiter setup

---

### 📧 Week 1-2: Gmail Integration (Real)

#### OAuth Flow
- [ ] Get auth URL endpoint (with signed state)
- [ ] OAuth callback handler
- [ ] State verification
- [ ] Token exchange
- [ ] Store platform account ID in metadata

#### GmailConnector
- [ ] Base connector interface
- [ ] Gmail connector implementation
- [ ] Fetch messages (polling)
- [ ] Normalize Gmail → UnifiedMessage
- [ ] Parse attachments
- [ ] Refresh token logic
- [ ] Error handling & retries

#### Sync System
- [ ] Celery + Redis setup
- [ ] Sync scheduler (Celery Beat every 5min)
- [ ] Deduplication service
- [ ] Conversation threading
- [ ] Sync status tracking
- [ ] Error notifications

#### Future-Ready
- [ ] Webhook endpoint structure (Gmail Pub/Sub)
- [ ] Documentation: Gmail Push migration path

---

### 🤖 Week 2: AI Classification

#### OpenAI Integration
- [ ] Emergent LLM Key setup
- [ ] OpenAI client wrapper
- [ ] Classification prompt engineering
- [ ] Structured output parsing (JSON mode)
- [ ] Error handling & fallbacks

#### Classification Service
- [ ] Phase 1 guardrails (no generation)
- [ ] Classify message endpoint
- [ ] Batch classification
- [ ] Confidence scoring
- [ ] Validation logic

#### Caching Layer
- [ ] Redis cache setup
- [ ] Cache key strategy (content hash)
- [ ] TTL management (7 days)
- [ ] Cache invalidation on reclassification

#### User Feedback
- [ ] Reclassify endpoint
- [ ] Save to user_feedback table
- [ ] Update classification
- [ ] Audit logging

---

### 🌐 Week 2-3: Frontend MVP

#### Landing Page
- [ ] Hero section
- [ ] Features showcase
- [ ] Pricing table (3 plans)
- [ ] Contact form
- [ ] FAQ section
- [ ] Responsive design

#### Auth Pages
- [ ] Register page
- [ ] Login page
- [ ] Email verification flow
- [ ] Password reset flow
- [ ] Social login UI (future)

#### Dashboard
- [ ] Layout with sidebar
- [ ] Tenant selector (if multiple)
- [ ] Navigation
- [ ] User menu
- [ ] Notifications area

#### Integrations Page
- [ ] List available integrations
- [ ] Gmail: Connect button → OAuth
- [ ] Calendar: Connect button → OAuth
- [ ] Instagram/Facebook/WhatsApp: "Coming Soon" badge
- [ ] Connected accounts list
- [ ] Disconnect functionality
- [ ] Last sync status

#### Inbox UI
- [ ] Tabs: All / Fans / Business / Needs Reply
- [ ] Message list (virtualized)
- [ ] Message card with:
  - Sender info
  - Subject/preview
  - AI summary badge
  - Category badge (fan/business)
  - Priority indicator
  - Timestamp
- [ ] Message detail modal
- [ ] Reclassify modal
- [ ] Mark as read/unread
- [ ] Archive functionality
- [ ] Search bar
- [ ] Filters (source, date, priority)
- [ ] Pagination

#### Settings
- [ ] Profile settings
- [ ] Tenant settings
- [ ] Notification preferences
- [ ] API keys display (for future)

---

### 📱 Week 3: Meta Readiness + Admin

#### Meta Connectors (Disabled)
- [ ] InstagramConnector skeleton
- [ ] FacebookConnector skeleton
- [ ] WhatsAppBusinessConnector skeleton
- [ ] Webhook handler (signature verification)
- [ ] Payload → tenant_id mapper
- [ ] Mock data generation
- [ ] "Activate" toggle in admin

#### WhatsApp Specifics
- [ ] whatsapp_pricing_config table
- [ ] whatsapp_message_templates table
- [ ] whatsapp_message_logs table
- [ ] Pricing service (DB-driven)
- [ ] Template management UI (Phase 2 prep)
- [ ] Cost estimation logic
- [ ] Seed script: example pricing

#### Admin Panel (Superadmin)
- [ ] Dashboard with metrics
  - Total tenants
  - Active users
  - Messages processed (24h/7d/30d)
  - Integration status
  - AI usage
- [ ] User management
  - List all users
  - Search & filter
  - View details
  - Suspend/activate
- [ ] Tenant management
  - List all tenants
  - View details
  - Subscription info
  - Force sync
- [ ] Impersonate function
  - Reason required
  - Session time-limited (1h)
  - Audit logging
  - Frontend banner
  - End session button
- [ ] Audit logs viewer
  - Filter by action, tenant, user
  - Export functionality
- [ ] Integration monitor
  - Status by tenant
  - Error tracking
  - Resync trigger
- [ ] WhatsApp pricing admin
  - View current pricing
  - Update rates
  - History view

---

### 🔒 Week 3: Security & Performance

#### Security
- [ ] RLS fail-closed tests
- [ ] OAuth CSRF tests
- [ ] Impersonation audit tests
- [ ] Token encryption tests
- [ ] Rate limiting tests
- [ ] SQL injection prevention audit

#### Performance
- [ ] Composite indexes (tenant + time)
- [ ] Query optimization
- [ ] N+1 query detection
- [ ] Connection pooling
- [ ] Redis caching strategy
- [ ] Load testing (100 concurrent users)

#### Monitoring
- [ ] Health check endpoint
- [ ] Prometheus metrics (if available)
- [ ] Error tracking (Sentry or similar)
- [ ] Slow query logging

#### Data Retention
- [ ] Retention policy documented
- [ ] Archive script skeleton
- [ ] S3 setup for archives (future)
- [ ] Purge script (dry-run mode)

---

### 📝 Week 3: Testing & Documentation

#### Backend Tests
- [ ] Auth tests (register, login, JWT)
- [ ] RLS multi-tenancy tests
- [ ] OAuth flow tests
- [ ] Gmail sync tests
- [ ] Classification tests (mocked OpenAI)
- [ ] Webhook tests
- [ ] API integration tests

#### Frontend Tests
- [ ] Component tests (Jest)
- [ ] E2E tests (Playwright) - basic flows
  - Register → Login
  - Connect Gmail
  - View inbox
  - Reclassify message

#### Documentation
- [ ] README.md (setup instructions)
- [ ] API documentation (OpenAPI)
- [ ] Environment variables guide
- [ ] Deployment guide
- [ ] Contributing guide
- [ ] Architecture doc (already done)

---

## 🚫 OUT OF SCOPE (Post-MVP)

### Phase 2 Features
- [ ] AI draft generation
- [ ] Auto-reply with approval
- [ ] Calendar integration (scheduling)
- [ ] Gmail push notifications (Pub/Sub)
- [ ] WhatsApp template creation UI
- [ ] Bulk actions (archive, mark read)
- [ ] Advanced search (full-text)
- [ ] Export data
- [ ] Mobile app
- [ ] Webhook API for customers
- [ ] Zapier integration
- [ ] Custom fields & tags
- [ ] Team collaboration features
- [ ] Analytics dashboard

### Meta Activation (Depends on Approval)
- [ ] Meta App Review submission
- [ ] Instagram Business verification
- [ ] Facebook Page connection
- [ ] WhatsApp Business setup
- [ ] Webhook verification with Meta
- [ ] Production testing with real accounts

### Billing Integration
- [ ] Stripe integration
- [ ] Payment method management
- [ ] Subscription upgrade flow
- [ ] Usage-based billing
- [ ] Invoice generation

---

## 📊 Definition of Done (MVP)

### Functional Requirements
✅ User can register and create a tenant
✅ User can connect Gmail via OAuth
✅ Messages are synced every 5 minutes
✅ AI classifies messages (fan/business + priority)
✅ User can view inbox with classifications
✅ User can reclassify messages manually
✅ Superadmin can impersonate tenants
✅ All actions are audited
✅ Meta integrations show "Coming Soon"

### Non-Functional Requirements
✅ RLS prevents cross-tenant data access
✅ OAuth state is signed (CSRF protection)
✅ Tokens are encrypted in DB
✅ API is versioned (/api/v1)
✅ Response time < 500ms (p95)
✅ Uptime > 99% (during MVP testing)

### Documentation
✅ Architecture document complete
✅ API documented (OpenAPI)
✅ Setup instructions in README
✅ Environment variables documented

### Testing
✅ Unit test coverage > 70%
✅ Critical paths have E2E tests
✅ Load tested (100 concurrent users)
✅ Security audit passed (no critical issues)

---

## 🎯 Success Metrics (MVP Launch)

- 10+ beta users onboarded
- 1000+ messages processed
- 95%+ classification accuracy (user feedback)
- < 5 critical bugs reported
- Meta App Review submitted

---

**Last Updated:** January 2025
**Status:** Ready for Implementation ✅
