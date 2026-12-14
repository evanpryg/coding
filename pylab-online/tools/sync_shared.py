"""Salin modul penilai bersama dari versi jaringan lokal (../pylab) ke api/_lib/shared.

Jalankan setiap kali pylab/grader.py, pylab/sandbox.py, atau pylab/exams.py berubah:
    python tools/sync_shared.py
(tests/test_shared.py gagal bila salinan tidak sama.)
"""
import os
import shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(HERE), "pylab")
DST = os.path.join(HERE, "api", "_lib", "shared")
FILES = ["grader.py", "sandbox.py", "exams.py"]

os.makedirs(DST, exist_ok=True)
for f in FILES:
    shutil.copyfile(os.path.join(SRC, f), os.path.join(DST, f))
    print("disalin", f)
