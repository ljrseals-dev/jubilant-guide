import os

import bpy

from . import scene_extract
from .core import manifest as mf
from .core import presets, processing, spec, validator

ADDON_VERSION = "0.1.0"


def _prefs(context):
    return context.preferences.addons[__package__].preferences


def _targets(context):
    return [o for o in context.scene.objects if o.type in {"MESH", "ARMATURE", "EMPTY"}]


def _run_validation(context):
    limits = spec.limits_for(context.scene.unreal_asset_class)
    return validator.validate(scene_extract.extract(_targets(context)), limits)


class UNREAL_OT_validate(bpy.types.Operator):
    bl_idname = "unreal.validate"
    bl_label = "Validate Scene"

    def execute(self, context):
        rep = _run_validation(context)
        for f in rep.findings:
            self.report({"ERROR" if f.severity == "fail" else "WARNING"}, f"{f.code} {f.object}: {f.message}")
        self.report({"INFO"}, f"Validation: {rep.status.upper()} ({rep.total_triangles} tris)")
        return {"FINISHED"} if rep.status != validator.FAIL else {"CANCELLED"}


class UNREAL_OT_export(bpy.types.Operator):
    bl_idname = "unreal.export"
    bl_label = "Validate + Export GLB + Manifest"

    def execute(self, context):
        prefs, scn = _prefs(context), context.scene
        if not bpy.data.filepath:
            self.report({"ERROR"}, "Save the .blend first (its hash goes in the manifest)")
            return {"CANCELLED"}
        if bpy.data.is_dirty:
            self.report({"WARNING"}, "Unsaved changes: manifest source hash reflects the saved file")
        rep = _run_validation(context)
        if rep.status == validator.FAIL:
            self.report({"ERROR"}, "Validation failed; export refused. Run Validate for details")
            return {"CANCELLED"}

        project = os.path.dirname(bpy.data.filepath)
        out_dir = os.path.realpath(os.path.join(project, prefs.output_subdir))
        if os.path.commonpath([project, out_dir]) != os.path.realpath(project):
            self.report({"ERROR"}, "Output folder must be inside the project folder")
            return {"CANCELLED"}
        os.makedirs(out_dir, exist_ok=True)
        name = scn.unreal_asset_name or "Asset"
        glb = os.path.join(out_dir, f"{name}.glb")

        for o in context.scene.objects:
            o.select_set(o in _targets(context))
        bpy.ops.export_scene.gltf(filepath=glb, **presets.PRESET)
        if not os.path.isfile(glb):  # never trust the call alone
            self.report({"ERROR"}, "Export reported success but no GLB was written")
            return {"CANCELLED"}

        proc = None
        if prefs.gltf_transform_path and not prefs.safe_mode:
            proc = processing.run_tool(prefs.gltf_transform_path, ["validate", glb])
        elif prefs.gltf_transform_path:
            proc = {"skipped": "safe mode"}

        m = mf.build_manifest(
            asset_name=name, asset_class=scn.unreal_asset_class,
            blend_path=bpy.data.filepath, glb_path=glb,
            blender_version=".".join(map(str, bpy.app.version)), addon_version=ADDON_VERSION,
            spec_version=spec.SPEC_VERSION, preset_name=presets.PRESET_NAME, preset=presets.PRESET,
            report=rep.to_dict(), author=scn.unreal_author, license_id=scn.unreal_license, processing=proc)
        mf.write_manifest(m, os.path.join(out_dir, f"{name}.manifest.json"))
        self.report({"INFO"}, f"Exported {glb}")
        return {"FINISHED"}


class UNREAL_PT_panel(bpy.types.Panel):
    bl_label = "Unrealistic"
    bl_idname = "UNREAL_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Unrealistic"

    def draw(self, context):
        s = context.scene
        col = self.layout.column()
        for p in ("unreal_asset_name", "unreal_asset_class", "unreal_author", "unreal_license"):
            col.prop(s, p)
        col.operator("unreal.validate")
        col.operator("unreal.export")


CLASSES = (UNREAL_OT_validate, UNREAL_OT_export, UNREAL_PT_panel)
