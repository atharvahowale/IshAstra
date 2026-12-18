# Startup readiness checklist

**Version:** 4.0.1 · **Updated:** 2026-12-18

This page separates what the code can prove from what a person must do. A
"Done" item has a command or a file behind it. "Owner" means the work needs a
person, an account, or a contract; no code change can finish it.

## Engineering

| Item | Status | Evidence or next step |
|------|--------|-----------------------|
| Test suite | Done | CI runs the SQLite and PostgreSQL suites; local focused suites and the 14-test kind integration subset passed on 2026-12-16 (E2E needs a running API) |
| PostgreSQL suites | Done | CI runs RLS, queue, job-transition, verifier-read-only, and failover tests against PostgreSQL; local kind PostgreSQL 18 verified app-role and migration hooks |
| Lint, format, types | Done | `ruff check`, `ruff format --check`, `mypy src/` passed on 2026-12-17 |
| Wheel builds and installs | Done | `python -m build --wheel`; install in a clean environment; `ishastra --version` |
| Static assets ship in the wheel | Done | `design-tokens.css`, `app.js`, and scope schema are inside the wheel |
| Container image and SBOM | Done | CI `docker`, `cosign-sign`, and `sbom` jobs |
| App-tier high availability | Done | `deploy/helm/ishastra/values-ha.yaml`; 3 API, 2 scheduler, 3 worker replicas |
| Data-tier high availability | Partial | Supabase overlay ready (`values-supabase.yaml`): external PostgreSQL Secret, `queue.mode: postgres`, and the bundled Redis chart enabled by default. Set `externalRedis.secretName` to use managed Redis instead. Create the Supabase database Secret and run `ishastra migrate` on your cluster. PostgreSQL and Redis failover remain the provider's responsibility |
| PyPI publication | Owner | Create the PyPI project, enable trusted publishing for workflow `release.yml` and environment `pypi`, set repository variable `PYPI_PUBLISH=true`, then re-run the tag workflow |
| Published container image/tag | Owner | `.github/workflows/publish.yml` publishes `ghcr.io/hacker-194/ishastra-platform:4.0.1` on the `v4.0.1` tag. Confirm the multi-arch image pull after the tag workflow passes |
| Public CI green | Partial | Workflows parse as YAML and all shell `run` blocks pass `bash -n` on 2026-12-17. The `compose-e2e-scan` job was repaired after an indentation error broke `ci.yml`. Push to `main` to confirm a green run; the kind job builds the current image, installs the chart with hooks, waits for app and PostgreSQL readiness, and runs the 14 kind tests. Push without force |
| Source security alerts | Partial | 0 open high/medium CodeQL alerts; 126 note-level CodeQL alerts, 114 low/medium Trivy manifest findings, 45 Scorecard signals, 0 Dependabot and 0 secret-scanning alerts. Dispositions and accepted risks are in `docs/security/alert-triage.md` |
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
