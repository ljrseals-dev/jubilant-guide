"""Locked, versioned glTF export presets. Keys map to bpy.ops.export_scene.gltf kwargs.
Verify each key against the target Blender version (see STATUS.md: NOT RUN)."""

PRESET_NAME = "unrealistic-glb-v1"

PRESET = {
    "export_format": "GLB",
    "export_yup": True,
    "export_apply": True,
    "export_texcoords": True,
    "export_normals": True,
    "export_tangents": True,
    "export_materials": "EXPORT",
    "export_cameras": False,
    "export_lights": False,
    "export_skins": True,
    "export_all_influences": False,
    "export_animations": True,
    "export_extras": False,
    "use_selection": True,
}
