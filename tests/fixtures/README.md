# Blender headless fixtures and smoke test

A committed binary `.blend` fixture is not required. The headless smoke test creates a disposable scene at runtime, saves it into a temporary directory, invokes the installed add-on through Blender's add-on manager, verifies the GLB and manifest hashes, and removes the temporary artifacts.

Run from the repository root with Blender 4.2 or newer:

```sh
blender --background --python tools/headless_smoke_test.py
```

The smoke test requires the Blender glTF 2.0 exporter to be available. If the exporter is missing or the Blender operator API differs from the configured preset, the test exits non-zero and reports the error. Do not interpret a skipped or unavailable Blender invocation as a pass.

The test verifies the add-on's local authoring/export path only. It does not verify native engine import, visual equivalence, animation playback, collision handling, LOD behavior, or round-trip preservation.

The older fixture-based entry point remains available for a user-supplied disposable saved scene:

```sh
blender --background tests/fixtures/known_good.blend --python tools/headless_export.py
```

Do not commit production assets or private project scenes as fixtures.
