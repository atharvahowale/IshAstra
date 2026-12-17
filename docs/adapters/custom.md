# Custom Adapters

IshAstra supports two ways to add an adapter:

1. **Entry-point package:** an in-process `Adapter` subclass published under the
   `ishastra.adapters` entry-point group. Enable it with `ISHASTRA_ALLOW_PLUGINS=1`.
2. **Out-of-process plugin:** an executable Python script loaded from the plugin
   directories and using the stdin/stdout JSON protocol.

A plugin cannot replace a built-in adapter ID. If a plugin reuses a built-in ID,
IshAstra logs a warning and keeps the built-in adapter.

## Adapter contract

Inherit from `Adapter` in `ishastra.core.adapter_base`:

```python
from __future__ import annotations

import threading
from typing import Any

from ishastra.core.adapter_base import Adapter, AdapterResult, checked_destination
from ishastra.core.findings import Finding


class HelloAdapter(Adapter):
    id = "example-hello"
    version = "0.1.0"
    asset_types = ("web",)
    protocols = ("http", "https")
    scan_modes = ("connect",)
    enforcement = "none"
    timeout = 30.0

    def assess(
        self,
        target: str,
        *,
        timeout: float,
        cancel: threading.Event,
        context: dict[str, Any] | None = None,
    ) -> AdapterResult:
        dest = checked_destination(target)
        finding = Finding(
            asset=target,
            category="network",
            title="Target reachable via Scope Gate",
            severity="info",
            confidence="high",
            detector=self.id,
            detector_version=self.version,
            evidence=f"{dest.host}:{dest.port} resolved to {dest.ip}",
            location=target,
            verification="observed",
        )
        return AdapterResult(findings=[finding])
```

Rules for every adapter:

- Call `checked_destination(target)` before each outbound connection.
- Set a positive `timeout`.
- Use only supported values: `enforcement` in `proxy`, `firewall`, `none`;
  `protocols` in `tcp`, `http`, `https`; `scan_modes` in `connect`, `http`.
- Return `AdapterResult(findings=[...], notes=[...], partial=False)`.
- Set `partial=True` when the adapter checked less than its full capability.

## Entry-point registration

```toml
[project.entry-points."ishastra.adapters"]
example-hello = "my_package.adapter:HelloAdapter"
```

Then enable plugins when starting IshAstra:

```bash
export ISHASTRA_ALLOW_PLUGINS=1
```

Verify that the adapter loaded:

```bash
python -c "from ishastra.core.adapters import ADAPTERS; print(sorted(ADAPTERS))"
```

Loaded entry-point adapters appear in `ADAPTERS` and in the `plugins` profile.
The minimal working example is in `examples/adapter-hello`.

## Out-of-process plugins

IshAstra loads executable `.py` files from:

- `src/ishastra/plugins/`
- the directory in `ISHASTRA_PLUGIN_DIR`, when set

The runner is `ishastra.core.plugin_runner.AdapterPlugin`. The protocol template
is `src/ishastra/plugins/template.py`. The file must be executable and must not
reuse a built-in adapter ID. `template.py` and `__init__.py` are skipped.

## Security notes

- In-process plugins run with the same privileges as the application. Install only trusted packages.
- Out-of-process plugins must still use the scope gate and gateway contract for outbound network access.
- Review plugin code before enabling it in production.

## Testing

- Validate the contract with `validate_contract(adapter)`.
- Configure a test scope and call `assess()` with a timeout and cancel event.
- Test denied destinations to confirm the scope gate fails closed.

See the [Adapter SDK Reference](sdk.md) for the full class and method reference.
