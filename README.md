# SentinelDesk

A multi-tenant SOC (Security Operations Center) monitoring dashboard — portfolio project for learning full-stack development.

**Note:** This is a learning/portfolio project with synthetic demo data only. Not a production security product.

## Screenshots

| Login | Alerts (Acme) | Alert Detail |
|-------|---------------|--------------|
| ![Login](docs/screenshots/01-login.png) | ![Alerts Acme](docs/screenshots/02-alerts-acme.png) | ![Alert Detail](docs/screenshots/03-alert-detail.png) |

| Cases (Acme) | Case Detail | Globex Alerts |
|--------------|-------------|---------------|
| ![Cases Acme](docs/screenshots/04-cases-acme.png) | ![Case Detail](docs/screenshots/05-case-detail.png) | ![Globex Alerts](docs/screenshots/06-globex-alerts.png) |

| Globex Cases |
|--------------|
| ![Globex Cases](docs/screenshots/07-globex-cases.png) |

## Tech Stack

- **Frontend:** Next.js 14, React 18, TypeScript, Tailwind CSS
- **Backend:** Python 3.11, FastAPI, SQLAlchemy 2.0, Alembic
- **Database:** PostgreSQL 16 (via Docker)
- **Authentication:** JWT with bcrypt password hashing
- **Development:** Docker Compose, Git/GitHub

## Project Structure

```
sentinel-desk/
├── frontend/                 # Next.js application
│   ├── src/
│   │   ├── app/              # App Router pages
│   │   │   ├── alerts/       # Alerts list & detail
│   │   │   ├── cases/        # Cases list & detail
│   │   │   ├── login/        # Login page
│   │   │   ├── layout.tsx    # Root layout with providers
│   │   │   └── page.tsx      # Home (redirects based on auth)
│   │   ├── components/       # Reusable UI components
│   │   │   ├── LoadingSkeleton.tsx
│   │   │   ├── EmptyState.tsx
│   │   │   ├── ErrorState.tsx
│   │   │   ├── PageHeader.tsx
│   │   │   └── Navigation.tsx
│   │   ├── lib/              # Utilities
│   │   │   ├── api.ts        # Axios instance with JWT interceptor
│   │   │   └── auth.tsx      # AuthContext (login/logout/token)
│   │   └── types/            # TypeScript types (if any)
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.ts
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── api/              # API routes
│   │   │   ├── auth.py       # Login, /me endpoint
│   │   │   ├── alerts.py     # Alert CRUD (tenant-scoped)
│   │   │   ├── cases.py      # Case CRUD (tenant-scoped)
│   │   │   └── users.py      # User listing for assignees
│   │   ├── core/
│   │   │   ├── config.py     # Pydantic Settings
│   │   │   └── security.py   # JWT, password hashing
│   │   ├── db/
│   │   │   ├── session.py    # SQLAlchemy engine/session
│   │   │   └── base.py       # Declarative base
│   │   ├── models/           # SQLAlchemy models
│   │   │   ├── tenant.py
│   │   │   ├── user.py
│   │   │   ├── alert.py
│   │   │   └── case.py
│   │   ├── schemas/          # Pydantic schemas
│   │   │   ├── auth.py
│   │   │   ├── alert.py
│   │   │   └── case.py
│   │   └── main.py           # FastAPI app factory
│   ├── alembic/              # Database migrations
│   │   ├── versions/
│   │   └── env.py
│   ├── seed_demo_data.py     # Synthetic demo data
│   ├── test_tenant_isolation.py
│   ├── requirements.txt
│   └── .venv/                # Python virtual environment (ignored)
├── docker-compose.yml        # PostgreSQL service
├── docs/
│   └── screenshots/          # UI screenshots
├── .gitignore
└── README.md
```

## Features

### Multi-Tenant Architecture
- **Tenant isolation** enforced at database level via `tenant_id` foreign keys
- **Row-level security**: Every query automatically filters by authenticated user's tenant
- **Cross-tenant access blocked**: Returns 404 (not 403) to avoid leaking resource existence
- **Cascade deletes**: Deleting a tenant removes all associated users, alerts, cases

### Authentication & Authorization
- JWT-based stateless authentication
- bcrypt password hashing
- Token contains: `user_id`, `tenant_id`, `email`, `role`
- Protected routes via FastAPI dependencies
- Frontend AuthContext with localStorage persistence

