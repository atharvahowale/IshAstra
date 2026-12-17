# IshAstra

**Version:** 4.0.0 | **Port:** 8000 | **Stack:** Python 3.12+, FastAPI, PostgreSQL, Redis, Docker Compose

## What
Authorization-First Security Assessment Platform — Scope Gate, Adapters, Findings and Evidence. Every outbound connection is validated against an authorization document before any network contact. Runs Nuclei, nmap, SQLMap, Nikto through adapters that re-check the gate and emit normalized findings.

## Quick Start

```bash
./setup.sh              # First-time setup
ishastra demo           # Run demo (SQLite, localhost-only scope)
# OR
docker compose up -d    # Production stack (requires .env configured)
```

## Commands

```bash
# Development
pip install -c constraints.txt -e ".[dev]"   # Install dependencies
ishastra serve --host 0.0.0.0 --port 8000    # Start dev server
ruff check src tests scripts                 # Run linter
ruff format --check src tests scripts        # Check formatting
mypy src/                                     # Type checking

# CLI Commands
ishastra demo                                 # Run demo (SQLite, localhost scope)
ishastra assess run --target https://example.com --profile web  # Run assessment (scope.json required)
ishastra assess status <job-id>              # Check job status
ishastra assess list                          # List jobs
ishastra grant --program "My Program" --authorized-by "Me" --ref "ticket-123" --include "example.com" --network "192.0.2.0/24" --port 443 --days 30 --out scope.json  # Create signed scope document
ishastra gate --grant scope.json --host example.com --port 443  # Test scope gate decision
ishastra verify proof.json --gate-key gate-public.pem  # Verify audit chain
ishastra bundle --job <id> --scope scope.json --key key.pem --kid <kid> -o evidence.zip
ishastra bundle --verify evidence.zip --jwks jwks.json  # Verify evidence bundle
ishastra scope sign --scope scope.json --key key.pem --kid <kid>  # Sign scope document
ishastra migrate                              # Run DB migrations
ishastra backup --verify                      # Create verified backup
ishastra worker                               # Start queue worker (queue mode via ISHASTRA_QUEUE_MODE)
ishastra worker gateway                       # Start egress gateway

# Testing
pytest tests/ -v                              # Run all tests
pytest tests/unit/ -v                         # Unit tests only
pytest tests/integration/ -v                  # Integration tests (require nmap/nuclei)
python -m ishastra.lab --report lab-eval.json  # Detection benchmark

# Docker
cp .env.example .env
# Edit .env with your secrets
docker compose up -d --build                  # Start full stack
docker compose logs -f ishastra               # Tail API logs
docker compose down                           # Stop stack

# Production bootstrap (one command)
./bootstrap.sh                                # Full production stack
./bootstrap.sh --demo                         # Demo mode
./bootstrap.sh --status                       # Show status
./bootstrap.sh --logs                         # Tail logs
./bootstrap.sh --stop                         # Tear down
```

## Architecture

```
src/ishastra/
├── api/                    # FastAPI REST API
│   ├── routers/            # API endpoints (assess, auth, orgs, policies, etc.)
│   └── security.py         # API key auth, rate limiting
├── core/                   # Core business logic
│   ├── scope.py            # Scope Gate: default-deny authorization (3 layers)
│   ├── scope_breakglass.py # Emergency dual-approval authorization
│   ├── adapter_base.py     # Adapter interface
│   ├── adapters.py         # Built-in adapters (HTTP, Crawler, Nuclei, nmap, SQLMap, Nikto)
│   ├── jobs.py             # Job orchestration
│   ├── worker.py           # Assessment worker
│   ├── scheduler.py        # Scheduled assessments
│   ├── findings.py         # Normalized finding model
│   ├── store.py            # Persistence (SQLite/PostgreSQL)
│   ├── policies.py         # Engagement policies
│   ├── queue.py            # Queue abstractions (in-process, SQLite, PostgreSQL, Redis, k8s)
│   ├── pg_rls.py           # PostgreSQL row-level security
│   ├── evidence.py         # Evidence collection & signing
│   ├── bundle.py           # Signed evidence bundles
│   ├── proof.py            # IshAstra Proof: cryptographic audit chain
│   ├── redaction.py        # Credential redaction
│   └── compliance_report.py # Compliance mapping reports
├── cli.py                  # CLI entry point (ishastra command)
├── config.py               # Configuration (Pydantic Settings)
├── crypto.py               # Ed25519, HMAC, encryption utilities
├── metrics.py              # Prometheus metrics
├── otel.py                 # OpenTelemetry instrumentation
└── report_html.py / report_pdf.py  # Report generation
```

