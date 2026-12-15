"""Run an external tool (e.g. glTF-Transform CLI) safely: absolute path, argv list, no shell."""
import os
import subprocess
from typing import List

MAX_CAPTURE = 20_000


def run_tool(executable: str, args: List[str], timeout: int = 120) -> dict:
    if not executable or not os.path.isabs(executable):
        raise ValueError("executable must be an absolute path")
    if not os.path.isfile(executable) or not os.access(executable, os.X_OK):
        raise ValueError(f"not an executable file: {executable}")
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise TypeError("args must be a list of str")
    argv = [executable, *args]
    try:
        p = subprocess.run(argv, shell=False, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"argv": argv, "exit_code": None, "timed_out": True, "stdout": "", "stderr": ""}
    return {"argv": argv, "exit_code": p.returncode, "timed_out": False,
            "stdout": p.stdout[-MAX_CAPTURE:], "stderr": p.stderr[-MAX_CAPTURE:]}
