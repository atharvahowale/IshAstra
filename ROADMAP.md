# Roadmap

IshAstra is an authorization-first security assessment platform. Every outbound
connection is checked against a signed scope, and every gate decision is
recorded in a tamper-evident audit chain.

**Current status:** beta `4.0.2` for a supervised pilot. Not certified or
independently audited. See [CLAIMS.md](CLAIMS.md) for verified and unverified
claims.

## Current focus (December 2026)

1. **Credibility.** Keep the README short, keep claims tied to evidence, and
   keep the security alert snapshot at zero open alerts.
2. **Gate proof.** Publish the threat model, keep bypass tests passing, and
   keep target ownership verification enforced in the hosted API.
3. **Wedge decision.** Talk to pentest consultancies, MSSPs, and internal red
   teams. Choose either the standalone gate library/proxy or the full platform
   before building new paid features.

## Open work

### P0 - blocks a stranger from adopting it

| Item | Status | Exit criterion |
| --- | --- | --- |
| Publish to PyPI | Owner | Create the PyPI project, enable trusted publishing, set `PYPI_PUBLISH=true`; a clean machine runs `pip install ishastra && ishastra demo` |
| Ownership verification in the hosted API | Done | `/api/ownership` challenges plus enforcement on `/api/assess` and `/api/probe`; DNS TXT or HTTP file proof required for non-local targets in managed mode by default |
| OpenSSF Best Practices badge | Owner | Register at bestpractices.dev and link the badge from the README |

### P1 - trust and reliability

| Item | Status | Exit criterion |
| --- | --- | --- |
| Branch protection and required review | Owner | Protect `main`, require one review and required status checks |
| 24-hour soak with restart | Open | Mid-flight kill leaves no lost queued job; publish the result |
| Cover untested combinations | Open | CI coverage for `redis-streams`, SAML login, and PDF export |
| Parser fuzzing | Partial | Property and fuzz tests exist; add Hypothesis targets for scope parsing and URL handling in CI |

### P2 - community

| Item | Status | Exit criterion |
| --- | --- | --- |
| Ten good-first issues | Done | Issues #7-#16 are open with the `good first issue` label |
| `SECURITY-INSIGHTS.yml` | Open | File validates against the OpenSSF schema |
| Independent security review | Owner | Third-party audit or penetration test of the scope gate |

## Completed in 4.0.x

- Release `v4.0.2` published with wheel, sdist, SBOM, checksums, Sigstore
  bundle, and build provenance.
- Multi-arch container image `ghcr.io/hacker-194/ishastra-platform:4.0.2`
  published for `amd64` and `arm64`.
- GitHub Pages documentation deploy from `main`.
- Compose stack E2E scan and Kubernetes `kind` integration jobs in CI.
- Security alert backlog closed with documented dispositions in
  [docs/security/alert-triage.md](docs/security/alert-triage.md).
- Threat model published with explicit scope-signing limits in
  [docs/security/threat-model.md](docs/security/threat-model.md).
- Hosted target ownership challenges and API enforcement added for
  non-local assessment and probe targets.

## Not planned

New scanner engines, additional language adapters, a policy DSL, a marketplace,
mobile clients, a billing system, or a hosted multi-tenant service. Import
results from existing tools instead; see [docs/ecosystem.md](docs/ecosystem.md).

## How to help

Pick an open item with a clear exit criterion and bring evidence, not opinions.
Issues with a reproducible run against an authorized target are the most useful.
