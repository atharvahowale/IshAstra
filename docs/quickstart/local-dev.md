# Local development with Docker Compose

This page shows how to run the root development stack. For the supported
single-host PostgreSQL deployment baseline, use the
[single-host runbook](https://github.com/hacker-194/IshAstra/blob/main/deploy/single-host/README.md) instead.

## Start the development stack

The root `docker-compose.yml` starts PostgreSQL, Redis, migrations, the API,
the egress gateway, Prometheus, Grafana, Jaeger, Alertmanager, nginx, and
optional Keycloak and firewall profiles. It bind-mounts source and example
scopes/JWKS keys. Do not expose it to the internet.

Create `.env` in the repository root with the values Compose requires:

```bash
cat > .env <<'EOF'
POSTGRES_PASSWORD=replace-with-a-long-random-value
ISHASTRA_APP_PASSWORD=replace-with-another-long-random-value
ISHASTRA_API_KEY=replace-with-an-api-key
ISHASTRA_AUDIT_HMAC_KEY=replace-with-an-hmac-key
ISHASTRA_ENCRYPTION_KEY=replace-with-an-encryption-key
GRAFANA_PASSWORD=replace-with-a-grafana-password
KEYCLOAK_ADMIN_PASSWORD=replace-with-a-keycloak-password
EOF
chmod 600 .env
```

Generate each value with `openssl rand -hex 32` or `openssl rand -base64 32`.
Do not reuse the database owner password as the application password.

The stack mounts `examples/scopes` and `examples/jwks`. `examples/scopes/default.json`
is a permissive example for local development only. Replace it with a narrow,
signed scope before scanning real systems.

Start the stack:

```bash
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:8000/api/health
curl -fsS http://127.0.0.1:8000/api/ready
```

## Services

| Service | Address | Notes |
| --- | --- | --- |
| IshAstra API | http://127.0.0.1:8000 | Use `ISHASTRA_API_KEY` |
| Prometheus | http://127.0.0.1:9090 | Scrapes `/api/metrics` with a token |
| Grafana | http://127.0.0.1:3000 | User `admin`, password `GRAFANA_PASSWORD` |
| Jaeger | http://127.0.0.1:16686 | Trace UI |
| Alertmanager | http://127.0.0.1:9093 | Local notifications |
| PostgreSQL | 127.0.0.1:5432 | User `ishastra`, database `ishastra` |
| Redis | 127.0.0.1:6379 | Shared rate-limit store |
| nginx | ports 80 and 443 | Reverse proxy |

## Run from source without Compose

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -c constraints.txt -e ".[test]"
ishastra demo
```

`ishastra demo` creates a signed localhost-only scope, a fresh API key, and a
SQLite database under `.ishastra-demo/`. It does not reach outside that scope.

## Tests and checks

```bash
pytest -q --no-cov tests/
ruff check src scripts tests
ruff format --check src scripts tests
mypy src/ishastra
```

PostgreSQL tests are skipped unless `ISHASTRA_TEST_PG_DSN` is set. End-to-end
tests are skipped unless `ISHASTRA_E2E_BASE_URL` is set. CI runs both.

## Database migrations

Schema changes live in `src/ishastra/core/store.py` migrations. Run:

```bash
ishastra migrate
```

The migration command creates or upgrades the schema. For the Compose stack,
the one-shot `migrate` service runs before the API starts.

## Related

- [Docker Compose deployments](../deployment/docker-compose.md)
- [Quick Start](overview.md)
- [Production deployment](production.md)
