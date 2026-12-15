"""Blender operators for validating and exporting Unrealistic assets."""
import os
import re

import bpy

from . import scene_extract
from .core import manifest as mf
from .core import presets, processing, spec, validator

ADDON_VERSION = "0.1.0"
ASSET_NAME_RE = re.compile(r"^[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*$")


def _prefs(context):
    return context.preferences.addons[__package__].preferences


def _targets(context):
    return [o for o in context.scene.objects if o.type in {"MESH", "ARMATURE", "EMPTY"}]


def _run_validation(context):
    limits = spec.limits_for(context.scene.unreal_asset_class)
    return validator.validate(scene_extract.extract(_targets(context)), limits)


def _safe_output_dir(project_dir, output_subdir):
    """Resolve an output directory and reject paths outside the saved project."""
    project = os.path.realpath(project_dir)
    output = os.path.realpath(os.path.join(project, output_subdir))
    try:
        inside = os.path.commonpath((project, output)) == project
    except ValueError:  # Different drives on Windows.
        inside = False
    if not inside:
        raise ValueError("Output folder must be inside the project folder")
    return output


class UNREAL_OT_validate(bpy.types.Operator):
    bl_idname = "unreal.validate"
    bl_label = "Validate Scene"

    def execute(self, context):
        try:
            rep = _run_validation(context)
        except Exception as exc:
            self.report({"ERROR"}, f"Validation could not complete: {exc}")
            return {"CANCELLED"}
        for finding in rep.findings:
            level = {"ERROR"} if finding.severity == validator.FAIL else {"WARNING"}
            self.report(level, f"{finding.code} {finding.object}: {finding.message}")
        self.report({"INFO"}, f"Validation: {rep.status.upper()} ({rep.total_triangles} tris)")
        return {"FINISHED"} if rep.status != validator.FAIL else {"CANCELLED"}


class UNREAL_OT_export(bpy.types.Operator):
    bl_idname = "unreal.export"
    bl_label = "Validate + Export GLB + Manifest"

    confirm_saved_source: bpy.props.BoolProperty(
        name="Confirm saved source",
        description=(
            "Headless-only assertion that the current scene was saved to the active .blend "
            "and has not changed since saving"
        ),
        default=False,
        options={"HIDDEN"},
    )

    def execute(self, context):
        if not bpy.data.filepath:
            self.report({"ERROR"}, "Save the .blend first; its hash is required in the manifest")
            return {"CANCELLED"}
        if bpy.data.is_dirty and not (bpy.app.background and self.confirm_saved_source):
            self.report({"ERROR"}, "Unsaved scene changes detected. Save the .blend before exporting")
            return {"CANCELLED"}

        try:
            prefs, scene = _prefs(context), context.scene
            asset_name = (scene.unreal_asset_name or "").strip()
            if not ASSET_NAME_RE.fullmatch(asset_name):
                raise ValueError("Asset name must use letters/digits separated by single underscores")
            rep = _run_validation(context)
            if rep.status == validator.FAIL:
                self.report({"ERROR"}, "Validation failed; export refused. Run Validate for details")
                return {"CANCELLED"}

            project_dir = os.path.dirname(os.path.realpath(bpy.data.filepath))
            out_dir = _safe_output_dir(project_dir, prefs.output_subdir)
            os.makedirs(out_dir, exist_ok=True)
            glb_path = os.path.join(out_dir, f"{asset_name}.glb")

            if not hasattr(bpy.ops, "export_scene") or not hasattr(bpy.ops.export_scene, "gltf"):
                raise RuntimeError("Blender glTF exporter is unavailable; enable the glTF 2.0 exporter")

            export_objects = _targets(context)
            if not export_objects:
                raise ValueError("No exportable mesh, armature, or empty objects found")

            view_layer = context.view_layer
            previous_selection = list(context.selected_objects)
            previous_active = view_layer.objects.active
            try:
                bpy.ops.object.select_all(action="DESELECT")
                for obj in export_objects:
                    obj.select_set(True)
                view_layer.objects.active = next((o for o in export_objects if o.type == "MESH"),
                                                 export_objects[0])
                result = bpy.ops.export_scene.gltf(filepath=glb_path, **presets.PRESET)
                if "FINISHED" not in result or not os.path.isfile(glb_path):
                    raise RuntimeError(f"GLB export did not finish successfully: {result}")
            finally:
                bpy.ops.object.select_all(action="DESELECT")
                for obj in previous_selection:
                    if obj.name in view_layer.objects:
                        obj.select_set(True)
                if previous_active and previous_active.name in view_layer.objects:
                    view_layer.objects.active = previous_active

            processing_result = None
            if prefs.gltf_transform_path and not prefs.safe_mode:
                processing_result = processing.run_tool(
                    prefs.gltf_transform_path, ["validate", glb_path])
                if processing_result["timed_out"]:
                    raise RuntimeError("glTF-Transform validation timed out; see console output")
                if processing_result["exit_code"] != 0:
                    raise RuntimeError(
                        "glTF-Transform validation failed with exit code "
                        f"{processing_result['exit_code']}: {processing_result['stderr']}")
            elif prefs.gltf_transform_path:
                processing_result = {"skipped": "MCP-safe mode is enabled"}

            manifest = mf.build_manifest(
                asset_name=asset_name,
                asset_class=scene.unreal_asset_class,
                blend_path=bpy.data.filepath,
                glb_path=glb_path,
                blender_version=".".join(map(str, bpy.app.version)),
                addon_version=ADDON_VERSION,
                spec_version=spec.SPEC_VERSION,
                preset_name=presets.PRESET_NAME,
                preset=presets.PRESET,
                report=rep.to_dict(),
                author=scene.unreal_author,
                license_id=scene.unreal_license,
                processing=processing_result,
            )
            mf.write_manifest(manifest, os.path.join(out_dir, f"{asset_name}.manifest.json"))
        except Exception as exc:
            self.report({"ERROR"}, f"Export failed: {exc}")
            return {"CANCELLED"}

        self.report({"INFO"}, f"Exported {glb_path}")
        return {"FINISHED"}


class UNREAL_PT_panel(bpy.types.Panel):
    bl_label = "Unrealistic"
    bl_idname = "UNREAL_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Unrealistic"

    def draw(self, context):
        scene = context.scene
        column = self.layout.column()
        for prop in ("unreal_asset_name", "unreal_asset_class", "unreal_author", "unreal_license"):
            column.prop(scene, prop)
        column.operator("unreal.validate")
        column.operator("unreal.export")


CLASSES = (UNREAL_OT_validate, UNREAL_OT_export, UNREAL_PT_panel)