### Alerts Management
- List with pagination, severity/status filters
- Detail view with source info, raw event JSON (pretty-printed)
- Status transitions: Open → Investigating → Resolved/False Positive
- Link to related case

### Cases & Analyst Workflow
- List with status/priority/assignee filters
- Detail view with description, metadata
- Status updates: Open → In Progress → Awaiting Info → Resolved → Closed
- Assignee selection from tenant users
- Auto-set `resolved_at` timestamp
- Link to source alert

### UI/UX Polish
- Loading skeletons for all data-fetching states
- Empty states with helpful messages and actions
- Error states with retry/go back options
- Responsive design: table on desktop, card view on mobile
- Top navigation bar with active tab indication
- Cross-navigation between alerts and cases

## Demo Accounts

| Email | Password | Tenant | Role |
|-------|----------|--------|------|
| analyst@acme.com | demo123 | Acme Corporation | Analyst |
| analyst@globex.com | demo123 | Globex Inc | Analyst |

Additional users exist (admin, viewer) but analyst is recommended for full workflow.

## Getting Started

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Docker Desktop

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/Anirudha149/sentinel-desk.git
cd sentinel-desk

# 2. Start PostgreSQL
docker compose up -d

# 3. Backend setup
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt

# Seed demo data (creates 2 tenants, 5 users, 5 alerts, 5 cases)
python seed_demo_data.py

# Start backend
uvicorn app.main:app --reload --port 8000

# 4. Frontend setup (new terminal)
cd ../frontend
npm install
npm run dev

# 5. Open http://localhost:3000
# Login with analyst@acme.com / demo123
```

### Verify Tenant Isolation

1. Login as Acme analyst → see 3 alerts, 3 cases
2. Login as Globex analyst → see 2 alerts, 2 cases
3. Attempt cross-tenant access via API → returns 404

## Database Schema

```
tenants (id, name, slug, created_at, updated_at)
users (id, tenant_id, email, hashed_password, full_name, role, is_active, created_at, updated_at)
alerts (id, tenant_id, title, description, severity, status, source, source_event_id, raw_data, created_at, updated_at)
cases (id, tenant_id, alert_id, assignee_id, title, description, status, priority, created_at, updated_at, resolved_at)
```

Indexes on `tenant_id`, `created_at`, `status` for query performance.

## API Documentation

Start backend and visit: http://localhost:8000/docs

Key endpoints:
- `POST /auth/login` — Get JWT token
- `GET /auth/me` — Current user + tenant info
- `GET /alerts` — List alerts (with filters)
- `GET /alerts/{id}` — Alert detail
- `GET /cases` — List cases (with filters)
- `GET /cases/{id}` — Case detail
- `PATCH /cases/{id}` — Update status/assignee
- `GET /users` — List tenant users (for assignee dropdown)

## Development Notes

### Adding a Migration
```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Running Tests
```bash
cd backend
python test_tenant_isolation.py
```

### Code Quality
- TypeScript strict mode on frontend
- Pydantic validation on backend
- ESLint + Prettier configured

## Architecture Decisions

1. **Separate frontend/backend folders** — Clear separation of concerns, independent deployment possible
2. **UUID primary keys** — Better for distributed systems, no enumeration attacks
3. **Enum types in database** — Data integrity for severity/status/priority/role
4. **JWT in Authorization header** — Stateless, scalable, works with mobile/clients
5. **localStorage for token** — Simple for demo; production would use httpOnly cookies
6. **404 for cross-tenant access** — Security through obscurity; doesn't reveal resource existence
7. **Alembic for migrations** — Version-controlled schema changes

## Future Enhancements

- [ ] Real-time updates via WebSockets
- [ ] Role-based access control (admin/analyst/viewer)
- [ ] Alert acknowledgment and commenting
- [ ] Case activity timeline/history
- [ ] Dashboard with metrics/charts
- [ ] Email notifications
- [ ] Automated alert enrichment (threat intel lookup)
- [ ] Multi-factor authentication

## License

MIT — Portfolio project for educational purposes.

---

**Built with** Next.js, FastAPI, PostgreSQL, Docker, TypeScript, Tailwind CSS