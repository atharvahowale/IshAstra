# Fork Report: ishastra

**Source:** /home/anjal/Downloads/Strix_Hardened_Project_RELEASE_v3.5.0 (2)/strix-v3.5.0-hardened
**Target:** /home/anjal/opensource-staging/ishastra
**Date:** 2026-12-17

## Files Removed

| File | Reason |
|------|--------|
| `.env` | Contained 15 production secrets (API keys, database URLs, passwords, HMAC keys) |
| `config/` (entire directory) | Contained private Ed25519 signing key (`scope-signing-key.pem`) and JWKS |
| `examples/keys/` | Directory with capability keys (referenced but not present in source) |

## Secrets Extracted → `.env.example`

The following 28 environment variables were extracted from `.env` and docker-compose.yml, with placeholder values in `.env.example`:

### Required (must generate before production)
1. `ISHASTRA_API_KEY` — was `sk_live_T2wwEL7V9drM_qYFhtA4XGZWU8iO3tegWuKU2Timdzs`
2. `ISHASTRA_AUDIT_HMAC_KEY` — was base64-encoded 32-byte key
3. `ISHASTRA_ENCRYPTION_KEY` — was base64-encoded 32-byte key

### Database
4. `ISHASTRA_DATABASE_URL` — was Supabase PostgreSQL URL with credentials
5. `POSTGRES_PASSWORD` — was `raxNH3QIPATzwpjyY21GloWHNg1-D04e`
6. `ISHASTRA_APP_PASSWORD` — same as POSTGRES_PASSWORD

### Redis
7. `ISHASTRA_REDIS_URL` — was `redis://127.0.0.1:6379/0`
8. `REDIS_PASSWORD` — was `DiPoMGnp9qJ6h3A_TC3B5yF0tQ1sZBbk`
9. `ISHASTRA_REDIS_REQUIRED` — was `1`

### Monitoring
10. `GRAFANA_PASSWORD` — was `Eejpu6W_Yc4fO3pZBU7CJ_BF`

### SSO (optional)
11. `KEYCLOAK_ADMIN` — was `admin`
12. `KEYCLOAK_ADMIN_PASSWORD` — was `N7Y7eh2BeHNvG0iq5X0eNnDOPsaY2TJq`
13. `ISHASTRA_OIDC_ISSUER` — commented out
14. `ISHASTRA_OIDC_CLIENT_ID` — commented out
15. `ISHASTRA_OIDC_CLIENT_SECRET` — commented out

### Scope
16. `ISHASTRA_SCOPE_DIR` — was `/etc/ishastra/scopes`
17. `ISHASTRA_SCOPE_JWKS` — was `config/scope-jwks.json` (private key reference)
18. `ISHASTRA_SCOPE_MAX_AGE_SECONDS` — was `2592000` (30 days)

### Core Application
19. `ISHASTRA_ENV` — was `production`
20. `ISHASTRA_LOG_FORMAT` — was `json`
21. `ISHASTRA_LOG_LEVEL` — was `INFO`
22. `ISHASTRA_WORKERS` — was `4`
23. `ISHASTRA_QUEUE_MODE` — was `postgres`
24. `ISHASTRA_RETENTION_DAYS` — was `90`
25. `ISHASTRA_TRUSTED_PROXIES` — was `172.0.0.0/8,127.0.0.1`
26. `ISHASTRA_GATEWAY_URL` — was `http://egress-gateway:8080`
27. `ISHASTRA_BACKUP_DIR` — was `/var/lib/ishastra/backups`
28. `ISHASTRA_METRICS_ENABLED` — was `true`
29. `ISHASTRA_OTEL_ENABLED` — was `false`

### New (for Docker network configuration)
30. `ISHASTRA_NETWORK_SUBNET` — default `172.28.0.0/16`
31. `ISHASTRA_WORKER_NET_SUBNET` — default `172.29.0.0/16`

