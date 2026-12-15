# Help Desk API

A FastAPI backend for ticket management, built incrementally while learning backend engineering fundamentals (CRUD, pagination, migrations, auth, caching, background jobs).

## Stack

- **FastAPI** — web framework
- **PostgreSQL** (via Docker) — database
- **SQLAlchemy** — ORM (plain Column/relationship style, not SQLModel)
- **Alembic** — migrations
- **pytest** — testing

## Setup

1. Clone the repo and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Copy the env example and fill in your values:
   ```bash
   cp .env.example .env
   ```

3. Start Postgres via Docker:
   ```bash
   docker compose up -d db
   ```

4. Run migrations:
   ```bash
   alembic upgrade head
   ```

## Environment Variables

| Variable       | Description                          | Example                                      |
|----------------|---------------------------------------|-----------------------------------------------|
| `DATABASE_URL` | Postgres connection string            | `postgresql://user:pass@localhost:5432/helpdesk` |

## Running the API

```bash
uvicorn app.main:app --reload
```

API available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## Running Tests

Tests run against a separate test database so they never touch dev data.

```bash
pytest
```

Run a single test:
```bash
pytest -k test_filter_tickets_by_status
```

## Endpoints

| Method | Path            | Description                          |
|--------|-----------------|----------------------------------------|
| GET    | `/health`       | DB connectivity check                  |
| POST   | `/tickets/`     | Create a ticket                        |
| GET    | `/tickets/`     | List tickets (filter, paginate, sort)  |
| GET    | `/tickets/{id}` | Get one ticket                         |
| PUT    | `/tickets/{id}` | Full update                            |
| PATCH  | `/tickets/{id}` | Partial update (status, priority only) |
| DELETE | `/tickets/{id}` | Delete a ticket                        |

## Status

Day 1–5 of a 15-day build plan (backend CRUD → auth → async/background jobs → Docker/CI). See daily logs in `/logs` for what was learned/broken/fixed each day.

## Auth Flow

\`\`\`mermaid
sequenceDiagram
    participant Client
    participant API
    participant DB

    Note over Client,API: Login
    Client->>API: POST /auth/login (username, password)
    API->>DB: verify_password(hashed_password)
    DB-->>API: user record
    API-->>Client: 200 { access_token, refresh_token }

    Note over Client,API: Authenticated request
    Client->>API: GET /tickets (Authorization: Bearer access_token)
    API->>API: decode_access_token() — verify signature + exp
    API-->>Client: 200 [tickets]

    Note over Client,API: Access token expires
    Client->>API: GET /tickets (Authorization: Bearer <expired>)
    API-->>Client: 401 Unauthorized

    Note over Client,API: Refresh
    Client->>API: POST /auth/refresh { refresh_token }
    API->>DB: get_by_hash(refresh_token) — check revoked, expired
    DB-->>API: refresh token row
    API->>DB: rotate() — revoke old, insert new refresh token
    API-->>Client: 200 { new access_token, new refresh_token }

    Note over Client,API: Reused (old) refresh token
    Client->>API: POST /auth/refresh { old_refresh_token }
    API->>DB: get_by_hash() → row.revoked == true
    API->>DB: revoke_all_for_user() — kill every session
    API-->>Client: 401 "Refresh token reuse detected; all sessions revoked"
\`\`\`

**Access tokens** are short-lived JWTs (`ACCESS_TOKEN_EXPIRE_MINUTES`), stateless and verified by signature — no DB lookup needed per request.

**Refresh tokens** are long-lived, opaque random strings (`secrets.token_urlsafe`), stored server-side as a SHA-256 hash with an expiry and a `revoked` flag. Each refresh call rotates the token: the old one is marked revoked and a new one issued. If a revoked refresh token is ever replayed, every session for that user is revoked — this is the reuse-detection defense from D09.