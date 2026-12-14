"""Pelaksana kode siswa di proses terpisah dengan pembatasan (audit hook).

Dipanggil server:  python -I -u sandbox.py <run|grade> <folder_kerja>

- run   : menjalankan main.py secara interaktif (stdin/stdout lewat pipa).
- grade : menjalankan main.py dengan input otomatis (data uji dari grade.json)
          lalu menulis laporan ke __report__.json.

Pembatasan: tidak boleh membuat proses, membuka jaringan, memuat ctypes,
membuka GUI, atau menulis berkas di luar folder kerja. Membaca berkas hanya
diizinkan di folder instalasi Python dan folder kerja.
Fungsi match_field juga dipakai grader (diimpor sebagai modul biasa).
"""
import builtins
import io
import json
import linecache  # noqa: F401  (dimuat sebelum pembatasan aktif)
import os
import sys
import traceback

# ---------------------------------------------------------------------------
# Pencocokan input -> komponen data uji (dipakai juga oleh grader.py)
# ---------------------------------------------------------------------------
FIELD_ORDER = ["nama", "peserta", "konsumsi", "dekorasi", "perlengkapan", "dokumentasi", "transportasi", "dana"]
FIELD_KEYWORDS = [
    ("konsumsi", ("konsumsi", "makan", "snack", "katering", "catering", "konsum")),
    ("dekorasi", ("dekor", "hias")),
    ("perlengkapan", ("perlengkap", "peralatan", "alat", "lengkap")),
    ("dokumentasi", ("dokumen", "foto", "dokum")),
    ("transportasi", ("transport", "angkut", "kendaraan", "trans")),
    ("dana", ("dana", "anggaran", "tersedia", "budget", "saldo", "modal", "uang", "kas")),
    ("peserta", ("peserta", "orang", "jumlah", "partisipan", "undangan", "jml")),
    ("nama", ("nama", "kegiatan", "acara", "event", "judul")),
]


def match_field(text, used):
    t = (text or "").lower()
    for field, kws in FIELD_KEYWORDS:
        if field in used:
            continue
        if any(k in t for k in kws):
            return field
    for f in FIELD_ORDER:
        if f not in used:
            return f
    return None


# ---------------------------------------------------------------------------
# Pembatasan
# ---------------------------------------------------------------------------
BLOCKED_EVENTS = frozenset({
    "subprocess.Popen", "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.startfile",
    "os.kill", "os.killpg", "os.fork", "os.forkpty", "os.putenv", "os.unsetenv", "os.add_dll_directory",
    "os.chmod", "os.chown", "os.link", "os.symlink", "os.truncate", "os.utime", "os.chflags",
    "_winapi.CreateProcess", "_winapi.CreateFile", "_winapi.CreateNamedPipe", "_winapi.OpenProcess",
    "ctypes.dlopen", "ctypes.dlsym", "ctypes.dlsym/handle", "ctypes.cdata", "ctypes.call_function",
    "ctypes.addressof", "ctypes.string_at", "ctypes.wstring_at",
    "socket.__new__", "socket.connect", "socket.bind", "socket.sendto", "socket.sendmsg", "socket.getaddrinfo",
    "winreg.ConnectRegistry", "winreg.CreateKey", "winreg.OpenKey", "winreg.DeleteKey", "winreg.SetValue",
    "winreg.DeleteValue", "winreg.LoadKey", "winreg.SaveKey",
    "gc.get_objects", "gc.get_referrers", "gc.get_referents", "sys._current_frames", "sys._current_exceptions",
    "sys.settrace", "sys.setprofile", "sys.remote_exec", "cpython.remote_debugger_script",
    "code.__new__", "builtins.breakpoint", "webbrowser.open", "msvcrt.open_osfhandle", "msvcrt.get_osfhandle",
    "mmap.__new__", "pty.spawn", "resource.setrlimit", "signal.pthread_kill", "fcntl.ioctl",
})
BLOCKED_MODULES = ("ctypes", "_ctypes", "_winapi", "multiprocessing", "_multiprocessing", "winreg", "_overlapped",
                   "_posixsubprocess", "subprocess", "tkinter", "_tkinter", "turtle", "turtledemo", "idlelib",
                   "winsound", "msvcrt", "webbrowser", "pdb")
WRITE_EVENTS = frozenset({"os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.chdir",
                          "shutil.rmtree", "shutil.move", "shutil.copyfile", "shutil.copytree", "shutil.chown",
                          "shutil.copymode", "shutil.copystat", "shutil.make_archive", "shutil.unpack_archive"})
LIST_EVENTS = frozenset({"os.listdir", "os.scandir", "os.walk", "glob.glob", "glob.glob/2"})


