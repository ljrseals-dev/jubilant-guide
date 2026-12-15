import bpy


class UnrealPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    safe_mode: bpy.props.BoolProperty(
        name="MCP-safe mode", default=True,
        description="Disable external programs and restrict output to the .blend folder. "
                    "This is a global toggle; it cannot tell local from remote callers")
    gltf_transform_path: bpy.props.StringProperty(
        name="glTF-Transform executable", subtype="FILE_PATH", default="",
        description="Absolute path to the gltf-transform CLI (optional)")
    output_subdir: bpy.props.StringProperty(name="Output subfolder", default="assets/source")

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "safe_mode")
        col.prop(self, "gltf_transform_path")
        col.prop(self, "output_subdir")
