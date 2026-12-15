"""Scene validator core. Operates on plain ObjectInfo records extracted from Blender."""
import re
from dataclasses import dataclass, field, asdict
from typing import List, Tuple

from .spec import AssetLimits

NAME_RE = re.compile(r"^[A-Za-z0-9]+(_[A-Za-z0-9]+)*$")
LOD_RE = re.compile(r"_LOD(\d+)$")
COL_SUFFIX = "_COL"

PASS, WARN, FAIL = "pass", "warn", "fail"


@dataclass
class ObjectInfo:
    name: str
    kind: str  # MESH | ARMATURE | EMPTY
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    rotation_euler: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    triangle_count: int = 0
    ngon_count: int = 0
    has_uv: bool = True
    material_count: int = 0
    non_manifold_edges: int = 0
    max_influences: int = 0
    bone_count: int = 0
    missing_textures: List[str] = field(default_factory=list)
    max_texture_px: int = 0


@dataclass
class Finding:
    severity: str  # warn | fail
    code: str
    object: str
    message: str


@dataclass
class Report:
    findings: List[Finding] = field(default_factory=list)
    total_triangles: int = 0

    @property
    def status(self) -> str:
        if any(f.severity == FAIL for f in self.findings):
            return FAIL
        if any(f.severity == WARN for f in self.findings):
            return WARN
        return PASS

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "total_triangles": self.total_triangles,
            "findings": [asdict(f) for f in self.findings],
        }


def _is_col(name: str) -> bool:
    return name.endswith(COL_SUFFIX)


def _lod_index(name: str):
    m = LOD_RE.search(name)
    return int(m.group(1)) if m else None


def validate(objects: List[ObjectInfo], limits: AssetLimits) -> Report:
    rep = Report()
    add = lambda sev, code, obj, msg: rep.findings.append(Finding(sev, code, obj, msg))
    tol = limits.scale_tolerance

    if not objects:
        add(FAIL, "EMPTY_SCENE", "-", "no exportable objects")
        return rep

    for o in objects:
        if not NAME_RE.match(o.name):
            add(FAIL, "NAME", o.name, "use letters/digits joined by single underscores; no spaces or dots")
        if o.kind == "EMPTY":
            continue

        if any(abs(s - 1.0) > tol for s in o.scale):
            add(FAIL, "SCALE_NOT_APPLIED", o.name, f"scale {o.scale} must be applied (1,1,1)")
        if any(abs(r) > tol for r in o.rotation_euler):
            add(FAIL, "ROTATION_NOT_APPLIED", o.name, "rotation must be applied (0,0,0)")

        if o.kind == "ARMATURE":
            if o.bone_count > limits.max_bones:
                add(FAIL, "BONES", o.name, f"{o.bone_count} bones > {limits.max_bones}")
            continue

        # MESH
        if o.ngon_count:
            add(FAIL, "NGON", o.name, f"{o.ngon_count} n-gons (>4 sides)")
        if o.non_manifold_edges and not _is_col(o.name):
            add(WARN, "NON_MANIFOLD", o.name, f"{o.non_manifold_edges} non-manifold edges")
        if o.max_influences > limits.max_influences:
            add(FAIL, "INFLUENCES", o.name, f"{o.max_influences} influences/vertex > {limits.max_influences}")

        if _is_col(o.name):
            continue  # collision proxies: no UV/material/texture requirements

        if not o.has_uv:
            add(FAIL, "NO_UV", o.name, "missing UV map")
        if o.material_count > limits.max_materials:
            add(FAIL, "MATERIALS", o.name, f"{o.material_count} materials > {limits.max_materials}")
        for t in o.missing_textures:
            add(FAIL, "MISSING_TEXTURE", o.name, f"texture not found: {t}")
        if o.max_texture_px > limits.max_texture_px:
            add(FAIL, "TEXTURE_SIZE", o.name, f"{o.max_texture_px}px > {limits.max_texture_px}px")

        lod = _lod_index(o.name)
        if lod is None or lod == 0:
            rep.total_triangles += o.triangle_count

    if rep.total_triangles > limits.max_triangles:
        add(FAIL, "TRIANGLE_BUDGET", "-", f"{rep.total_triangles} tris (LOD0 only) > {limits.max_triangles}")
    return rep
