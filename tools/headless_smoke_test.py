"""Generate a disposable Blender scene and verify the add-on's GLB+manifest path.

Run with:
  blender --background --python tools/headless_smoke_test.py

The fixture is created in one Blender process, then exported in a fresh process
that loads the add-on before opening the saved file. This avoids relying on
bpy.data.is_dirty after programmatic scene edits in the fixture-generation process.
"""
import hashlib
import json
import os
import shutil
import subprocess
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


def create_fixture(repo_root, temp_root):
    import bpy

    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)

    result = bpy.ops.preferences.addon_enable(module="unrealistic_addon")
    require("FINISHED" in result, "Could not enable unrealistic_addon")

    scene = bpy.context.scene
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.object
    obj.name = "Crate"
    obj.data.name = "CrateMesh"
    obj.scale = (1.0, 1.0, 1.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)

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

    blend_path = os.path.join(temp_root, "known_good.blend")
    save_result = bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    require("FINISHED" in save_result and os.path.isfile(blend_path),
            "Could not save disposable Blender fixture")
    return blend_path


def export_fixture(blend_path):
    import bpy

    require(os.path.realpath(bpy.data.filepath) == os.path.realpath(blend_path),
            "Worker did not load the expected disposable fixture")

    addon = bpy.context.preferences.addons.get("unrealistic_addon")
    if addon is None:
        enable_result = bpy.ops.preferences.addon_enable(module="unrealistic_addon")
        require("FINISHED" in enable_result, "Could not enable unrealistic_addon in export worker")
        addon = bpy.context.preferences.addons.get("unrealistic_addon")
    require(addon is not None, "Add-on did not register in export worker")
    require(bpy.context.scene.unreal_asset_name == "Crate",
            "Saved asset name was not restored when the add-on registered")
    addon.preferences.safe_mode = True
    addon.preferences.output_subdir = "assets/source"

    # The worker loads the exact file saved by the fixture-generation process.
    # This explicit assertion is available only in background mode.
    export_result = bpy.ops.unreal.export(confirm_saved_source=True)
    require("FINISHED" in export_result,
            "Unrealistic export operator did not finish: " + repr(export_result))

    output_dir = os.path.join(os.path.dirname(blend_path), "assets", "source")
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


def main():
    import bpy

    repo_root = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    temp_root = tempfile.mkdtemp(prefix="unrealistic-blender-smoke-")
    try:
        blend_path = create_fixture(repo_root, temp_root)

        env = os.environ.copy()
        env["PYTHONPATH"] = repo_root + os.pathsep + env.get("PYTHONPATH", "")
        env["UNREALISTIC_SMOKE_WORKER"] = "1"
        command = [
            bpy.app.binary_path,
            "--background",
            "--factory-startup",
            "--python-use-system-env",
            blend_path,
            "--python",
            os.path.realpath(__file__),
        ]
        result = subprocess.run(
            command,
            cwd=repo_root,
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, file=sys.stderr, end="")
        require(result.returncode == 0,
                f"Fresh Blender export process failed with exit code {result.returncode}")
        return 0
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    try:
        if os.environ.get("UNREALISTIC_SMOKE_WORKER") == "1":
            import bpy
            export_fixture(bpy.data.filepath)
        else:
            sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(1)
