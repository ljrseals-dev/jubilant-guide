# Add-on engineering conventions

This document records conventions visible in the current implementation and constraints for future work. It does not declare unimplemented behavior as complete.

## Language and runtime separation

- Add-on and pure core code use Python.
- Keep `unrealistic_addon/core/` importable without Blender. It uses plain Python records and standard-library facilities.
- Keep all `bpy` and `bmesh` access in Blender-facing modules such as `scene_extract.py`, `operators.py`, `preferences.py`, and registration glue.
- Do not import Blender Python into the native C++17 engine. The Blender add-on and native runtime remain separate processes/components connected through a documented asset interchange format.
- Tests for pure core logic must not require Blender. Blender integration tests must run under a real supported Blender executable with a disposable saved scene.

## Asset naming and classification

- Asset names use ASCII letters/digits separated by single underscores: `^[A-Za-z0-9]+(_[A-Za-z0-9]+)*$`.
- Supported classes are `prop`, `character`, and `environment`.
- LOD suffixes use `_LOD0`, `_LOD1`, etc. Only LOD0 (and unsuffixed meshes) count toward the current triangle budget.
- Collision proxy names end in `_COL`. Current validation exempts collision proxies from UV, material, and texture requirements; they are not exempt from all geometry checks.
- Empty scene input fails validation. Empty objects are accepted as metadata/scene objects after name validation and do not undergo mesh checks.

## Current starter budgets

The current defaults are defined in `unrealistic_addon/core/spec.py` and mirrored in `docs/ASSET_SPEC.md`:

| Class | LOD0 triangles | Materials | Texture dimension |
|---|---:|---:|---:|
| prop | 10,000 | 4 | 2,048 px |
| character | 50,000 | 8 | 4,096 px |
| environment | 100,000 | 16 | 4,096 px |

Other current defaults: maximum 128 bones, maximum 4 non-zero vertex-group influences per vertex, and transform tolerance 1e-4. These are starter values, not verified engine budgets. Do not present them as final production limits without cross-repository evidence and approval.

## Validation behavior

- Scale must be approximately (1,1,1) and Euler rotation approximately (0,0,0), using the configured tolerance.
- Meshes require UVs unless named as collision proxies.
- N-gons (faces with more than four vertices) fail validation.
- Non-manifold edges on non-collision meshes produce warnings.
- Missing external image files and textures exceeding the class dimension limit fail validation.
- Armatures exceeding the bone limit fail; mesh influence counts exceeding the limit fail.
- The report status is `fail` if any failure exists, otherwise `warn` if any warning exists, otherwise `pass`.

## Export and coordinate conventions

- Export uses the named preset `unreal-glb-v1`; update the preset name/version when changing settings that affect output compatibility.
- The preset selects GLB, enables Y-up export, applies transforms, exports UVs/normals/tangents/materials/skins/animations, disables cameras/lights/extras, and uses selection-only export.
- Blender's internal scene coordinate basis and glTF's exported basis are handled at the exporter boundary. A future native importer must be tested against actual exported fixtures before deciding whether any additional conversion is needed.
- The preset's keyword compatibility is not runtime-verified yet. Do not claim that Blender export is operational until the supported Blender build runs the integration fixture.

## Provenance manifest

- Manifest schema is currently integer version 1.
- Source `.blend` and output `.glb` are SHA-256 hashed.
- The timestamp uses `SOURCE_DATE_EPOCH` when set; otherwise it uses the current UTC time.
- The manifest records the basename of source/output files, Blender/add-on/spec versions, export preset/settings, validation report, optional processing result, author, and license identifier.
- SHA-256 hashes provide content identity/integrity checks, not signatures or identity authentication.

## External process boundary

- External executable paths must be absolute, existing files, and executable.
- Arguments are passed as a list of strings with `shell=False`.
- Execution has a timeout and captured output is bounded.
- The optional processing preference is not a bundled dependency. No package installation or automatic download is performed.
- MCP-safe mode defaults to enabled and skips the external tool. It is a user-configured global toggle, not caller authentication or a per-request security boundary.

## Error handling and lifecycle

- Blender operators convert caught exceptions into Blender operator error reports and cancellation results.
- Export refuses unsaved files. Interactive export also refuses dirty scenes.
- In background mode only, callers may pass the hidden `confirm_saved_source=True` operator property to assert that the exact active `.blend` has just been saved and the scene has not changed since. This explicit assertion exists because Blender's `bpy.data.is_dirty` does not reliably track script-driven changes; it is not exposed in the UI and does not save the scene for the caller.
- Export output is constrained to a subdirectory under the saved project directory.
- The export operator restores the prior selection and active object in a `finally` block.
- Registration cleanup removes scene properties and unregisters classes in reverse order.
- Future changes should preserve cleanup behavior and should test failure paths as well as successful paths.

## Testing and change discipline

- Pure-Python tests cover validator, manifest, and external-process helper behavior.
- Syntax compilation and unit tests are configured in GitHub Actions.
- Blender registration, operator behavior, extension packaging, GLB export, round-trip, and native engine import are separate verification layers.
- Record every unexecuted layer as `NOT RUN`; a passing pure-Python suite does not imply Blender integration passed.
- Do not introduce dependencies, network access, telemetry, compression, or native-engine assumptions without an explicit reviewed change.
