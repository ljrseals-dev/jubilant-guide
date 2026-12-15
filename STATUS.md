# STATUS

| Feature | Layer | Status | Evidence | Last verified | Notes |
|---|---|---|---|---|---|
| Validator core | 1 | TESTED | tests/test_validator.py | see session log | pure Python |
| Manifest builder (hash, determinism) | 1 | TESTED | tests/test_manifest.py | see session log | SOURCE_DATE_EPOCH honoured |
| Safe external-tool runner | 1 | TESTED | tests/test_processing.py | see session log | no shell, argv list |
| bpy scene extraction | 1 | IMPLEMENTED | — | — | NOT RUN in Blender |
| Export operator + panel + prefs | 1 | IMPLEMENTED | — | — | NOT RUN; preset keys unverified per Blender version |
| glTF-Transform hook | 1 | IMPLEMENTED | — | — | NOT RUN; runs `validate` only; needs user path, disabled in safe mode |
| Headless CI (Blender) | 1 | PLANNED | tools/headless_export.py | — | needs pinned Blender + fixture .blend files |
| Exporter round-trip test | 1 | PLANNED | — | — | |
| Collision proxy / LOD operators | 1 | PLANNED | — | — | |
| Engine hand-off to assets/processed | 1 | PLANNED | — | — | |
| License | — | BLOCKED | — | — | owner decision; manifest holds a GPL-3.0-or-later placeholder |

Open: verify blender_manifest.toml fields and extension packaging against current Blender docs; MCP-safe mode is a global toggle and cannot detect remote callers.
