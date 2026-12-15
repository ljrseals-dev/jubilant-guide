bl_info = {  # Legacy-install fallback; Blender 4.2+ uses blender_manifest.toml.
    "name": "Unrealistic Blender Add-on",
    "author": "Lewis James Seals Jr.",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Unrealistic",
    "description": "Validate, export and manifest assets for Unrealistic Engine",
    "category": "Import-Export",
}

try:
    import bpy
except ImportError:  # Allows the pure-Python core to be imported by unit tests.
    bpy = None

if bpy:
    from . import operators, preferences

    _CLASSES = (preferences.UnrealPreferences, *operators.CLASSES)
    _SCENE_PROPERTIES = {
        "unreal_asset_name": lambda: bpy.props.StringProperty(name="Asset name", default="Asset"),
        "unreal_asset_class": lambda: bpy.props.EnumProperty(
            name="Class",
            items=[
                ("prop", "Prop", ""),
                ("character", "Character", ""),
                ("environment", "Environment", ""),
            ],
        ),
        "unreal_author": lambda: bpy.props.StringProperty(name="Author"),
        "unreal_license": lambda: bpy.props.StringProperty(name="License", default="UNSPECIFIED"),
    }

    def register():
        for cls in _CLASSES:
            bpy.utils.register_class(cls)
        for name, factory in _SCENE_PROPERTIES.items():
            if not hasattr(bpy.types.Scene, name):
                setattr(bpy.types.Scene, name, factory())

    def unregister():
        for name in _SCENE_PROPERTIES:
            if hasattr(bpy.types.Scene, name):
                delattr(bpy.types.Scene, name)
        for cls in reversed(_CLASSES):
            try:
                bpy.utils.unregister_class(cls)
            except RuntimeError:
                # Safe during interrupted registration/reload in development.
                pass
