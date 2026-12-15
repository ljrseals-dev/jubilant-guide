"""Asset limits from docs/ASSET_SPEC.md. Values are starting defaults, not engine-verified budgets."""
from dataclasses import dataclass

SPEC_VERSION = "0.1.0"


@dataclass(frozen=True)
class AssetLimits:
    max_triangles: int
    max_bones: int = 128
    max_influences: int = 4
    max_materials: int = 8
    max_texture_px: int = 4096
    scale_tolerance: float = 1e-4


CLASS_LIMITS = {
    "prop": AssetLimits(max_triangles=10_000, max_materials=4, max_texture_px=2048),
    "character": AssetLimits(max_triangles=50_000, max_materials=8),
    "environment": AssetLimits(max_triangles=100_000, max_materials=16),
}


def limits_for(asset_class: str) -> AssetLimits:
    try:
        return CLASS_LIMITS[asset_class]
    except KeyError:
        raise ValueError(f"unknown asset class {asset_class!r}; expected one of {sorted(CLASS_LIMITS)}")
