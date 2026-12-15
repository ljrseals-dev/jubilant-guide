# Implementation status

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | Authoring | IMPLEMENTED | `unrealistic_addon/core/validator.py`; `tests/test_validator.py` | 2026-12-14 source review | Pure Python; test execution must be confirmed by CI |
| Manifest builder and SHA-256 | Authoring | IMPLEMENTED | `unrealistic_addon/core/manifest.py`; `tests/test_manifest.py` | 2026-12-14 source review | Deterministic timestamp supported by SOURCE_DATE_EPOCH |
| Safe external-tool runner | Authoring | IMPLEMENTED | `unrealistic_addon/core/processing.py`; `tests/test_processing.py` | 2026-12-14 source review | Absolute executable path, argv list, shell disabled |
| Blender scene extraction | Authoring | IMPLEMENTED | `unrealistic_addon/scene_extract.py` | NOT RUN | Requires Blender runtime |
| Blender validator/export operators | Authoring | IMPLEMENTED | `unrealistic_addon/operators.py` | NOT RUN | Added saved-file, path, name, exporter, result, and failure checks |
| Blender extension manifest | Packaging | DOCUMENTED | `blender_manifest.toml` | 2026-12-14 source review | Uses existing repository MIT license; Blender packaging command still NOT RUN |
| Headless Blender entry point | Validation | IMPLEMENTED | `tools/headless_export.py` | NOT RUN | Requires a saved fixture .blend and Blender executable |
| Python unit-test CI | Validation | IMPLEMENTED | `.github/workflows/python-tests.yml` | NOT RUN | CI result is authoritative |
| Blender headless fixture test | Validation | BLOCKED | `tests/fixtures/README.md` | NOT RUN | No redistributable fixture .blend supplied yet |
| Export/import round-trip | Interchange | PLANNED | — | — | Compare vertex count, bounds, materials after round-trip |
| glTF-Transform optimization | Processing | PLANNED | `unrealistic_addon/core/processing.py` | NOT RUN | Current hook validates only; it does not optimize |
| Collision proxy / LOD operators | Authoring | PLANNED | — | — | Not implemented |
| Native engine hand-off | Interchange | PLANNED | — | — | No Unrealistic-Engine importer integration proven |
| Asset budgets reconciled to engine | Contract | BLOCKED | `unrealistic_addon/core/spec.py` | NOT RUN | Current class limits are starting defaults, not engine-verified budgets |

## Handoff

- Branch: `build/blender-addon-verification-fixes`
- Base: `main`
- Blender runtime verification: NOT RUN in this environment.
- Python unit tests: NOT RUN in this environment; CI workflow added for execution.
- Do not describe the add-on as release-ready until Blender packaging, fixture export, round-trip, and engine import are verified.
