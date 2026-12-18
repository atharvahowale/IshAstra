# Startup readiness checklist

**Version:** 4.0.2 · **Updated:** 2026-12-18

This page separates what the code can prove from what a person must do. A
"Done" item has a command or a file behind it. "Owner" means the work needs a
person, an account, or a contract; no code change can finish it.

## Engineering

| Item | Status | Evidence or next step |
|------|--------|-----------------------|
| Test suite | Done | Local full suite on 2026-12-18: 1,955 passed, 26 skipped (PostgreSQL and live E2E need services). CI runs the PostgreSQL, multi-tenant, and E2E suites. Live demo smoke on 2026-12-18: `/api/health` and `/api/ready` returned ready, signed-scope assessment wrote SARIF, and out-of-scope port was denied |
| Target ownership enforcement | Done | `/api/ownership` challenge and verify routes plus enforcement on `/api/assess` and `/api/probe`; DNS TXT or HTTP proof required for non-local targets in managed mode by default. Tests in `tests/unit/test_ownership.py` |
| PostgreSQL suites | Done | CI runs RLS, queue, job-transition, verifier-read-only, and failover tests against PostgreSQL; local kind PostgreSQL 18 verified app-role and migration hooks |
| Lint, format, types | Done | `ruff check`, `ruff format --check`, `mypy src/` passed on 2026-12-18 |
| Wheel builds and installs | Done | `python -m build --wheel`; install in a clean environment; `ishastra --version` |
| Static assets ship in the wheel | Done | `design-tokens.css`, `app.js`, and scope schema are inside the wheel |
| Container image and SBOM | Done | CI `docker`, `cosign-sign`, and `sbom` jobs |
| App-tier high availability | Done | `deploy/helm/ishastra/values-ha.yaml`; 3 API, 2 scheduler, 3 worker replicas |
| Data-tier high availability | Partial | Supabase overlay ready (`values-supabase.yaml`): external PostgreSQL Secret, `queue.mode: postgres`, and the bundled Redis chart enabled by default. Set `externalRedis.secretName` to use managed Redis instead. Create the Supabase database Secret and run `ishastra migrate` on your cluster. PostgreSQL and Redis failover remain the provider's responsibility |
| PyPI publication | Owner | Create the PyPI project, enable trusted publishing for workflow `release.yml` and environment `pypi`, set repository variable `PYPI_PUBLISH=true`, then re-run the tag workflow |
| Published container image/tag | Done | Publish Image workflow succeeded for `v4.0.2`; `ghcr.io/hacker-194/ishastra-platform:4.0.2` and `:latest` return HTTP 200 with a multi-arch manifest (`amd64`, `arm64`) on 2026-12-18 |
| Public CI green | Partial | The `v4.0.2` Release workflow passed the full test suite and published signed artifacts on 2026-12-18. The soak harness now calls `/api/metrics` with an admin key, and the CI soak server sets `ISHASTRA_RATE_LIMIT_DISABLED=1`; a 15-second 20-user local soak reports 0 failures. The `v4.0.2` CI run is still completing its 1-hour soak |
| Source security alerts | Done | 0 open code-scanning alerts, 0 Dependabot alerts, and 0 secret-scanning alerts on 2026-12-18. Dispositions and accepted risks are in `docs/security/alert-triage.md` |
| Independent security review | Owner | Commission a third-party audit. No certificate exists today |
| App-tier failover test | Done | `tests/integration/test_failover.py` runs against PostgreSQL in CI: scheduler standby takeover and killed-worker job reclaim. Data-tier failover and a live Kubernetes pod test remain operator-owned |

## Product and legal

| Item | Status | Next step |
|------|--------|-----------|
| License | Done | Apache-2.0 in `LICENSE` |
| Acceptable use | Done | `ACCEPTABLE_USE.md` limits use to authorized targets |
| Security policy | Done | `SECURITY.md` with private reporting |
| Terms of service | Partial | Plain-language draft in `docs/legal/terms.md`; owner must review with counsel and publish |
| Privacy policy and data processing agreement | Partial | Plain-language draft in `docs/legal/privacy.md`; owner must review with counsel and publish. No hosted service, so no customer DPA is offered |
| Support commitment | Owner | `SUPPORT.md` says best-effort. Decide if you sell an SLA |
| Pricing and billing | Owner | Code has one free tier and no billing |
| Company and tax setup | Owner | Outside the repository |

## Release checklist

Do these in order:

1. Push `main`. Do not force-push. (`master` and `gh-pages` no longer exist.)
2. Run `make readiness`. It runs lint, types, tests, and the security gate.
3. Bump the version in `pyproject.toml` and `deploy/helm/ishastra/Chart.yaml`,
   and add a `CHANGELOG.md` entry.
4. Create `vX.Y.Z` and push it. This starts the release and publish-image workflows.
5. Create the PyPI project and enable trusted publishing once. Then set the repository variable `PYPI_PUBLISH=true` and re-run the tag workflow's PyPI job.
6. Confirm `pip install ishastra` on a clean machine and `ishastra --version`.
7. Announce only after steps 1-6 pass.

## Honest limit

The code is ready for a supervised pilot on one host, and for an app-tier HA
deployment on Kubernetes with an HA data tier. It is not ready for enterprise
sales that require a security certification, an uptime SLA, or a support
contract. Those need the Owner items above.
