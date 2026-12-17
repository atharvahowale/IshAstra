# Security alert triage

**Snapshot:** 2026-12-16, commit `44f3b4c`, after CodeQL Analysis and Security
Scan completed on that commit and after 48 alerts were dismissed through the
GitHub API. Counts are what the API returned, not estimates.

| Source | Open at snapshot |
|---|---|
| CodeQL | 126 (all note-level) |
| Trivy (Kubernetes/Helm manifests and container) | 114 (41 medium, 66 low, 7 note; no high/critical) |
| OpenSSF Scorecard | 45 (40 `PinnedDependenciesID`; 5 governance) |
| **Code scanning total** | **285** |
| Dismissed code-scanning alerts | 48 |
| Secret scanning | 0 |
| Dependabot | 0 (tornado 6.6.1 / mitmproxy 12.3.2 in `uv.lock`) |

Dispositions are one of: **fixed** (code changed), **resolved** (alert closed),
**test-only**, **false positive**, **accepted** (risk accepted with an expiry),
or **backlog**.

---

## 1. Fixed on main

| Rule | Count | Why it was real | Change |
|---|---|---|---|
| `py/bad-tag-filter` | 1 | HTML comment close tag regex missed `--!>`. | `src/ishastra/core/signatures.py` accepts `--!?>`. |
| `py/polynomial-redos` | 2 | Credential separator and SCIM filter regexes could backtrack on crafted input. | Bounded patterns and filter length guard in `redaction.py` and `scim.py`. |
| `py/insecure-protocol` | 2 | TLS contexts did not require TLS 1.2. | `auth.py` and `probe.py` set `minimum_version = TLSv1_2`. |
| `py/overly-permissive-file` | 1 | JWKS temp file was chmodded `0644`. | `scope_signing.py` uses `0600`. |
| `py/clear-text-logging-sensitive-data` | 5 | Secrets generator printed generated credentials. | `scripts/generate-secrets.py` prints written file paths only. |
| `py/path-injection` | 1 real bug | `LocalObjectStore.list_objects()` accepted `../` prefixes and followed escaping symlinks. | Validate tenant id, resolve paths and skip entries outside the tenant directory; regression test in `tests/unit/test_object_storage.py`. |
| `py/stack-trace-exposure` | 1 | Proof response expanded a report dict that still carried the raw error list. | `api/routers/proof.py` returns explicit fields with bounded `redact_text()` errors. |
| Example path handling | 1 | FastAPI example built `scope_dir / f"{tenant_id}.json"` from request input. | Resolve and check `is_relative_to()` / parent before use. |

Also fixed: Helm kind startup blockers (PostgreSQL secret keys, least-privilege
role SQL, Redis URL/password wiring, stable generated secrets on upgrade), CI
now builds and loads the current image, and runtime packages are upgraded in the
Dockerfile. The rebuilt container has no high/critical Trivy findings; the
remaining nuclei Go CVE (`CVE-2026-116591`) is accepted in `.trivyignore.yaml`.

## 2. Dismissed as false positive (39)

| Rule | Count | Reason |
|---|---|---|
| `py/log-injection` | 18 | Every interpolated value passes through `log_safe()`, which replaces CR/LF and control characters. |
| `py/path-injection` | 12 | Local object store keys are resolved and checked with `Path.is_relative_to()`; the example validates tenant id containment. CodeQL does not model these checks. |
| `py/weak-sensitive-data-hashing` | 5 | SHA-256 hashes 256-bit random API tokens, not user-chosen passwords; comparison uses `secrets.compare_digest`. |
| `py/clear-text-logging-sensitive-data` (`cli.py` list/inject) | 2 | Prints Vault key names or the injected secret count, not values. |
| `py/partial-ssrf` (`probe.py`) | 1 | Host and port come from the gate's pinned `Destination`; only the path is attacker-influenced and it is sent to that pinned socket. |
| `py/stack-trace-exposure` (`proof.py`) | 1 | Public endpoint returns only bounded `redact_text()` strings; no traceback or exception object is returned. |

## 3. Dismissed as test-only (5)

| Rule | Count | Path |
|---|---|---|
| `py/incomplete-url-substring-sanitization` | 5 | `tests/unit/*` assertions about sanitised output. |

## 4. Accepted risk with an expiry (4 won't-fix dismissals)

| Rule | Count | Risk | Mitigation | Expires |
|---|---|---|---|---|
| `py/clear-text-logging-sensitive-data` (`cli.py` read) | 2 | `ishastra vault read` intentionally prints the requested secret to the operator's stdout. | Interactive CLI output, not server logs; no CI use. | 2027-02-28 |
| `py/clear-text-storage-sensitive-data` (`scripts/generate-secrets.py`) | 2 | Generator intentionally writes generated credentials so the operator can store them. | Files are created with mode `0600`; values are no longer printed to stdout; documented as a local operator script. | 2027-02-28 |

Additional scoped accepts live in `.trivyignore.yaml` and expire 2027-05-01:
nuclei Go dependency CVEs in `/usr/local/bin/nuclei` (latest upstream release is
pinned) and upstream Prometheus Operator/Loki/Tempo manifests.

An expired exception is treated as a new finding: the alert must be fixed or
explicitly re-approved with a new date.

## 5. Remaining open backlog

| Area | Rules (count) | Phase |
|---|---|---|
| Logging/error hygiene | `py/empty-except` (32) | 3 |
| Dead/duplicate code | `py/unused-global-variable` (20), `py/import-and-import-from` (19), `py/repeated-import` (15), `py/unused-import` (15), `py/cyclic-import` (12), `py/unused-local-variable` (8), `py/ineffectual-statement` (3), `py/polluting-import` (1), `py/unnecessary-lambda` (1) | 5 |
| Manifest hardening | Trivy `KSV-*` (107 low/medium) plus 7 note-level findings in bundled Kubernetes/monitoring manifests | 3–4 |
| CI supply chain and governance | Scorecard `PinnedDependenciesID` (40); governance signals (`BranchProtectionID`, `CodeReviewID`, `MaintainedID`, `CIIBestPracticesID`, `FuzzingID`) | 4–5 |

Dependabot and secret scanning have no open alerts at this snapshot.

## 6. Limitations

- The GitHub API does not expose a reliable "tool" field per alert; counts were
  grouped by `tool.name`, which is present on every returned alert.
- Alert totals change when CodeQL/Trivy re-analyse the branch. This document
  records the snapshot.
- Dismissals were made individually through the API with comments; no query
  filters or path excludes hide findings.
