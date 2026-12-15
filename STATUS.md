# Implementation status

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | Authoring | IMPLEMENTED | `unrealistic_addon/core/validator.py`; `tests/test_validator.py` | CI run 49436761653 | Python unit suite passed |
| Manifest builder and SHA-256 | Authoring | IMPLEMENTED | `unrealistic_addon/core/manifest.py`; `tests/test_manifest.py` | CI run 49436761653 | Deterministic timestamp supported by SOURCE_DATE_EPOCH |
| Safe external-tool runner | Authoring | IMPLEMENTED | `unrealistic_addon/core/processing.py`; `tests/test_processing.py` | CI run 49436761653 | Absolute executable path, argv list, shell disabled |
| Blender scene extraction | Authoring | IMPLEMENTED | `unrealistic_addon/scene_extract.py` | PENDING BLENDER CI | Runtime verification is part of CI |
| Blender validation/export operators | Authoring | IMPLEMENTED | `unrealistic_addon/operators.py` | PENDING BLENDER CI | Smoke test exercises the export operator |
| Blender registration cleanup | Authoring | IMPLEMENTED | `unrealistic_addon/__init__.py` | PENDING BLENDER CI | Registration is exercised by smoke test |
| Blender extension manifest | Packaging | IMPLEMENTED | `unrealistic_addon/blender_manifest.toml`, root mirror; existing `LICENSE` | PENDING BLENDER CI | CI validates manifest and builds extension package |
| Headless Blender entry point | Validation | IMPLEMENTED | `tools/headless_export.py` | NOT RUN | Requires a user-supplied saved Blender scene |
| Generated Blender smoke test | Validation | IMPLEMENTED | `tools/headless_smoke_test.py`; `tests/fixtures/README.md` | FIRST RUN FAILED; FIX COMMITTED, RERUN PENDING | Blender 4.2.23 showed that bpy.data.is_dirty remains true for background script edits; export now has an explicit background-only saved-source assertion, and the smoke test uses it |
| Python test CI | Validation | PASS | Runs 49437380897, 49436761653, and 49436761591 | 2026-12-15 | Compile/unit workflows passed |
| Blender 4.2 integration CI | Validation | CONFIGURED | `.github/workflows/ci.yml`; run 49437380959 | PENDING RERUN | Official Blender 4.2.23 archive SHA-256 verification and version check passed; first smoke test exposed dirty-scene guard; manifest/package steps were skipped after failure |
| Blender headless fixture | Validation | NOT REQUIRED for generated smoke test | `tools/headless_smoke_test.py` | — | Smoke test generates a disposable scene; no binary fixture is committed |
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
- Blender manifest validation/package build: NOT RUN at M0.
- Blender runtime export: NOT RUN at M0.
- Native Unrealistic Engine import: NOT RUN.

## M1 handoff — in progress

- Repository: `ljrseals-dev/jubilant-guide`.
- Branch: `build/m1-blender-runtime-ci`.
- Base branch: `main`.
- Base commit: `fba63079ab0bd8e913df7a65157ed72513641dcf`.
- PR #3 merged the disposable-scene smoke-test harness at `fba63079ab0bd8e913df7a65157ed72513641dcf`.
- PR #4 adds Blender 4.2.23 CI, official archive SHA-256 verification, manifest validation, and extension packaging.
- First Blender 4.2.23 run (workflow 49437380959) verified the official archive checksum and version, then failed at the smoke test because Blender reported the saved scene dirty. Blender's bpy.data.is_dirty remains true after programmatic scene edits and save calls in the fixture-generation process. The harness exports from a fresh Blender process with the add-on enabled before loading the saved fixture. The export operator retains the interactive dirty-scene refusal; the background-only override requires an explicit caller assertion. CI rerun pending.
- Blender runtime export and packaging remain NOT VERIFIED until the rerun passes.
- Native engine import, visual equivalence, round-trip preservation, animation, collision, and LOD behavior remain outside this smoke test.
