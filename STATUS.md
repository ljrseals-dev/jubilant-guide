# Implementation status

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | Authoring | IMPLEMENTED | `unrealistic_addon/core/validator.py`; `tests/test_validator.py` | 2026-12-14 source review | Pure Python; test execution awaits CI |
| Manifest builder and SHA-256 | Authoring | IMPLEMENTED | `unrealistic_addon/core/manifest.py`; `tests/test_manifest.py` | 2026-12-14 source review | Deterministic timestamp supported by SOURCE_DATE_EPOCH |
| Safe external-tool runner | Authoring | IMPLEMENTED | `unrealistic_addon/core/processing.py`; `tests/test_processing.py` | 2026-12-14 source review | Absolute executable path, argv list, shell disabled |
| Blender scene extraction | Authoring | IMPLEMENTED | `unrealistic_addon/scene_extract.py` | NOT RUN | Requires Blender runtime |
| Blender validation/export operators | Authoring | IMPLEMENTED | `unrealistic_addon/operators.py` | NOT RUN | Added saved-file, path, asset-name, exporter, result, and error checks |
| Blender registration cleanup | Authoring | IMPLEMENTED | `unrealistic_addon/__init__.py` | NOT RUN | Scene properties are removed during unregister |
| Blender extension manifest | Packaging | IMPLEMENTED | `unrealistic_addon/blender_manifest.toml`, root manifest mirror; existing `LICENSE` | NOT RUN | Metadata follows Blender 4.2+ manifest format; package validation/build not run |
| Headless Blender entry point | Validation | IMPLEMENTED | `tools/headless_export.py` | NOT RUN | Requires Blender and a saved fixture .blend |
| Python test CI | Validation | IMPLEMENTED | `.github/workflows/python-tests.yml` | NOT RUN | Workflow added; no CI run result recorded yet |
| Blender headless fixture | Validation | BLOCKED | `tests/fixtures/README.md` | NOT RUN | No redistributable fixture .blend supplied |
| Export/import round-trip | Interchange | PLANNED | — | — | Compare vertex count, bounds, and material data |
| glTF-Transform optimization | Processing | PLANNED | `unrealistic_addon/core/processing.py` | NOT RUN | Current hook validates only; it does not optimize |
| Collision proxy / LOD operators | Authoring | PLANNED | — | — | Not implemented |
| Native engine hand-off | Interchange | PLANNED | — | — | No Unrealistic-Engine importer integration proven |
| Asset budgets reconciled to engine | Contract | BLOCKED | `unrealistic_addon/core/spec.py` | NOT RUN | Current class limits are starter defaults, not engine-verified budgets |

## Handoff

- Branch: `build/blender-addon-verification-fixes`
- Base: `main`
- Python unit tests: NOT RUN in this environment; GitHub Actions workflow added.
- Blender manifest validation and extension packaging: NOT RUN.
- Blender runtime export: NOT RUN; no disposable fixture scene exists.
- Native Unrealistic Engine import: NOT RUN.
- Do not label this add-on release-ready until CI, Blender packaging, fixture export, round-trip, and native import are verified.
