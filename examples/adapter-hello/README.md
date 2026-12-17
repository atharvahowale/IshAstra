# ishastra-adapter-hello

Minimal IshAstra adapter example. It demonstrates the adapter contract.

## Install

Install the main project first, then install this example in editable mode:

```bash
pip install -e .
pip install -e examples/adapter-hello
```

## Verify installation

Enable plugin loading and check that the adapter loaded:

```bash
ISHASTRA_ALLOW_PLUGINS=1 python -c "
from ishastra.core.adapters import ADAPTERS
print('ishastra-hello' in ADAPTERS)
"
```

The adapter appears in `ADAPTERS` and in the `plugins` profile. It cannot replace
a built-in adapter ID.

## Run the scope check directly

```bash
python examples/adapter-hello/ishastra_adapter_hello.py
```

Expected output:

```text
Scope gate OK: 127.0.0.1:8080
```

## Adapter contract

1. Inherit from `Adapter` in `ishastra.core.adapter_base`.
2. Define class attributes: `id`, `version`, `asset_types`, `protocols`, `scan_modes`, `enforcement`, and `timeout`.
3. Implement `assess(target, *, timeout, cancel, context) -> AdapterResult`.
4. Call `checked_destination(target)` before any outbound connection.
5. Return `AdapterResult` with `Finding` objects. Findings require the normalized fields, including a string `evidence`.
6. Register the adapter under `[project.entry-points."ishastra.adapters"]` and set `ISHASTRA_ALLOW_PLUGINS=1` to enable entry-point plugins.

## Files

| File | Purpose |
| --- | --- |
| `pyproject.toml` | Package metadata and entry-point registration |
| `ishastra_adapter_hello.py` | Adapter implementation |
| `README.md` | This file |

## Next steps

- Read the [Adapter SDK Reference](../../docs/adapters/sdk.md).
- Read [Custom Adapters](../../docs/adapters/custom.md).
- Add tests that cover allowed and denied targets.
