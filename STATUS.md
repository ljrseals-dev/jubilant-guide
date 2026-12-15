# Implementation status

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | Authoring | IMPLEMENTED | `unrealistic_addon/core/validator.py`; `tests/test_validator.py` | CI run 49439060189 | Python unit suite passed |
| Manifest builder and SHA-256 | Authoring | IMPLEMENTED | `unrealistic_addon/core/manifest.py`; `tests/test_manifest.py` | CI run 49439060189 | Deterministic timestamp supported by SOURCE_DATE_EPOCH |
| Safe external-tool runner | Authoring | IMPLEMENTED | `unrealistic_addon/core/processing.py`; `tests/test_processing.py` | CI run 49439060189 | Absolute executable path, argv list, shell disabled |
| Blender scene extraction | Authoring | VERIFIED | `unrealistic_addon/scene_extract.py`; `tools/headless_smoke_test.py` | CI run 49439059987 | Blender 4.2.23 generated-scene validation passed |
| Blender validation/export operators | Authoring | VERIFIED | `unrealistic_addon/operators.py`; CI smoke log | CI run 49439059987 | GLB export completed; validation status pass |
| Blender registration cleanup | Authoring | IMPLEMENTED | `unrealistic_addon/__init__.py` | Source review | Registration is exercised by smoke test; unregister cleanup not separately exercised |
| Blender extension manifest | Packaging | VERIFIED | `unrealistic_addon/blender_manifest.toml` | CI run 49439059987 | Blender extension CLI reports successful TOML validation |
| Blender extension package | Packaging | VERIFIED | CI build output: `dist/unrealistic_addon-0.1.0.zip` | CI run 49439059987 | Package created; 9,473 bytes |
| Headless Blender entry point | Validation | NOT RUN | `tools/headless_export.py` | NOT RUN | Requires a user-supplied saved Blender scene |
| Generated Blender smoke test | Validation | PASS | `tools/headless_smoke_test.py` | CI run 49439059987 | Blender 4.2.23; GLB 2,476 bytes; manifest schema 1; source/output SHA-256 checks passed; validation status pass |
| Python test CI | Validation | PASS | Runs 49439060189 and 49439069749 | 2026-12-15 | Python compile/unit workflow and PR run passed |
| Blender 4.2 integration CI | Validation | PASS | Runs 49439059987 and 49439069782 | 2026-12-15 | Official archive checksum, Blender version, smoke export, extension validation, and package build passed |
| Blender headless fixture | Validation | NOT REQUIRED for generated smoke test | `tools/headless_smoke_test.py` | — | Smoke test generates a disposable scene; no binary fixture is committed |
| Blender GLB round-trip | Interchange | IMPLEMENTED; CI PENDING | `tools/headless_smoke_test.py` | PENDING | Imports the exported GLB into Blender and compares mesh count, triangle count, material count, and world-space bounds |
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
- Blender manifest validation/package build and runtime export were not part of M0.
- Native Unrealistic Engine import: NOT RUN.

## M1 handoff — Blender authoring/export CI verified

- Repository: `ljrseals-dev/jubilant-guide`.
- Working branch: `build/m1-blender-runtime-ci`.
- Base branch: `main`; base commit `fba63079ab0bd8e913df7a65157ed72513641dcf`.
- PR #3 merged the generated-scene smoke-test harness.
- PR #4 adds pinned Blender 4.2.23 CI, official release archive SHA-256 verification with mirror fallback, extension validation, and package build.
- The first Blender runs exposed that `bpy.data.is_dirty` can remain true after script-driven scene edits and saves. Interactive export still refuses dirty scenes. Headless export requires the explicit background-only `confirm_saved_source=True` assertion; the caller must save the exact active scene before invoking it and make no scene edits afterward.
- Final successful headless CI run: 49439059987 (push) and 49439069782 (pull request). It generated a cube asset, exported GLB, checked source/output SHA-256 values, and reported validation status `pass`.
- Extension manifest validation passed; extension package build produced `dist/unrealistic_addon-0.1.0.zip` (9,473 bytes).
- Python tests passed in runs 49439060189 (push) and 49439069749 (pull request).
- Blender-side round-trip is implemented and awaiting CI. Native engine import, visual equivalence, animation playback, collision, and LOD behavior remain unverified and are not covered by this smoke test.
