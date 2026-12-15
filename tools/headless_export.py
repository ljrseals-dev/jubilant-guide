"""Run the add-on in Blender without relying on a pre-installed extension.

Usage:
  blender --background fixture.blend --python tools/headless_export.py
Run from the repository root. Exit 0 only when the add-on export finishes.
"""
import os
import sys
import traceback

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

try:
    import unrealistic_addon

    unrealistic_addon.register()
    result = bpy_result = __import__("bpy").ops.unreal.export()
    print("UNREALISTIC_EXPORT_RESULT", result)
    if "FINISHED" not in result:
        sys.exit(1)
except SystemExit:
    raise
except Exception:
    traceback.print_exc()
    sys.exit(2)
finally:
    try:
        unrealistic_addon.unregister()
    except Exception:
        pass
