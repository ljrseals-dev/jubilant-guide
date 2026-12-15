bl_info = {  # legacy-install fallback; Blender 4.2+ reads blender_manifest.toml
    "name": "Unrealistic Add-on",
    "author": "Lewis James Seals Jr.",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Unrealistic",
    "description": "Validate, export and manifest assets for Unrealistic Engine",
    "category": "Import-Export",
}

try:
    import bpy
except ImportError:  # allows importing .core in plain Python for tests
    bpy = None

if bpy:
    from . import operators, preferences

    _CLASSES = (preferences.UnrealPreferences, *operators.CLASSES)

    def register():
        S = bpy.types.Scene
        S.unreal_asset_name = bpy.props.StringProperty(name="Asset name", default="Asset")
        S.unreal_asset_class = bpy.props.EnumProperty(
            name="Class", items=[(k, k.title(), "") for k in ("prop", "character", "environment")])
        S.unreal_author = bpy.props.StringProperty(name="Author")
        S.unreal_license = bpy.props.StringProperty(name="License", default="UNSPECIFIED")
        for c in _CLASSES:
            bpy.utils.register_class(c)

    def unregister():
        for c in reversed(_CLASSES):
            bpy.utils.unregister_class(c)
        S = bpy.types.Scene
        for p in ("unreal_asset_name", "unreal_asset_class", "unreal_author", "unreal_license"):
            delattr(S, p)
