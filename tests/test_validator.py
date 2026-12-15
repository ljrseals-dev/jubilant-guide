import unittest

from unrealistic_addon.core.spec import limits_for
from unrealistic_addon.core.validator import ObjectInfo, validate, FAIL, WARN, PASS

L = limits_for("prop")


def good(**kw):
    d = dict(name="Crate", kind="MESH", triangle_count=500, material_count=1, has_uv=True)
    d.update(kw)
    return ObjectInfo(**d)


def codes(rep):
    return {f.code for f in rep.findings}


class ValidatorTests(unittest.TestCase):
    def test_known_good(self):
        rep = validate([good(), good(name="Crate_LOD1", triangle_count=100),
                        good(name="Crate_COL", has_uv=False, material_count=0)], L)
        self.assertEqual(rep.status, PASS)
        self.assertEqual(rep.total_triangles, 500)  # LOD1 not counted

    def test_known_bad(self):
        rep = validate([good(name="bad name.001", scale=(2, 1, 1), ngon_count=3, has_uv=False,
                             max_influences=6, missing_textures=["a.png"], max_texture_px=8192)], L)
        self.assertEqual(rep.status, FAIL)
        self.assertTrue({"NAME", "SCALE_NOT_APPLIED", "NGON", "NO_UV", "INFLUENCES",
                         "MISSING_TEXTURE", "TEXTURE_SIZE"} <= codes(rep))

    def test_budget(self):
        self.assertIn("TRIANGLE_BUDGET", codes(validate([good(triangle_count=10_001)], L)))

    def test_non_manifold_warns(self):
        rep = validate([good(non_manifold_edges=2)], L)
        self.assertEqual(rep.status, WARN)

    def test_empty(self):
        self.assertEqual(validate([], L).status, FAIL)

    def test_bones(self):
        rep = validate([good(), ObjectInfo(name="Rig", kind="ARMATURE", bone_count=999)], L)
        self.assertIn("BONES", codes(rep))

    def test_unknown_class(self):
        with self.assertRaises(ValueError):
            limits_for("spaceship")


if __name__ == "__main__":
    unittest.main()