def install_guard(work):
    _os = os
    _p = os.path
    sep = os.sep
    _isinstance, _str, _bytes, _int, _any, _tuple = isinstance, str, bytes, int, any, tuple
    _fspath = os.fspath

    def norm(x):
        try:
            if _isinstance(x, _int):
                return None
            if _isinstance(x, _bytes):
                x = x.decode("utf-8", "replace")
            x = _fspath(x)
            if _isinstance(x, _bytes):
                x = x.decode("utf-8", "replace")
            return _p.normcase(_p.abspath(x))
        except Exception:
            return "<invalid>"

    work_n = norm(work)
    roots = set()
    for r in (sys.prefix, sys.base_prefix, sys.exec_prefix, getattr(sys, "base_exec_prefix", ""),
              _p.dirname(os.__file__)):
        if r:
            roots.add(norm(r))
    read_roots = _tuple(sorted(roots)) + (work_n,)
    write_roots = (work_n,)

    def under(path, rts):
        if path is None:
            return True
        return _any(path == r or path.startswith(r.rstrip(sep) + sep) for r in rts)

    state = [False]

    def deny(msg):
        raise PermissionError("[Dibatasi] " + msg)

    def hook(event, args):
        if state[0]:
            return
        state[0] = True
        try:
            if event in BLOCKED_EVENTS:
                deny("Fitur '%s' tidak diizinkan di PyLab." % event)
            if event == "import":
                name = args[0] if args else ""
                if _isinstance(name, _str):
                    for m in BLOCKED_MODULES:
                        if name == m or name.startswith(m + "."):
                            deny("Modul '%s' tidak diizinkan di PyLab." % name)
                return
            if event == "open":
                path, mode, flags = (_tuple(args) + (None, None, None))[:3]
                if _isinstance(path, _int):
                    return
                n = norm(path)
                writing = False
                if _isinstance(mode, _str):
                    writing = _any(c in mode for c in "wax+")
                if _isinstance(flags, _int) and flags & (_os.O_WRONLY | _os.O_RDWR | _os.O_CREAT | _os.O_APPEND | _os.O_TRUNC):
                    writing = True
                if writing:
                    if not under(n, write_roots):
                        deny("Menulis berkas hanya boleh di folder kerja program.")
                elif not under(n, read_roots):
                    deny("Berkas '%s' tidak dapat dibuka dari PyLab." % (path,))
                return
            if event in WRITE_EVENTS:
                for a in args[:2]:
                    if _isinstance(a, (_str, _bytes)) or hasattr(a, "__fspath__"):
                        if not under(norm(a), write_roots):
                            deny("Operasi berkas di luar folder kerja tidak diizinkan.")
                return
            if event in LIST_EVENTS:
                a = args[0] if args else None
                if a is None or a == "":
                    return
                if not under(norm(a), read_roots):
                    deny("Folder tersebut tidak dapat dibaca dari PyLab.")
                return
            if event == "object.__setattr__" and len(args) >= 2 and args[1] in ("__code__", "__globals__"):
                deny("Mengubah kode fungsi tidak diizinkan.")
        finally:
            state[0] = False

    sys.addaudithook(hook)


# ---------------------------------------------------------------------------
# Penjalan
# ---------------------------------------------------------------------------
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


def main():
    mode, work = sys.argv[1], sys.argv[2]
    os.chdir(work)
    with open("main.py", encoding="utf-8") as f:
        src = f.read()
    cfg = {}
    if mode == "grade":
        with open("grade.json", encoding="utf-8") as f:
            cfg = json.load(f)
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace", write_through=True, newline="\n")
        except Exception:
            pass
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    _dumps = json.dumps
    _open = open
    real_stderr = sys.stderr
    segments, inputs = [], []
    limit = [200000]

    if mode == "grade":
        values = cfg.get("values", {})
        hints = cfg.get("hints", {})
        used = set()

        class Recorder(io.TextIOBase):
            def writable(self):
                return True

            def write(self, s):
                s = str(s)
                if limit[0] > 0:
                    segments.append(["out", s[:limit[0]]])
                    limit[0] -= len(s)
                return len(s)

            def flush(self):
                pass

        sys.stdout = Recorder()
        _getframe = sys._getframe

        def fake_input(prompt=""):
            prompt = str(prompt)
            try:
                line = _getframe(1).f_lineno
            except Exception:
                line = None
            field = match_field(prompt + " " + hints.get(str(line), ""), used)
            if field:
                used.add(field)
            val = values.get(field, "0") if field else "0"
            inputs.append({"prompt": prompt[:200], "value": val, "field": field, "line": line})
            segments.append(["in", prompt[:500], val])
            if len(inputs) > 50:
                raise EOFError("Terlalu banyak input()")
            return val

        builtins.input = fake_input

    status = {"completed": False, "error": None}
    g = {"__name__": "__main__", "__builtins__": builtins, "__file__": "main.py"}
    install_guard(work)
    try:
        code = compile(src, "main.py", "exec")
        exec(code, g)
        status["completed"] = True
    except SystemExit:
        status["completed"] = True
    except KeyboardInterrupt:
        status["error"] = {"type": "KeyboardInterrupt", "msg": "Dihentikan", "line": None}
    except BaseException as e:  # noqa: BLE001
        text, info = _format_exc(e)
        status["error"] = info
        try:
            real_stderr.write(text)
        except Exception:
            pass

    if mode == "grade":
        gl = {}
        for k, v in list(g.items()):
            if k.startswith("__"):
                continue
            if isinstance(v, bool):
                continue
            if isinstance(v, (int, float)):
                gl[k] = v if abs(v) < 1e18 else float(v)
            elif isinstance(v, str):
                gl[k] = v[:200]
        report = {"completed": status["completed"], "error": status["error"], "segments": segments,
                  "inputs": inputs, "globals": gl}
        with _open("__report__.json", "w", encoding="utf-8") as f:
            f.write(_dumps(report, ensure_ascii=False, default=str))
    else:
        with _open("__status__.json", "w", encoding="utf-8") as f:
            f.write(_dumps(status, ensure_ascii=False))
    try:
        sys.stdout.flush()
    except Exception:
        pass


if __name__ == "__main__":
    main()
