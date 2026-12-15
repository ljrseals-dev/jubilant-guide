"""asset.manifest.json builder. Deterministic output; timestamp honours SOURCE_DATE_EPOCH."""
import datetime
import hashlib
import json
import os
from typing import Optional

MANIFEST_SCHEMA = 1


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def timestamp() -> str:
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    t = (datetime.datetime.fromtimestamp(int(epoch), datetime.timezone.utc) if epoch
         else datetime.datetime.now(datetime.timezone.utc))
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def build_manifest(*, asset_name, asset_class, blend_path, glb_path, blender_version,
                   addon_version, spec_version, preset_name, preset, report,
                   author, license_id, processing: Optional[dict] = None) -> dict:
    return {
        "schema": MANIFEST_SCHEMA,
        "asset": asset_name,
        "asset_class": asset_class,
        "source": {"file": os.path.basename(blend_path), "sha256": sha256_file(blend_path)},
        "output": {"file": os.path.basename(glb_path), "sha256": sha256_file(glb_path)},
        "tools": {"blender": blender_version, "addon": addon_version, "spec": spec_version},
        "export": {"preset": preset_name, "settings": preset},
        "validation": report,
        "processing": processing,
        "author": author,
        "license": license_id,
        "timestamp": timestamp(),
    }


def write_manifest(manifest: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
