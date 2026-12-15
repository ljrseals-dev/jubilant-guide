import os
import tempfile
import unittest

from unrealistic_addon.core import manifest as mf


def make(d):
    b, g = os.path.join(d, "a.blend"), os.path.join(d, "a.glb")
    open(b, "wb").write(b"blend"); open(g, "wb").write(b"glb")
    return b, g


class ManifestTests(unittest.TestCase):
    def build(self, d):
        b, g = make(d)
        return mf.build_manifest(asset_name="A", asset_class="prop", blend_path=b, glb_path=g,
                                 blender_version="4.2.0", addon_version="0.1.0", spec_version="0.1.0",
                                 preset_name="p", preset={"k": 1}, report={"status": "pass"},
                                 author="x", license_id="CC0")

    def test_reproducible(self):
        os.environ["SOURCE_DATE_EPOCH"] = "1700000000"
        with tempfile.TemporaryDirectory() as d:
            m1, m2 = self.build(d), self.build(d)
            p1, p2 = os.path.join(d, "1.json"), os.path.join(d, "2.json")
            mf.write_manifest(m1, p1); mf.write_manifest(m2, p2)
            self.assertEqual(mf.sha256_file(p1), mf.sha256_file(p2))
            self.assertEqual(m1["timestamp"], "2023-11-14T22:13:20Z")

    def test_hash_value(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "f"); open(p, "wb").write(b"abc")
            self.assertEqual(mf.sha256_file(p),
                             "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


if __name__ == "__main__":
    unittest.main()