**Data Flow:** API receives assessment request → validates scope → enqueues job → worker picks up job → re-validates scope → runs adapters (each re-checks Scope Gate) → normalizes findings → persists → emits evidence → optionally creates signed bundle.

## Key Files

```
src/ishastra/cli.py                    # Main CLI entry (all commands)
src/ishastra/core/scope.py             # Scope Gate: 3-layer default-deny authorization
src/ishastra/core/scope_breakglass.py  # Dual-approval emergency authorization
src/ishastra/core/adapter_base.py      # Adapter interface contract
src/ishastra/core/adapters.py          # Built-in adapters (Nuclei, nmap, SQLMap, Nikto, HTTP, Crawler)
src/ishastra/core/jobs.py              # Job orchestration & state machine
src/ishastra/core/worker.py            # Assessment worker execution
src/ishastra/core/store.py             # Persistence layer (SQLite/PostgreSQL)
src/ishastra/core/proof.py             # IshAstra Proof: tamper-evident audit chain
src/ishastra/core/bundle.py            # Signed evidence bundles (Ed25519 + SHA-256)
src/ishastra/api/routers/assess.py     # Assessment API endpoints
src/ishastra/config.py                 # Configuration (Pydantic Settings from env)
pyproject.toml                         # Project metadata, dependencies, tool config
docker-compose.yml                     # Full production stack
.env.example                           # Environment variable template
bootstrap.sh                           # One-command production bootstrap
Makefile                               # Common dev/CI tasks
```

## Configuration

All configuration is via environment variables. See `.env.example`:

| Variable | Required | Description |
|----------|----------|-------------|
| `ISHASTRA_API_KEY` | Yes | API key for authentication (generate with `openssl rand -base64 32`) |
| `ISHASTRA_AUDIT_HMAC_KEY` | Yes | HMAC key for audit chain (generate with `openssl rand -base64 32`) |
| `ISHASTRA_ENCRYPTION_KEY` | Yes | Encryption key for secrets (generate with `openssl rand -base64 32`) |
| `ISHASTRA_DATABASE_URL` | Yes* | Database URL (SQLite for dev, PostgreSQL for prod) |
| `POSTGRES_PASSWORD` | Prod | PostgreSQL password |
| `ISHASTRA_APP_PASSWORD` | Prod | PostgreSQL app user password |
| `ISHASTRA_REDIS_URL` | Prod | Redis URL for queue mode |
| `REDIS_PASSWORD` | Prod | Redis password |
| `ISHASTRA_QUEUE_MODE` | No | Queue mode: `in-process`, `sqlite`, `postgres`, `redis-streams`, `k8s-jobs` |
| `ISHASTRA_SCOPE_DIR` | Yes | Directory containing signed scope documents |
| `ISHASTRA_SCOPE_JWKS` | Yes | Path to JWKS for scope verification |
| `ISHASTRA_GATEWAY_URL` | Prod | Egress gateway URL (required for external tools) |
| `ISHASTRA_WORKERS` | No | API worker count (default: 4) |
| `ISHASTRA_LOG_LEVEL` | No | Log level (default: INFO) |
| `ISHASTRA_METRICS_ENABLED` | No | Enable Prometheus metrics (default: true) |
| `GRAFANA_PASSWORD` | Prod | Grafana admin password |
| `KEYCLOAK_ADMIN_PASSWORD` | SSO | Keycloak admin password (if using SSO profile) |
| `ISHASTRA_OIDC_ISSUER` | SSO | OIDC issuer URL |
| `ISHASTRA_OIDC_CLIENT_ID` | SSO | OIDC client ID |
| `ISHASTRA_OIDC_CLIENT_SECRET` | SSO | OIDC client secret |
| `ISHASTRA_NOTIFY_WEBHOOK_URL` | No | Webhook for job completion notifications |
| `ISHASTRA_WEBHOOK_SECRET` | No | HMAC secret for webhook verification |

*SQLite default: `sqlite+aiosqlite:///ishastra.db` — no external DB needed for development.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

### Key Principles
- **Default-deny authorization**: Never make outbound connection without `scope.check()` or `scope.destination()`
- **Adapters re-check scope**: Every adapter calls `checked_destination(target)` before connecting
- **Multi-tenant isolation**: Per-task scope binding via `ContextVar`
- **Redaction at boundaries**: Use `ishastra.core.redaction.redact()` everywhere
- **Coverage honesty**: Job is "clean" only when all adapters complete (`RunState.OK`)

### Code Quality Gates (run before commit)
```bash
ruff check src tests scripts
ruff format --check src tests scripts
mypy src
python scripts/check_secrets.py .
pytest
```

All commits must be signed off (`git commit -s` — see DCO).