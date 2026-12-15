# Implementation status

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | Authoring | IMPLEMENTED | `unrealistic_addon/core/validator.py`; `tests/test_validator.py` | 2026-12-14 source review | Pure Python; test execution awaits CI |
| Manifest builder and SHA-256 | Authoring | IMPLEMENTED | `unrealistic_addon/core/manifest.py`; `tests/test_manifest.py` | 2026-12-14 source review | Deterministic timestamp supported by SOURCE_DATE_EPOCH |
| Safe external-tool runner | Authoring | IMPLEMENTED | `unrealistic_addon/core/processing.py`; `tests/test_processing.py` | 2026-12-14 source review | Absolute executable path, argv list, shell disabled |
| Blender scene extraction | Authoring | IMPLEMENTED | `unrealistic_addon/scene_extract.py` | NOT RUN | Requires Blender runtime |
| Blender validation/export operators | Authoring | IMPLEMENTED | `unrealistic_addon/operators.py` | NOT RUN | Source review only; Blender runtime checks remain outstanding |
| Blender registration cleanup | Authoring | IMPLEMENTED | `unrealistic_addon/__init__.py` | NOT RUN | Scene properties are removed during unregister |
| Blender extension manifest | Packaging | IMPLEMENTED | `unrealistic_addon/blender_manifest.toml`, root mirror; existing `LICENSE` | NOT RUN | Blender manifest validation/package build not run |
| Headless Blender entry point | Validation | IMPLEMENTED | `tools/headless_export.py` | NOT RUN | Requires Blender and a saved fixture .blend |
| Python test CI | Validation | IMPLEMENTED | `.github/workflows/ci.yml`; `.github/workflows/python-tests.yml` | NOT VERIFIED | Two overlapping workflows exist; no run result recorded in this change |
| Blender headless fixture | Validation | BLOCKED | `tests/fixtures/README.md` | NOT RUN | No redistributable fixture .blend supplied |
| Export/import round-trip | Interchange | PLANNED | — | — | Compare geometry, bounds, and material data against actual exported fixture |
| glTF-Transform optimization | Processing | PLANNED | `unrealistic_addon/core/processing.py` | NOT RUN | Current hook validates only; it does not optimize |
| Collision proxy / LOD operators | Authoring | PLANNED | — | — | Not implemented |
| Native engine hand-off | Interchange | PLANNED | — | — | No Unrealistic-Engine importer integration proven |
| Asset budgets reconciled to engine | Contract | BLOCKED | `unrealistic_addon/core/spec.py` | NOT RUN | Current class limits are starter defaults, not engine-verified budgets |
| Repository map and engineering conventions | Documentation | IMPLEMENTED | `docs/REPO_MAP.md`; `docs/CONVENTIONS.md` | 2026-12-15 source review | Documents current code paths and explicitly records unverified behavior |

## M0 handoff

- Repository: `ljrseals-dev/jubilant-guide`
- Base branch: `main`
- Base commit: `449693fc2963454873c8c52a5e6f490699c7023c`
- Working branch: `build/addon-m0-repo-map-conventions`
- Scope: repository map, conventions, README navigation, and status ledger only.
- Existing add-on implementation and workflows were preserved; no runtime code or dependency was changed.
- Python compile/unit tests: NOT RUN in this change.
- Blender manifest validation and extension packaging: NOT RUN.
- Blender runtime export: NOT RUN; no disposable fixture scene exists.
- Export/import round-trip: NOT RUN.
- Native Unrealistic Engine import: NOT RUN.
- M0 documentation work is implemented in the branch; it is not a claim that Blender integration or native engine hand-off is complete.
