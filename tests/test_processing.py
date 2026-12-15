import os
import stat
import sys
import tempfile
import unittest

from unrealistic_addon.core import processing


class ProcessingTests(unittest.TestCase):
    def test_rejects_relative(self):
        with self.assertRaises(ValueError):
            processing.run_tool("gltf-transform", [])

    def test_rejects_string_args(self):
        with self.assertRaises(TypeError):
            processing.run_tool(sys.executable, "-c print(1)")

    def test_no_shell_interpretation(self):
        r = processing.run_tool(sys.executable, ["-c", "import sys;print(sys.argv[1])", "a; echo INJECTED"])
        self.assertEqual(r["exit_code"], 0)
        self.assertEqual(r["stdout"].strip(), "a; echo INJECTED")

    def test_captures_exit_code(self):
        r = processing.run_tool(sys.executable, ["-c", "import sys;sys.exit(3)"])
        self.assertEqual(r["exit_code"], 3)

    def test_timeout(self):
        r = processing.run_tool(sys.executable, ["-c", "import time;time.sleep(5)"], timeout=1)
        self.assertTrue(r["timed_out"])


if __name__ == "__main__":
    unittest.main()