## Internal References Replaced

| Original | Replacement | Files Modified |
|----------|-------------|----------------|
| `github.com/hacker-194/IshAstra` | `github.com/your-org/your-repo` | 38 files (README.md, ROADMAP.md, mkdocs.yml, pyproject.toml, SECURITY.md, SUPPORT.md, docs/*, .github/*, deploy/helm/*, deploy/kustomize/*, scripts/*, src/ishastra/*) |
| `ghcr.io/hacker-194` | `your-registry.io/your-org` | 18 files (docker-compose.yml, Makefile, .github/workflows/ci.yml, deploy/helm/*, deploy/kustomize/*, docs/*) |
| `hacker-194.github.io/IshAstra` | `your-org.github.io/your-repo` | mkdocs.yml |
| `@hacker-194` (CODEOWNERS) | `@your-github-handle` | CODEOWNERS |
| `Anjal` / `@hacker-194` (MAINTAINERS.md) | `Your Name` / `@your-github-handle` | MAINTAINERS.md |
| `172.28.0.0/16` (Docker subnet) | `${ISHASTRA_NETWORK_SUBNET:-172.28.0.0/16}` | docker-compose.yml |
| `172.29.0.0/16` (Docker subnet) | `${ISHASTRA_WORKER_NET_SUBNET:-172.29.0.0/16}` | docker-compose.yml |
| `REGISTRY ?= ghcr.io/hacker-194` | `REGISTRY ?= your-registry.io/your-org` | Makefile |
| Scope signing key (private) | Placeholder JWKS in `config/scope-jwks.json` | config/scope-jwks.json, examples/jwks/scope-jwks.json |
| Scope document (local-dev) | Production template in `config/scope.json` | config/scope.json |

## Scope Files Created

- `config/scope.json` — Production-ready scope template with placeholders
- `config/scope-jwks.json` — Placeholder JWKS with `your-key-id` and `your-base64url-encoded-public-key-here`
- `examples/jwks/scope-jwks.json` — Same placeholder for examples
- `examples/scopes/default.json` — Already a valid example (kept as-is)

## .gitignore Updates

- Removed `config/scope.json` and `scope.json` from ignore list (example scope files should be committed)
- Kept `.env`, `.env.*`, `secrets/`, `certs/`, `scope-signing-key.pem`, `scope-jwks.json`, `examples/keys/`, `deploy/monitoring/prometheus-secrets/`, `values-secrets.yaml` ignored

## Warnings

- [ ] **Manual review required:** The `examples/adapter-hello/` directory was kept as-is — verify no internal references remain
- [ ] **Manual review required:** The `deploy/keycloak/ishastra-realm.json` contains a development client secret (`ishastra-local-dev-secret`) — this is a dev-only placeholder, acceptable for examples
- [ ] **Manual review required:** The `bootstrap.sh` script generates secrets on first run — ensure users understand they must rotate keys before production use
- [ ] **Manual review required:** The `scripts/generate-secrets.py` is a secret generation utility — ensure it's documented as a helper, not a production secret source
- [ ] **Manual review required:** The `constraints.txt` file pins specific versions — verify these are appropriate for open-source distribution
- [ ] **Manual review required:** The `uv.lock` file is included — verify this is desired for reproducible builds

## Files Copied (Summary)

- Total files copied: 576
- Files removed: 3 (`.env`, `config/` directory with 3 files)
- Files modified: ~60 (internal references, placeholders, .gitignore)
- Files added: 4 (`.env.example`, `config/scope.json`, `config/scope-jwks.json`, `FORK_REPORT.md`)

## Next Step

Run `opensource-sanitizer` to verify sanitization is complete:

```bash
cd /home/anjal/opensource-staging/ishastra
# Run secret scanner
python3 scripts/check_secrets.py
# Run full test suite
make test
# Verify docker compose starts
docker compose config --quiet && echo "Compose config valid"
```