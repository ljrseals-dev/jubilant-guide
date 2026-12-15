"""Generate a disposable Blender scene and verify the add-on's GLB+manifest path.

Run with:
  blender --background --python tools/headless_smoke_test.py

The scene and generated artifacts live in a temporary directory and are removed
when the process exits. This is an integration smoke test, not a native-engine
round-trip test.
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import traceback


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    import bpy

    repo_root = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)

    temp_root = tempfile.mkdtemp(prefix="unrealistic-blender-smoke-")
    addon_enabled = False
    try:
        # Use Blender's add-on manager so AddonPreferences are available to the operator.
        result = bpy.ops.preferences.addon_enable(module="unrealistic_addon")
        require("FINISHED" in result, "Could not enable unrealistic_addon")
        addon_enabled = True

        scene = bpy.context.scene
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete(use_global=False)

        bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 0.0))
        obj = bpy.context.object
        obj.name = "Crate"
        obj.data.name = "CrateMesh"
        obj.scale = (1.0, 1.0, 1.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)

        # Ensure a UV layer exists even if the primitive operator's defaults change.
        mesh = obj.data
        if not mesh.uv_layers:
            uv_layer = mesh.uv_layers.new(name="UVMap")
            for loop in mesh.loops:
                vertex = mesh.vertices[loop.vertex_index].co
                uv_layer.data[loop.index].uv = (vertex.x * 0.5 + 0.5,
                                                vertex.y * 0.5 + 0.5)

        material = bpy.data.materials.new(name="CrateMaterial")
        material.diffuse_color = (0.35, 0.42, 0.5, 1.0)
        obj.data.materials.append(material)

        scene.unreal_asset_name = "Crate"
        scene.unreal_asset_class = "prop"
        scene.unreal_author = "Unrealistic Add-on Smoke Test"
        scene.unreal_license = "CC0-1.0"

        addon_prefs = bpy.context.preferences.addons["unrealistic_addon"].preferences
        addon_prefs.safe_mode = True
        addon_prefs.output_subdir = "assets/source"

        blend_path = os.path.join(temp_root, "known_good.blend")
        print("DIRTY_BEFORE_SAVE", bpy.data.is_dirty)
        save_result = bpy.ops.wm.save_as_mainfile(filepath=blend_path)
        require("FINISHED" in save_result and os.path.isfile(blend_path),
                "Could not save disposable Blender fixture")
        print("DIRTY_AFTER_SAVE", bpy.data.is_dirty)

        # Reopen the exact saved source, then persist any load-time changes before export.
        # The operator hashes this on-disk source and refuses a dirty in-memory scene.
        open_result = bpy.ops.wm.open_mainfile(filepath=blend_path)
        require("FINISHED" in open_result, "Could not reopen the saved disposable Blender fixture")
        print("DIRTY_AFTER_REOPEN", bpy.data.is_dirty)
        if bpy.data.is_dirty:
            resave_result = bpy.ops.wm.save_as_mainfile(filepath=blend_path)
            require("FINISHED" in resave_result, "Could not re-save the reopened Blender fixture")
        print("DIRTY_AFTER_FINAL_SAVE", bpy.data.is_dirty)
        require(not bpy.data.is_dirty, "Disposable fixture remains dirty after final save")

        # Add-on preferences survive reopening the .blend because they are user preferences.
        export_result = bpy.ops.unreal.export()
        require("FINISHED" in export_result,
                "Unrealistic export operator did not finish: " + repr(export_result))

        output_dir = os.path.join(temp_root, "assets", "source")
        glb_path = os.path.join(output_dir, "Crate.glb")
        manifest_path = os.path.join(output_dir, "Crate.manifest.json")
        require(os.path.isfile(glb_path), "GLB output was not created")
        require(os.path.isfile(manifest_path), "Manifest output was not created")

        with open(manifest_path, "r", encoding="utf-8") as stream:
            manifest = json.load(stream)
        require(manifest.get("asset") == "Crate", "Manifest asset name mismatch")
        require(manifest.get("source", {}).get("sha256") == sha256(blend_path),
                "Manifest source SHA-256 mismatch")
        require(manifest.get("output", {}).get("sha256") == sha256(glb_path),
                "Manifest GLB SHA-256 mismatch")
        require(manifest.get("validation", {}).get("status") in {"pass", "warn"},
                "Manifest validation status is not successful")

        print("UNREALISTIC_BLENDER_SMOKE_TEST PASS")
        print("BLENDER_VERSION", bpy.app.version_string)
        print("GLB_BYTES", os.path.getsize(glb_path))
        print("MANIFEST_SCHEMA", manifest.get("schema"))
        print("VALIDATION_STATUS", manifest["validation"]["status"])
        return 0
    finally:
        if addon_enabled:
            try:
                bpy.ops.preferences.addon_disable(module="unrealistic_addon")
            except Exception:
                pass
        shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(1)
