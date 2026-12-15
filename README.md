# Unrealistic Blender Add-on

Validates scenes against the Unrealistic Engine asset spec, exports a locked GLB preset, and writes `asset.manifest.json`
(source/GLB SHA-256, tool versions, preset, validation report). Part C.3 of the Unrealistic Engine master prompt.

- `unrealistic_addon/core/` — pure Python (validator, manifest, safe process runner, presets). Tested outside Blender.
- `unrealistic_addon/*.py` — Blender glue (extraction, operators, panel, preferences). **Not yet run in Blender.**
- `tools/headless_export.py` — CI entry point.

Run tests: `python -m unittest discover -s tests -v`

Security: no network, no telemetry; external programs only via a user-set absolute path with an argv list (never a shell),
and disabled while MCP-safe mode is on. Review `STATUS.md` before relying on anything here.
