"""Pelaksana program siswa di dalam Pyodide (dijalankan oleh worker.js).

run(code) -> JSON string {ok, error:{type,msg,line}|null, hint}
Pesan kesalahan memakai format yang sama dengan versi jaringan lokal (sandbox.py + grader.explain_error).
Tabel ERROR_HINTS harus sama dengan grader.ERROR_HINTS (dicek oleh tests/test_shared.py).
"""
import builtins
import json
import linecache
import re
import sys
import traceback

ERROR_HINTS = [
    ("NameError", r"name '(.+?)' is not defined",
     "Nama '{0}' belum dibuat atau salah ketik. Periksa ejaan dan huruf besar-kecil, dan pastikan variabel diisi sebelum dipakai."),
    ("ValueError", r"invalid literal for int\(\) with base 10: '(.*)'",
     "int() hanya bisa mengubah teks angka bulat. Masukan '{0}' bukan angka bulat — ketik angka tanpa titik, koma, atau 'Rp'."),
    ("ValueError", r"could not convert string to float: '(.*)'",
     "float() tidak bisa mengubah '{0}' menjadi angka. Ketik angka saja, tanpa 'Rp' atau titik ribuan."),
    ("TypeError", r'can only concatenate str \(not "(\w+)"\) to str',
     "Teks (str) tidak bisa digabung dengan {0} memakai +. Pisahkan dengan koma di print(), atau ubah angkanya dengan str()."),
    ("TypeError", r"unsupported operand type\(s\) for ([^:]+): '(\w+)' and '(\w+)'",
     "Operator {0} tidak bisa dipakai antara {1} dan {2}. Kemungkinan input belum dikonversi dengan int() atau float()."),
    ("TypeError", r"can't multiply sequence by non-int of type '(\w+)'",
     "Teks dikalikan dengan {0}. Pastikan nilai input sudah dikonversi dengan int() atau float()."),
    ("ZeroDivisionError", r".*", "Terjadi pembagian dengan nol. Periksa nilai pembagi (mis. jumlah peserta)."),
    ("IndentationError", r".*", "Spasi/indentasi di awal baris tidak tepat. Pastikan baris yang setara sejajar di kolom yang sama."),
    ("TabError", r".*", "Campuran Tab dan spasi pada indentasi. Gunakan spasi saja."),
    ("SyntaxError", r"unterminated string literal.*", "Tanda kutip pembuka belum ditutup. Pastikan setiap teks diapit \"...\" atau '...'."),
    ("SyntaxError", r"'\(' was never closed", "Ada tanda kurung '(' yang belum ditutup."),
    ("SyntaxError", r"invalid syntax\. Perhaps you forgot a comma\?", "Sepertinya ada koma yang terlupa di antara nilai, mis. di dalam print()."),
    ("SyntaxError", r".*", "Penulisan kode tidak sesuai aturan Python. Periksa tanda kurung, tanda kutip, titik dua, atau koma di sekitar baris tersebut."),
    ("EOFError", r".*", "Program meminta input, tetapi tidak ada data yang masuk."),
    ("RecursionError", r".*", "Pemanggilan berulang terlalu dalam."),
    ("MemoryError", r".*", "Program memakai memori terlalu besar."),
    ("PermissionError", r"\[Dibatasi\].*", "Fitur ini dibatasi demi keamanan PyLab."),
    ("AttributeError", r"'(\w+)' object has no attribute '(\w+)'", "Tipe {0} tidak memiliki '{1}'. Periksa ejaan atau tipe datanya."),
]


def explain_error(err):
    if not err:
        return ""
    et, msg = err.get("type", ""), err.get("msg", "") or ""
    for t, pat, tmpl in ERROR_HINTS:
        if et == t:
            m = re.search(pat, msg)
            if m:
                try:
                    return tmpl.format(*m.groups())
                except Exception:
                    return tmpl
    return ""


def _format_exc(e):
    te = traceback.TracebackException.from_exception(e)
    frames = [f for f in te.stack if f.filename == "main.py"]
    te.stack = traceback.StackSummary.from_list(frames)
    text = "".join(te.format())
    if not frames:
        text = text.replace("Traceback (most recent call last):\n", "")
    line = None
    if isinstance(e, SyntaxError):
        line = e.lineno
    elif frames:
        line = frames[-1].lineno
    msg = str(e)
    if isinstance(e, SyntaxError):
        msg = e.msg
    return text, {"type": type(e).__name__, "msg": msg[:500], "line": line}


def run(code):
    linecache.cache["main.py"] = (len(code), None, code.splitlines(True), "main.py")
    g = {"__name__": "__main__", "__builtins__": builtins, "__file__": "main.py"}
    status = {"ok": False, "error": None, "hint": ""}
    try:
        exec(compile(code, "main.py", "exec"), g)
        status["ok"] = True
    except SystemExit:
        status["ok"] = True
    except KeyboardInterrupt:
        status["error"] = {"type": "Dihentikan", "msg": "Dihentikan", "line": None}
    except BaseException as e:  # noqa: BLE001
        text, info = _format_exc(e)
        status["error"] = info
        status["hint"] = explain_error(info)
        try:
            sys.stderr.write(text)
        except Exception:
            pass
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass
    return json.dumps(status, ensure_ascii=False)
