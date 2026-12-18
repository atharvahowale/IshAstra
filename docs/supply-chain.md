# Supply chain and release

This page records what is verified about how IshAstra is built, signed, and
published, and what remains unverified.

## Versions

| Source | Value |
| --- | --- |
| `pyproject.toml` | `4.0.2` |
| Built wheel/sdist | `ishastra-4.0.2-py3-none-any.whl`, `ishastra-4.0.2.tar.gz` |
| Installed clean venv | `ishastra.__version__ == "4.0.2"` |

`ishastra.__version__` reads installed distribution metadata rather than a
hard-coded string, so it cannot drift from the built artifact.

## Release pipeline

`.github/workflows/release.yml` runs on a `v*` tag:

1. Check the tag matches the package version.
2. Run the full test suite on the tagged commit.
3. Build sdist and wheel.
4. Install the wheel in a clean venv and run `ishastra --version`.
5. Generate the SPDX SBOM and `SHA256SUMS`.
6. Sign `SHA256SUMS` with `cosign sign-blob` (keyless, OIDC).
7. Emit a build-provenance attestation with `actions/attest-build-provenance`.
8. Upload `dist` and publish the GitHub release.

Release workflow run [50207032159](https://github.com/hacker-194/IshAstra/actions/runs/50207032159)
passed for `v4.0.2` on 2026-12-18. The release page contains the wheel, sdist,
SBOM, `SHA256SUMS`, and `SHA256SUMS.sigstore.json`.

The separate `publish-pypi` job uses trusted publishing (no stored API token):
`id-token: write`, environment `pypi`, and `skip-existing: true`. It is gated by
the repository variable `PYPI_PUBLISH == 'true'` because the PyPI project and
trusted publisher are not configured yet. `ishastra` has not been published to
PyPI.

## Reproducible build note

A local check on the 4.0.0 tree with Python 3.14 found the wheel was
byte-identical across two `SOURCE_DATE_EPOCH` builds, while the sdist was
content-identical but not byte-identical because gzip stores a timestamp. This
check was not repeated for 4.0.2 and does not prove cross-interpreter identity.
The release publishes `SHA256SUMS` over the exact artifacts it signed; that file
is the verification anchor.

## SBOM

```bash
python scripts/generate_sbom.py --output dist/ishastra.spdx.json
```

Produces SPDX-2.3 JSON from the installed environment. It describes what was
installed, not a hermetic rebuild recipe.

## Workflow permissions and pinning

- Every `uses:` action is pinned to a commit SHA with a version comment.
- Both Docker stages are pinned to a `python:3.12-slim` manifest digest.
- `constraints.txt` pins direct dependencies to exact versions.
- Scorecard `PinnedDependenciesID` flags unpinned `pip install` commands and
  image pulls in workflows. These 40 findings were reviewed and dismissed as
  accepted CI-tooling risk on 2026-12-18.
- Repository alerts snapshot: 0 open code-scanning alerts, 0 Dependabot alerts,
  0 secret-scanning alerts. See [alert triage](security/alert-triage.md).

## Container CVE

The runtime image bundles pinned scanner versions, including `nuclei` v3.11.1,
which is the latest upstream release at this time. Go dependency CVEs compiled
into the `nuclei` binary are accepted in `.trivyignore.yaml` until 2027-05-01.
They are listed in [alert triage](security/alert-triage.md).

## Limits

- No third-party security audit has reviewed the build or runtime images.
- PyPI publication is configured but not enabled.
- No multi-architecture image build is tested on a non-Linux host.
