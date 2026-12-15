# Implementation status

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | Authoring | IMPLEMENTED | `unrealistic_addon/core/validator.py`; `tests/test_validator.py` | CI run 49436761653 | Python unit suite passed |
| Manifest builder and SHA-256 | Authoring | IMPLEMENTED | `unrealistic_addon/core/manifest.py`; `tests/test_manifest.py` | CI run 49436761653 | Deterministic timestamp supported by SOURCE_DATE_EPOCH |
| Safe external-tool runner | Authoring | IMPLEMENTED | `unrealistic_addon/core/processing.py`; `tests/test_processing.py` | CI run 49436761653 | Absolute executable path, argv list, shell disabled |
| Blender scene extraction | Authoring | IMPLEMENTED | `unrealistic_addon/scene_extract.py` | NOT RUN | Requires Blender runtime |
| Blender validation/export operators | Authoring | IMPLEMENTED | `unrealistic_addon/operators.py` | NOT RUN | Source review only; Blender runtime checks remain outstanding |
| Blender registration cleanup | Authoring | IMPLEMENTED | `unrealistic_addon/__init__.py` | NOT RUN | Scene properties are removed during unregister |
| Blender extension manifest | Packaging | IMPLEMENTED | `unrealistic_addon/blender_manifest.toml`, root mirror; existing `LICENSE` | NOT RUN | Blender manifest validation/package build not run |
| Headless Blender entry point | Validation | IMPLEMENTED | `tools/headless_export.py` | NOT RUN | Requires a saved Blender scene |
| Generated Blender smoke test | Validation | IMPLEMENTED | `tools/headless_smoke_test.py`; `tests/fixtures/README.md` | NOT RUN | Creates temporary scene, exports GLB, checks manifest hashes; requires Blender + glTF exporter |
| Python test CI | Validation | PASS | Runs 49436761653 and 49436761591 | 2026-12-15 | Python compile/unit workflow and core unit workflow both completed successfully |
| Blender headless fixture | Validation | NOT REQUIRED for smoke test | `tools/headless_smoke_test.py` | NOT RUN | Smoke test generates a disposable scene; no binary fixture is committed |
| Export/import round-trip | Interchange | PLANNED | — | — | Compare geometry, bounds, and material data against actual exported fixture |
| glTF-Transform optimization | Processing | PLANNED | `unrealistic_addon/core/processing.py` | NOT RUN | Current hook validates only; it does not optimize |
| Collision proxy / LOD operators | Authoring | PLANNED | — | — | Not implemented |
| Native engine hand-off | Interchange | PLANNED | — | — | No Unrealistic-Engine importer integration proven |
| Asset budgets reconciled to engine | Contract | BLOCKED | `unrealistic_addon/core/spec.py` | NOT RUN | Current class limits are starter defaults, not engine-verified budgets |
| Repository map and engineering conventions | Documentation | IMPLEMENTED | `docs/REPO_MAP.md`; `docs/CONVENTIONS.md` | M0 merged | PR #2 merged at `5a85de15ceb94efac8c204e672cee269e941155a` |

## M0 handoff — complete

- Repository: `ljrseals-dev/jubilant-guide`
- Base commit: `449693fc2963454873c8c52a5e6f490699c7023c`
- Working branch: `build/addon-m0-repo-map-conventions`
- PR: [#2](https://github.com/ljrseals-dev/jubilant-guide/pull/2), merged.
- Merge commit: `5a85de15ceb94efac8c204e672cee269e941155a`.
- CI run 49436761653 (Python tests): PASS; compileall and unit-test steps succeeded.
- CI run 49436761591 (core-tests): PASS; unit-test step succeeded.
- Blender manifest validation/package build: NOT RUN.
- Blender runtime export: NOT RUN.
- Native Unrealistic Engine import: NOT RUN.

## M1 handoff — in progress

- Scope: make Blender operator integration testable without committing a binary `.blend` fixture.
- Working branch: `build/m1-headless-blender-smoke-test`.
- Base branch: `main`.
- Base commit: `5a85de15ceb94efac8c204e672cee269e941155a`.
- Added a disposable-scene smoke-test entry point that creates a cube asset, enables the add-on through Blender's add-on manager, saves a temporary source scene, runs the export operator, and checks output files and manifest SHA-256 values.
- The smoke test and Blender packaging/runtime commands remain NOT RUN until a Blender executable with the glTF 2.0 exporter is available.
- This test does not verify native engine import, visual equivalence, animation playback, collision, or LOD behavior.
