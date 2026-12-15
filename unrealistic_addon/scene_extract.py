"""bpy -> ObjectInfo extraction. Requires Blender; not unit-testable outside it."""
import os

import bpy
import bmesh

from .core.validator import ObjectInfo


def _texture_info(obj):
    missing, max_px = [], 0
    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type != "TEX_IMAGE" or node.image is None:
                continue
            img = node.image
            if not img.packed_file and img.source == "FILE":
                p = bpy.path.abspath(img.filepath)
                if not os.path.isfile(p):
                    missing.append(img.filepath or img.name)
            max_px = max(max_px, *img.size) if img.size[0] else max_px
    return missing, max_px


def extract(objects):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    infos = []
    for obj in objects:
        if obj.type == "MESH":
            ev = obj.evaluated_get(depsgraph)
            mesh = ev.to_mesh()
            try:
                mesh.calc_loop_triangles()
                bm = bmesh.new()
                bm.from_mesh(mesh)
                nonman = sum(1 for e in bm.edges if not e.is_manifold)
                bm.free()
                missing, px = _texture_info(obj)
                infl = max((len([g for g in v.groups if g.weight > 0]) for v in mesh.vertices), default=0)
                infos.append(ObjectInfo(
                    name=obj.name, kind="MESH", scale=tuple(obj.scale),
                    rotation_euler=tuple(obj.rotation_euler),
                    triangle_count=len(mesh.loop_triangles),
                    ngon_count=sum(1 for p in mesh.polygons if len(p.vertices) > 4),
                    has_uv=len(mesh.uv_layers) > 0,
                    material_count=len([s for s in obj.material_slots if s.material]),
                    non_manifold_edges=nonman, max_influences=infl,
                    missing_textures=missing, max_texture_px=px))
            finally:
                ev.to_mesh_clear()
        elif obj.type == "ARMATURE":
            infos.append(ObjectInfo(name=obj.name, kind="ARMATURE", scale=tuple(obj.scale),
                                    rotation_euler=tuple(obj.rotation_euler),
                                    bone_count=len(obj.data.bones)))
        elif obj.type == "EMPTY":
            infos.append(ObjectInfo(name=obj.name, kind="EMPTY"))
    return infos
