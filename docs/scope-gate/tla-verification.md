# TLA+ model checking

The address authorization decision is modeled in `docs/tla/JudgeAddresses.tla`
and checked with TLC. The model covers the policy core only. It does not prove
the Python code or the whole platform.

## What the model covers

The scope record in `JudgeAddresses.tla` contains the same decisions the Python
policy makes for address checks:

- `inc` and `exc` host patterns
- `nets` authorized CIDRs
- `ports` allowed ports
- `asns` and `countries` allowlists
- `broad` broad-network override
- `revoked` and `expires`

It models IPv4, IPv6, IPv4-mapped IPv6, NAT64, 6to4, and Teredo addresses.

## Invariants

| Invariant | Meaning | Python evidence |
| --- | --- | --- |
| `NarrowingInvariant` | An inherited scope never allows more than its parent. | `tests/unit/test_scope.py`, `tests/unit/test_scope_intel.py` |
| `ExpiryInvariant` | Expired or revoked scopes deny. | `tests/unit/test_scope.py`, `tests/security/test_scope_gate_adversarial.py` |
| `PinInvariant` | A pinned destination comes from the validated resolution set. | `tests/security/test_scope_gate_adversarial.py` |
| `DefaultDenyInvariant` | An empty include cannot allow traffic. | `tests/unit/test_scope_gate.py` |
| `SpecialUseInvariant` | Special-use addresses are denied unless explicitly authorized. | `tests/unit/test_scope_gate.py`, `tests/security/test_scope_gate_adversarial.py` |
| `AuthorizedNetworkInvariant` | An authorized network address is allowed when no other check denies it. | `tests/unit/test_scope_gate.py`, `tests/security/test_scope_gate_adversarial.py` |

The full mapping is in `docs/tla/invariant-test-map.md`.

## Run the model check

Download `tla2tools.jar` and run:

```bash
cd docs/tla
java -jar tla2tools.jar -config JudgeAddresses.cfg -workers auto JudgeAddresses.tla
```

The checked-in output is `docs/tla/model-check-results.txt`: 21,458,641 states
generated, 116,550 distinct states, no errors. That result is from 2026-11-18.
Re-run TLC if you change the spec.

## What is outside the model

- HTTP redirect handling
- Egress gateway checks and capability tokens
- Adapter behavior and scanner processes
- Multi-tenant API access control
- Break-glass CLI signing and key management

Those areas rely on unit, adversarial, and integration tests. No automated
proof covers the whole system.
