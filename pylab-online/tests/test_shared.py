"""Pastikan salinan modul bersama sama dengan ../pylab dan tabel pesan error browser sama dengan grader.
    python tests/test_shared.py
"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(HERE), "pylab")
fail = 0
for f in ("grader.py", "sandbox.py", "exams.py"):
    a = open(os.path.join(SRC, f), "rb").read()
    b = open(os.path.join(HERE, "api", "_lib", "shared", f), "rb").read()
    same = a == b
    fail += not same
    print(("  ok  " if same else "  BEDA ") + f + ("" if same else "  -> jalankan: python tools/sync_shared.py"))

sys.path.insert(0, os.path.join(HERE, "api", "_lib", "shared"))
sys.path.insert(0, os.path.join(HERE, "public", "py"))
import grader  # noqa: E402
import runner  # noqa: E402

same = [tuple(x) for x in grader.ERROR_HINTS] == [tuple(x) for x in runner.ERROR_HINTS]
fail += not same
print(("  ok  " if same else "  BEDA ") + "ERROR_HINTS grader == runner.py")
sys.exit(1 if fail else 0)
