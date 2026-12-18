# Threat model

What IshAstra protects, from whom, and where the trust boundaries sit. This
describes the shipped code, not an aspiration.

## Assets

| Asset | Why it matters |
|---|---|
| The scope document | It is the authority to touch a target. Forging it authorizes an attack. |
| Capability tokens | A token is permission for one worker to reach one host for one job. |
| Engagement data (findings, evidence) | Contains client-confidential vulnerability detail. |
| The audit chain | The record that proves what was authorized and what ran. |
| Credentials for authenticated scanning | Often the most sensitive secret in the system. |

## Trust boundaries

1. **Operator → control plane.** The API and CLI are the only way to create a
   job. They require an API key and, for high-risk techniques, an explicit
   opt-in in the rules of engagement.
2. **Control plane → scope gate.** Every outbound request is checked against
   the signed scope. A denied request is a recorded outcome, not an error to
   retry.
3. **Worker → target.** External adapters require a configured gateway URL.
   PostgreSQL queue consumers issue short-lived, job-bound capability tokens;
   valid job state and pinned destinations are rechecked by the gateway.

## Threats and mitigations

| Threat | Mitigation in the code |
|---|---|
| Testing a host outside the engagement | Signed scope documents (`core/scope_signing.py`), DNS-rebinding-aware destination checks, and a gateway that refuses anything not in scope. |
| Replaying a token against another target | The gateway validates Ed25519 tokens bound to job, audience, version, host and pinned IPs; short TTL; revocation by job, engagement or tenant. |
| Exfiltrating data over the scan channel | Scope checks and firewall rules are available; the Compose deployment routes production scans through the capability-enforced gateway. |
| Attacker-controlled content in reports (XSS) | All finding text is HTML-escaped in reports; evidence is redacted of secrets at storage time. |
| Tampering with the run record | Hash-chained audit log with an HMAC key; evidence bundles are signed and verifiable offline with `ishastra evidence-verify`. |
| Forged release artifacts | Pinned actions, checksums, keyless cosign signatures, SLSA provenance, signed container images, SPDX SBOM. |
| Credential leakage into logs | `core/redaction.py` scrubs URLs, headers and cookie values before persistence. |

## What a signed scope does and does not prove

A signed scope proves three things: the named authorizer signed the document,
the gate will refuse hosts and addresses outside the document, and every gate
decision is recorded in the audit chain. It does **not** prove:

- **Target ownership.** The signature proves what the operator declared, not
  whether the operator owns or is authorized to test the target. A self-signed
  scope for `example.com` is not permission from `example.com`.
- **Stable DNS after resolution.** The gate pins one destination per request.
  A record that changes later affects only new requests, which are checked
  again; it does not make an old connection safe.
- **Code correctness.** The TLA+ model checks the address-policy design, not
  every line of production code, the gateway, or the adapters.
- **Legal or contractual authorization.** It is technical evidence. It is not
  a contract, a scope-of-work approval, or a compliance certificate.

For a hosted service, non-local targets require ownership verification before
`POST /api/assess` or `POST /api/probe` accepts them. A tenant creates a
challenge with `POST /api/ownership/challenges`, publishes it as a DNS TXT
record at `_ishastra-challenge.<host>` or an HTTPS file at
`/.well-known/ishastra-verification.txt`, then confirms it with
`POST /api/ownership/verify`. The verification helper is implemented in
`src/ishastra/core/ownership.py` and is also exposed as
`ishastra verify-ownership`.

The default `ISHASTRA_REQUIRE_TARGET_OWNERSHIP=managed` enforces this check in
managed/tenant authorization mode. Set it to `all` to enforce in global mode
too, or `off` to disable it for a single-organization deployment that relies
only on the signed scope. Local hosts bypass the check. Plain IP address
targets cannot be verified and are refused while enforcement is active.
Verified hosts stay stored per tenant until a new challenge replaces them;
there is no automatic re-check or expiry.

## Residual risks

- Authorized-but-malicious operators can still act within their scope; the
  audit chain makes that attributable, not impossible.
- Scanner false negatives/positives are inherited from the underlying tools.
- A compromised host running a worker can read that worker's token for the
  token's lifetime (bounded by TTL and revocation).
