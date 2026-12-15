# Unrealistic Blender Add-on

A dedicated Blender authoring module for Unrealistic Engine. It validates scenes against the current starter asset rules, exports GLB using a named preset, and writes a SHA-256 provenance manifest.

This repository is **not** the native engine runtime. It is Part C.3 of the Unrealistic Engine ecosystem.

## Current capabilities

- `unrealistic_addon/core/` — pure-Python asset validation, asset limits, manifest generation, SHA-256 hashing, export presets, and a safe external-process runner.
- `unrealistic_addon/scene_extract.py` — extracts Blender scene data for validation.
- `unrealistic_addon/operators.py` — validation and GLB export operators with saved-scene, output-path, asset-name, exporter-availability, and export-result checks.
- `unrealistic_addon/blender_manifest.toml` — canonical Blender 4.2+ extension manifest beside the add-on package entry point. The root manifest is kept in sync as repository metadata.
- `tools/headless_export.py` — headless entry point for a saved disposable Blender scene.
- `tools/headless_smoke_test.py` — creates a disposable scene, runs the add-on export operator, and verifies GLB/manifest hashes under Blender.
- `tests/` — pure-Python unit tests.
- `.github/workflows/` — Python syntax/unit-test CI plus a pinned Blender 4.2.23 integration, manifest-validation, and extension-package job.

## Engineering documentation

- [Repository map](docs/REPO_MAP.md) — module responsibilities, data flow, integration boundaries, CI, and known gaps.
- [Engineering conventions](docs/CONVENTIONS.md) — naming, starter budgets, validation, export, provenance, and safety conventions.
- [Asset specification](docs/ASSET_SPEC.md) — current starter asset rules; values are not yet engine-verified.
- [Implementation status](STATUS.md) — evidence ledger and session handoff.
- [Third-party inventory](THIRD_PARTY.md) — dependencies and license verification status.

## Blender extension packaging

The extension targets Blender 4.2.0 and newer.

Validate the manifest:

```sh
blender --command extension validate unrealistic_addon
```

Build the extension package:

```sh
blender --command extension build --source-dir unrealistic_addon --output-dir dist
```

Install the resulting ZIP in Blender using **Preferences → Get Extensions → Install from Disk** (menu wording may vary by Blender version).

## Tests

Run the pure-Python suite:

```sh
python -m compileall -q unrealistic_addon tests tools
python -m unittest discover -s tests -v
```

Run the Blender integration smoke test with Blender 4.2 or newer and its glTF 2.0 exporter available. CI pins Blender 4.2.23, verifies the official archive against its SHA-256 sidecar, then runs this test and the extension packaging checks:

```sh
blender --background --python tools/headless_smoke_test.py
```

The smoke test creates and removes its own disposable scene, verifies GLB/manifest SHA-256 values, then imports the GLB back into Blender and compares mesh count, triangle count, material count, and world-space bounds. This is a Blender-to-GLB-to-Blender round-trip check, not a native-engine import test. See [tests/fixtures/README.md](tests/fixtures/README.md) for details.

## Export behavior and safety

- Save the `.blend` before exporting. Interactive export refuses unsaved scene changes so the source hash cannot silently describe an older file.
- Headless automation may pass `confirm_saved_source=True` to `bpy.ops.unreal.export` only in background mode, and only after saving the exact current scene to the active `.blend` with no subsequent scene edits. Blender's `bpy.data.is_dirty` is not a reliable indicator for script-driven edits; this flag is an explicit caller assertion, not an automatic save.
- Asset names must contain letters/digits separated by single underscores.
- Output must remain inside the saved project's directory.
- Export requires Blender's glTF 2.0 exporter and verifies that the operator finished and the GLB file exists.
- Selection and active-object state are restored after export.
- Optional glTF-Transform execution requires a user-configured absolute executable path and argument list; it never uses a shell and is disabled in MCP-safe mode.
- The current external-tool hook runs validation only. It does **not** yet perform optimization or compression.
- No network access, telemetry, or automatic updates are included.

## Known gaps

- Asset budgets in `unrealistic_addon/core/spec.py` are starter values and have not been reconciled with measured Unrealistic Engine limits.
- Blender 4.2.23 CI passes the generated-scene GLB/manifest smoke test, Blender-side GLB round-trip, extension manifest validation, and extension package build. Native-engine import remains unverified.
- Export/import round-trip comparison, collision/LOD helpers, optimization pipeline, and native engine hand-off remain planned.
- No claim is made that the native C++17 engine can import these GLBs yet.

See [STATUS.md](STATUS.md) for the feature ledger and current verification state.
