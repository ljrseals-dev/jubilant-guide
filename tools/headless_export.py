"""blender --background scene.blend --python tools/headless_export.py
Exits non-zero if validation or export fails. Intended for CI (NOT RUN until Blender is available)."""
import sys

import bpy

try:
    bpy.ops.preferences.addon_enable(module="unrealistic_addon")
except Exception as e:  # noqa
    print(f"addon enable failed: {e}")
    sys.exit(2)

result = bpy.ops.unreal.export()
print("RESULT", result)
sys.exit(0 if result == {"FINISHED"} else 1)
