# Repository map

## Purpose and boundary

`jubilant-guide` contains the Unrealistic Blender Add-on (ecosystem Part C.3). It is an authoring/export tool, not the Unrealistic Engine runtime. Its current responsibility is to validate Blender scene data, export a GLB with a named preset, and write a SHA-256 provenance manifest.

The native engine is maintained separately in `ljrseals-dev/Unrealistic-Engine`. This repository does not currently contain a native GLB importer, runtime asset loader, or proof that exported GLBs can be consumed by the engine.

## Source map

| Path | Responsibility | Runtime boundary |
|---|---|---|
| `unrealistic_addon/core/spec.py` | Versioned starter limits for prop, character, and environment assets | Pure Python |
| `unrealistic_addon/core/validator.py` | Validates plain `ObjectInfo` records and creates pass/warn/fail findings | Pure Python; no Blender import |
| `unrealistic_addon/core/manifest.py` | SHA-256 file hashing, deterministic timestamp support, manifest construction/writing | Python standard library |
| `unrealistic_addon/core/presets.py` | Named glTF export settings | Pure Python constants; verified by Blender 4.2.23 CI |
| `unrealistic_addon/core/processing.py` | Optional external process runner using absolute executable path, argv list, no shell, and timeout | Python standard library; caller controls whether enabled |
| `unrealistic_addon/scene_extract.py` | Converts Blender objects into validator records | Blender `bpy` and `bmesh` |
| `unrealistic_addon/operators.py` | Validate/export operators, selection restoration, GLB output and manifest hand-off | Blender runtime |
| `unrealistic_addon/preferences.py` | User preferences for safe mode, optional glTF-Transform path, and output subfolder | Blender runtime |
| `unrealistic_addon/__init__.py` | Add-on metadata, registration and unregistration | Blender runtime when `bpy` is available |
| `unrealistic_addon/blender_manifest.toml` | Blender 4.2+ extension manifest | Packaging metadata |
| `blender_manifest.toml` | Root mirror of extension manifest | Repository metadata; keep synchronized |
| `tools/headless_export.py` | Imports this checkout into Blender and invokes the export operator for a saved scene | Requires Blender and a saved fixture |
| `tools/headless_smoke_test.py` | Creates a temporary Blender scene, exports GLB, verifies manifest hashes, re-imports GLB, and compares geometry/material invariants | Requires Blender and the glTF 2.0 importer/exporter; removes temporary artifacts |
| `tests/test_*.py` | Pure-Python unit tests for validator, manifest, and process runner | Does not validate Blender operator behavior |
| `tests/fixtures/README.md` | Requirements for a disposable Blender fixture | No fixture scene is currently committed |
| `docs/ASSET_SPEC.md` | Human-readable starter asset rules | Defaults; not yet engine-verified |
| `.github/workflows/ci.yml` | Core unit tests plus pinned Blender 4.2.23 smoke test, manifest validation, and extension package build | Python 3.11 and Blender 4.2.23 |
| `.github/workflows/python-tests.yml` | Syntax compilation and unit-test workflow | Python 3.11 |

## Current data flow

1. The Blender operator selects scene objects of type mesh, armature, or empty.
2. `scene_extract.py` evaluates mesh data and creates plain `ObjectInfo` records.
3. The pure-Python validator checks names, transforms, topology, UVs, materials, texture references/dimensions, skin influences, bone counts, and the LOD0 triangle budget.
4. If validation does not fail, the export operator writes a GLB using `unreal-glb-v1`.
5. The operator hashes the saved `.blend` source and exported GLB and writes a JSON manifest containing tool/spec versions, preset, validation report, author/license metadata, optional processing result, and timestamp.
6. Optional glTF-Transform invocation is a validation hook only. The current code does not perform mesh optimization or compression.

## Integration contract and non-claims

- GLB is the interchange artifact; the add-on does not own the native engine's runtime asset types.
- The export preset sets `export_yup=True`; do not add a second coordinate conversion in a future importer without an explicit tested conversion contract.
- The exporter is configured to apply transforms and include selected scene objects, skins, and animations while excluding cameras, lights, and extras.
- The asset manifest records hashes and provenance; it is not a signature and does not prove publisher identity.
- The optional external-tool runner is disabled by default through MCP-safe mode. It accepts an absolute executable path and argument list and never invokes a shell.
- No network access, telemetry, or automatic update mechanism is present in the documented current scope.
- A Blender-side GLB round-trip smoke check compares mesh count, triangle count, material count, and world-space bounds. It is not a native engine round-trip.
- No native engine import, collision/LOD authoring, optimization, or compression capability is claimed.

## CI and verification

Two workflows still overlap on Python unit-test execution. `python-tests.yml` additionally runs bytecode compilation. `ci.yml` now adds a Blender 4.2.23 integration job: it downloads the official Linux archive, verifies it against the official SHA-256 sidecar, runs the generated-scene smoke test, validates the extension manifest, and builds the extension package. The Blender 4.2.23 job passes the generated-scene export smoke test, extension manifest validation, and package build.

Commands documented by the repository:

```sh
python -m compileall -q unrealistic_addon tests tools
python -m unittest discover -s tests -v
blender --command extension validate unrealistic_addon
blender --command extension build --source-dir unrealistic_addon --output-dir dist
blender --background tests/fixtures/known_good.blend --python tools/headless_export.py
```

The Python commands can run without Blender. The last two Blender commands require a compatible Blender executable; the headless export also requires the disposable fixture described in `tests/fixtures/README.md`.

## Known gaps

- Starter asset limits have not been reconciled against measured native-engine limits.
- Preset option compatibility has been verified on Blender 4.2.23; other Blender versions are not yet covered.
- No disposable `.blend` fixture is committed; the smoke test generates one in a temporary directory.
- Blender 4.2.23 extension validation/build, operator execution, and GLB export passed CI.
- Blender-side round-trip comparison passed CI on Blender 4.2.23. Native engine import remains unverified and is not covered by the Blender smoke test.
- The optional glTF-Transform path currently performs validation only.
