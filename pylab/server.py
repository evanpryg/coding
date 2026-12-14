#!/usr/bin/env python3
"""PyLab — compiler Python + ujian praktik untuk jaringan lokal sekolah.

Jalankan:   python server.py            (port 8000)
            python server.py --port 9000

Tanpa dependensi tambahan (openpyxl opsional untuk ekspor .xlsx).
"""
import argparse
import codecs
import csv
import datetime as dt
import difflib
import hashlib
import io
import json
import mimetypes
import os
import re
import secrets
import shutil
import socket
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP)
import exams  # noqa: E402
import grader  # noqa: E402

STATIC = os.path.join(APP, "static")
DATA = os.path.join(APP, "data")
SANDBOX = os.path.join(APP, "sandbox.py")
RUNS_DIR = os.path.join(tempfile.gettempdir(), "pylab_runs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(RUNS_DIR, exist_ok=True)

MAX_ACTIVE_RUNS = 60
MAX_RUNS_PER_CLIENT = 2
CPU_LIMIT_SEC = 10          # waktu CPU per program (menunggu input tidak dihitung)
IDLE_LIMIT_SEC = 300        # tanpa keluaran/masukan selama 5 menit -> dihentikan
WALL_LIMIT_SEC = 900        # batas mutlak 15 menit
OUTPUT_LIMIT = 256 * 1024   # karakter keluaran maksimum per program
MEMORY_LIMIT = 256 * 1024 * 1024
PY_VERSION = "%d.%d.%d" % sys.version_info[:3]


def now():
    return time.time()


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ---------------------------------------------------------------------------
# Windows Job Object: batas memori, CPU, dan semua anak ikut mati saat server mati
# ---------------------------------------------------------------------------
class JobLimiter:
    def __init__(self):
        self.job = None
        if os.name != "nt":
            return
        try:
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32", use_last_error=True)

            class IO_COUNTERS(ctypes.Structure):
                _fields_ = [(n, ctypes.c_ulonglong) for n in (
                    "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                    "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

            class BASIC(ctypes.Structure):
                _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                            ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                            ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                            ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                            ("SchedulingClass", wintypes.DWORD)]

            class EXT(ctypes.Structure):
                _fields_ = [("BasicLimitInformation", BASIC), ("IoInfo", IO_COUNTERS),
                            ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                            ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

            k32.CreateJobObjectW.restype = wintypes.HANDLE
            k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
            k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
            k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
            job = k32.CreateJobObjectW(None, None)
            if not job:
                return
            info = EXT()
            # 0x2 PROCESS_TIME, 0x100 PROCESS_MEMORY, 0x2000 KILL_ON_JOB_CLOSE, 0x400 DIE_ON_UNHANDLED_EXCEPTION
            info.BasicLimitInformation.LimitFlags = 0x2 | 0x100 | 0x2000 | 0x400
            info.BasicLimitInformation.PerProcessUserTimeLimit = CPU_LIMIT_SEC * 10_000_000
            info.ProcessMemoryLimit = MEMORY_LIMIT
            if not k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
                return
            self.k32, self.job = k32, job
        except Exception as e:  # noqa: BLE001
            log("Job object tidak aktif:", e)

    def assign(self, proc):
        if self.job:
            try:
                self.k32.AssignProcessToJobObject(self.job, int(proc._handle))
            except Exception:
                pass


JOB = JobLimiter()


def popen_sandbox(mode, work, **kw):
    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
    preexec = None
    if os.name != "nt":
        def preexec():  # noqa: F811
            import resource
            resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT_SEC, CPU_LIMIT_SEC + 1))
            resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT * 2, MEMORY_LIMIT * 2))
    p = subprocess.Popen([sys.executable, "-I", "-u", SANDBOX, mode, work], cwd=work, creationflags=flags,
                         preexec_fn=preexec, **kw)
    JOB.assign(p)
    return p


# ---------------------------------------------------------------------------
# Eksekusi interaktif
# ---------------------------------------------------------------------------
class Run:
    def __init__(self, code, mode, client, exam_id=None):
        self.id = secrets.token_urlsafe(9)
        self.mode = mode
        self.exam_id = exam_id
        self.client = client
        self.code_hash = hashlib.sha1(code.encode("utf-8")).hexdigest()
        self.work = tempfile.mkdtemp(prefix="run_", dir=RUNS_DIR)
        with open(os.path.join(self.work, "main.py"), "w", encoding="utf-8") as f:
            f.write(code)
        self.events = []
        self.cond = threading.Condition()
        self.started = self.last = now()
        self.ended = None
        self.out_chars = 0
        self.done = False
        self.status = None
        self.inputs = []
        self.stdout_text = []
        self.kill_reason = None
        self.proc = popen_sandbox("run", self.work, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
        self.readers = [threading.Thread(target=self._reader, args=(self.proc.stdout, "out"), daemon=True),
                        threading.Thread(target=self._reader, args=(self.proc.stderr, "err"), daemon=True)]
        for t in self.readers:
            t.start()
        threading.Thread(target=self._waiter, daemon=True).start()

    def push(self, kind, data):
        with self.cond:
            self.events.append({"t": kind, "d": data})
            self.cond.notify_all()

    def _reader(self, stream, kind):
        dec = codecs.getincrementaldecoder("utf-8")("replace")
        fd = stream.fileno()
        while True:
            try:
                chunk = os.read(fd, 4096)
            except OSError:
                break
            if not chunk:
                break
            text = dec.decode(chunk)
            if not text:
                continue
            self.last = now()
            self.out_chars += len(text)
            if kind == "out" and sum(len(t) for t in self.stdout_text) < 60000:
                self.stdout_text.append(text)
            if self.out_chars > OUTPUT_LIMIT:
                if not self.kill_reason:
                    self.kill("Keluaran program terlalu banyak (lebih dari 256 ribu karakter). Kemungkinan ada perulangan tanpa henti.")
                break
            self.push(kind, text)
        tail = dec.decode(b"", final=True)
        if tail:
            self.push(kind, tail)

    def _waiter(self):
        code = self.proc.wait()
        for t in self.readers:
            t.join(timeout=2)
        self.ended = now()
        st = None
        try:
            with open(os.path.join(self.work, "__status__.json"), encoding="utf-8") as f:
                st = json.load(f)
        except Exception:
            pass
        if st is None:
            if self.kill_reason:
                st = {"completed": False, "error": {"type": "Dihentikan", "msg": self.kill_reason, "line": None}}
            elif code in (1816, 0xC0000044, -9, 137, 152) or (os.name != "nt" and code == -24):
                st = {"completed": False, "error": {"type": "TimeLimit", "line": None,
                      "msg": f"Waktu proses habis (lebih dari {CPU_LIMIT_SEC} detik kerja). Kemungkinan ada perulangan tanpa henti."}}
            else:
                st = {"completed": False, "error": {"type": "Crash", "line": None,
                      "msg": f"Program berhenti tidak normal (kode {code})."}}
        self.status = st
        err = st.get("error")
        if err:
            hint = grader.explain_error(err)
            self.push("hint", {"type": err.get("type"), "msg": err.get("msg"), "line": err.get("line"), "hint": hint,
                               "reason": self.kill_reason})
        self.push("exit", {"ok": bool(st.get("completed")) and not err, "secs": round(self.ended - self.started, 2)})
        with self.cond:
            self.done = True
            self.cond.notify_all()
        if self.mode == "exam":
            EVIDENCE.record(self)
        shutil.rmtree(self.work, ignore_errors=True)

    def send_input(self, text):
        if self.done or self.proc.poll() is not None:
            return False
        text = text.replace("\r", "")
        try:
            self.proc.stdin.write((text + "\n").encode("utf-8"))
            self.proc.stdin.flush()
        except OSError:
            return False
        self.inputs.append(text)
        self.last = now()
        self.push("in", text + "\n")
        return True

    def kill(self, reason):
        self.kill_reason = reason
        try:
            self.proc.kill()
        except Exception:
            pass

    def wait_events(self, since, timeout):
        deadline = now() + timeout
        with self.cond:
            while len(self.events) <= since and not self.done:
                rem = deadline - now()
                if rem <= 0:
                    break
                self.cond.wait(rem)
            return self.events[since:], len(self.events)


class RunRegistry:
    def __init__(self):
        self.lock = threading.Lock()
        self.runs = {}
        threading.Thread(target=self._watchdog, daemon=True).start()

    def active(self):
        return [r for r in self.runs.values() if not r.done]

    def start(self, code, mode, client, exam_id=None):
        with self.lock:
            mine = sorted([r for r in self.active() if r.client == client], key=lambda r: r.started)
            while len(mine) >= MAX_RUNS_PER_CLIENT:
                mine.pop(0).kill("Dihentikan karena program baru dijalankan.")
            if len(self.active()) >= MAX_ACTIVE_RUNS:
                return None
            r = Run(code, mode, client, exam_id)
            self.runs[r.id] = r
            return r

    def get(self, rid):
        return self.runs.get(rid)

    def _watchdog(self):
        while True:
            time.sleep(1)
            t = now()
            with self.lock:
                for rid, r in list(self.runs.items()):
                    if not r.done:
                        if t - r.last > IDLE_LIMIT_SEC:
                            r.kill("Program dihentikan karena tidak ada aktivitas selama 5 menit.")
                        elif t - r.started > WALL_LIMIT_SEC:
                            r.kill("Program dihentikan karena berjalan lebih dari 15 menit.")
                    elif r.ended and t - r.ended > 600:
                        del self.runs[rid]


RUNS = RunRegistry()


class EvidenceStore:
    """Ringkasan eksekusi mode ujian (untuk aspek bukti hasil program)."""

    def __init__(self):
        self.lock = threading.Lock()
        self.items = {}

    def record(self, run):
        st = run.status or {}
        with self.lock:
            self.items[run.id] = {"exists": True, "code_hash": run.code_hash, "inputs": list(run.inputs),
                                  "output": "".join(run.stdout_text)[:30000], "completed": st.get("completed"),
                                  "error": st.get("error"), "at": now(), "exam_id": run.exam_id}
            cutoff = now() - 12 * 3600
            for k in [k for k, v in self.items.items() if v["at"] < cutoff]:
                del self.items[k]

    def get(self, rid):
        with self.lock:
            return dict(self.items[rid]) if rid in self.items else None


EVIDENCE = EvidenceStore()


# ---------------------------------------------------------------------------
# Basis data
# ---------------------------------------------------------------------------
class DB:
    def __init__(self, path):
        self.lock = threading.RLock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS submissions(
            id INTEGER PRIMARY KEY AUTOINCREMENT, exam_id TEXT, siswa_id TEXT, nis TEXT, nama TEXT, kelas TEXT,
            code TEXT, explain TEXT, evidence TEXT, result TEXT, override TEXT, note TEXT, score REAL,
            attempts INTEGER DEFAULT 1, token TEXT, ip TEXT, device TEXT, created_at REAL, updated_at REAL,
            UNIQUE(exam_id, siswa_id));
        CREATE TABLE IF NOT EXISTS attempts(
            id INTEGER PRIMARY KEY AUTOINCREMENT, submission_id INTEGER, code TEXT, explain TEXT, score REAL,
            ip TEXT, device TEXT, created_at REAL);
        """)
        self.conn.commit()
        defaults = {"pin": "%06d" % secrets.randbelow(1000000), "exam_open": "1", "show_scores": "1",
                    "allow_resubmit": "1", "kkm": "75", "tingkat": "X,XI,XII", "active_exam": "event-budget"}
        for k, v in defaults.items():
            self.conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES(?, ?)", (k, v))
        self.conn.commit()

    def q(self, sql, args=(), one=False):
        with self.lock:
            cur = self.conn.execute(sql, args)
            rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows

    def x(self, sql, args=()):
        with self.lock:
            cur = self.conn.execute(sql, args)
            self.conn.commit()
            return cur.lastrowid

    def settings(self):
        return {r["key"]: r["value"] for r in self.q("SELECT key, value FROM settings")}

    def set(self, key, value):
        self.x("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               (key, str(value)))


DBI = DB(os.path.join(DATA, "pylab.db"))


def load_siswa():
    p = os.path.join(DATA, "siswa.json")
    if not os.path.exists(p):
        log("PERINGATAN: data/siswa.json belum ada. Jalankan tools/import_siswa.py")
        return []
    with open(p, encoding="utf-8") as f:
        return json.load(f)["siswa"]


SISWA = load_siswa()
SISWA_BY_ID = {s["id"]: s for s in SISWA}


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def class_list(tingkat=None):
    out = {}
    for s in SISWA:
        if tingkat and s["tingkat"] not in tingkat:
            continue
        out.setdefault(s["kelas"], {"kelas": s["kelas"], "tingkat": s["tingkat"], "siswa": []})["siswa"].append(s)
    order = {"X": 0, "XI": 1, "XII": 2}
    return sorted(out.values(), key=lambda c: (order.get(c["tingkat"], 9), natural_key(c["kelas"])))


def predikat(score, kkm):
    if score is None:
        return "-"
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= kkm:
        return "C"
    return "D"


# ---------------------------------------------------------------------------
# Admin auth
# ---------------------------------------------------------------------------
ADMIN_TOKENS = {}
LOGIN_FAILS = {}


def admin_ok(token):
    exp = ADMIN_TOKENS.get(token or "")
    if exp and exp > now():
        ADMIN_TOKENS[token] = now() + 12 * 3600
        return True
    return False


def lan_addresses(port):
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ips.add(s.getsockname()[0])
        s.close()
    except Exception:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except Exception:
        pass
    ips = sorted(i for i in ips if not i.startswith("127."))
    return [f"http://{ip}:{port}" for ip in ips]


# ---------------------------------------------------------------------------
# Penilaian & pengumpulan
# ---------------------------------------------------------------------------
GRADE_SEM = threading.Semaphore(6)


def build_evidence(run_id, code, client_ev):
    code_hash = hashlib.sha1(code.encode("utf-8")).hexdigest()
    ev = EVIDENCE.get(run_id) if run_id else None
    if ev:
        ev["same_code"] = ev["code_hash"] == code_hash
        ev["verified"] = True
        return ev
    if client_ev and isinstance(client_ev, dict) and client_ev.get("inputs") is not None:
        return {"exists": True, "verified": False, "inputs": [str(x)[:200] for x in client_ev.get("inputs", [])][:40],
                "output": str(client_ev.get("output", ""))[:30000], "completed": bool(client_ev.get("completed")),
                "error": client_ev.get("error"), "same_code": client_ev.get("code_hash") == code_hash}
    return {"exists": False}


def run_grade(exam, code, explain, evidence):
    with GRADE_SEM:
        return exam["grade"](code, explain, evidence, JOB.assign)


def student_view(row, include_code=False):
    result = json.loads(row["result"]) if row["result"] else None
    d = {"id": row["id"], "token": row["token"], "exam_id": row["exam_id"], "nama": row["nama"], "kelas": row["kelas"],
         "score": row["score"], "attempts": row["attempts"], "created_at": row["created_at"],
         "updated_at": row["updated_at"], "result": result}
    if include_code:
        d["code"] = row["code"]
        d["explain"] = json.loads(row["explain"] or "{}")
    return d


def similarity_pairs(rows, threshold=0.85):
    norm = [(r, grader.normalized_code(r["code"] or "")) for r in rows]
    pairs = []
    for i in range(len(norm)):
        a_row, a = norm[i]
        if len(a) < 40:
            continue
        for j in range(i + 1, len(norm)):
            b_row, b = norm[j]
            if len(b) < 40:
                continue
            if min(len(a), len(b)) / max(len(a), len(b)) < threshold:
                continue
            sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
            if sm.real_quick_ratio() < threshold or sm.quick_ratio() < threshold:
                continue
            r = sm.ratio()
            if r >= threshold:
                pairs.append({"a": {"id": a_row["id"], "nama": a_row["nama"], "kelas": a_row["kelas"]},
                              "b": {"id": b_row["id"], "nama": b_row["nama"], "kelas": b_row["kelas"]},
                              "ratio": round(r, 3)})
    return sorted(pairs, key=lambda p: -p["ratio"])


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
class ApiError(Exception):
    def __init__(self, status, msg):
        super().__init__(msg)
        self.status, self.msg = status, msg


ROUTES = []


def route(method, pattern, admin=False):
    rx = re.compile("^" + pattern + "$")

    def deco(fn):
        ROUTES.append((method, rx, fn, admin))
        return fn
    return deco


class Handler(BaseHTTPRequestHandler):
    server_version = "PyLab/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    # -- utilitas ---------------------------------------------------------
    @property
    def client(self):
        return self.client_address[0]

    def send(self, status, body, ctype="application/json; charset=utf-8", headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2 * 1024 * 1024:
            raise ApiError(413, "Data terlalu besar.")
        raw = self.rfile.read(n) if n else b""
        if not raw:
            return {}
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            raise ApiError(400, "Format data tidak valid.")

    def dispatch(self, method):
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        self.query = {k: v[-1] for k, v in urllib.parse.parse_qs(parsed.query).items()}
        try:
            if path.startswith("/api/"):
                for m, rx, fn, need_admin in ROUTES:
                    if m != method:
                        continue
                    mt = rx.match(path)
                    if mt:
                        if need_admin and not admin_ok(self.headers.get("X-Admin-Token") or self.query.get("t")):
                            raise ApiError(401, "Sesi admin berakhir. Masukkan PIN lagi.")
                        res = fn(self, *mt.groups())
                        if res is not None:
                            self.send(200, res)
                        return
                raise ApiError(404, "Alamat API tidak dikenal.")
            if method != "GET" and method != "HEAD":
                raise ApiError(405, "Metode tidak didukung.")
            self.serve_static(path)
        except ApiError as e:
            self.send(e.status, {"error": e.msg})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
        except Exception as e:  # noqa: BLE001
            log("ERROR", method, path, repr(e))
            import traceback
            traceback.print_exc()
            try:
                self.send(500, {"error": "Terjadi kesalahan di server."})
            except Exception:
                pass

    def do_GET(self):
        self.dispatch("GET")

    def do_HEAD(self):
        self.dispatch("HEAD")

    def do_POST(self):
        self.dispatch("POST")

    def do_DELETE(self):
        self.dispatch("DELETE")

    def serve_static(self, path):
        if path in ("/", "/index.html"):
            path = "/index.html"
        rel = os.path.normpath(urllib.parse.unquote(path).lstrip("/"))
        full = os.path.join(STATIC, rel)
        if not os.path.abspath(full).startswith(os.path.abspath(STATIC)) or not os.path.isfile(full):
            full = os.path.join(STATIC, "index.html")
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "image/svg+xml"):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            data = f.read()
        self.send(200, data, ctype, {"Cache-Control": "no-cache"})


# ---------------------------------------------------------------------------
# API publik
# ---------------------------------------------------------------------------
@route("GET", "/api/info")
def api_info(h):
    st = DBI.settings()
    ex = exams.EXAMS.get(st["active_exam"])
    return {"python": PY_VERSION, "exam_open": st["exam_open"] == "1", "show_scores": st["show_scores"] == "1",
            "allow_resubmit": st["allow_resubmit"] == "1", "exam": {"id": ex["id"], "title": ex["title"]} if ex else None,
            "limits": {"cpu": CPU_LIMIT_SEC, "idle": IDLE_LIMIT_SEC}}


@route("GET", "/api/siswa")
def api_siswa(h):
    tingkat = set(DBI.settings()["tingkat"].split(","))
    return {"kelas": [{"kelas": c["kelas"], "tingkat": c["tingkat"],
                       "siswa": [{"id": s["id"], "nama": s["nama"]} for s in c["siswa"]]} for c in class_list(tingkat)]}


@route("GET", "/api/exam/([\\w-]+)")
def api_exam(h, exam_id):
    ex = exams.EXAMS.get(exam_id)
    if not ex:
        raise ApiError(404, "Ujian tidak ditemukan.")
    st = DBI.settings()
    d = exams.public(ex)
    d["open"] = st["exam_open"] == "1" and st["active_exam"] == exam_id
    return d


@route("POST", "/api/run")
def api_run(h):
    b = h.body()
    code = b.get("code", "")
    if not isinstance(code, str) or len(code) > 100_000:
        raise ApiError(400, "Kode terlalu panjang.")
    mode = "exam" if b.get("mode") == "exam" else "free"
    client = h.client + "|" + str(h.headers.get("X-Device") or "")[:64]
    r = RUNS.start(code, mode, client, b.get("exam_id"))
    if r is None:
        raise ApiError(503, "Server sedang sibuk menjalankan banyak program. Coba lagi beberapa detik lagi.")
    return {"id": r.id, "code_hash": r.code_hash}


@route("GET", "/api/run/([\\w-]+)")
def api_run_poll(h, rid):
    r = RUNS.get(rid)
    if not r:
        raise ApiError(404, "Sesi program sudah berakhir.")
    since = int(h.query.get("since", "0") or 0)
    evs, nxt = r.wait_events(since, 20.0)
    return {"events": evs, "next": nxt, "done": r.done and nxt >= len(r.events)}


@route("POST", "/api/run/([\\w-]+)/input")
def api_run_input(h, rid):
    r = RUNS.get(rid)
    if not r:
        raise ApiError(404, "Sesi program sudah berakhir.")
    text = str(h.body().get("text", ""))[:10000]
    return {"ok": r.send_input(text)}


@route("POST", "/api/run/([\\w-]+)/stop")
def api_run_stop(h, rid):
    r = RUNS.get(rid)
    if r and not r.done:
        r.kill("Program dihentikan oleh pengguna.")
    return {"ok": True}


@route("POST", "/api/exam/([\\w-]+)/submit")
def api_submit(h, exam_id):
    ex = exams.EXAMS.get(exam_id)
    st = DBI.settings()
    if not ex:
        raise ApiError(404, "Ujian tidak ditemukan.")
    if st["exam_open"] != "1" or st["active_exam"] != exam_id:
        raise ApiError(403, "Pengumpulan ujian sedang ditutup oleh guru.")
    b = h.body()
    s = SISWA_BY_ID.get(b.get("siswa_id"))
    if not s or s["kelas"] != b.get("kelas"):
        raise ApiError(400, "Pilih kelas dan nama siswa dengan benar.")
    if s["tingkat"] not in st["tingkat"].split(","):
        raise ApiError(400, "Kelas ini tidak terdaftar sebagai peserta ujian.")
    code = b.get("code", "")
    if not isinstance(code, str) or not code.strip():
        raise ApiError(400, "Kode program masih kosong.")
    if len(code) > 100_000:
        raise ApiError(400, "Kode terlalu panjang.")
    explain = {k: str(v)[:3000] for k, v in (b.get("explain") or {}).items() if k in ("variabel", "tipe", "operator")}
    device = str(b.get("device", ""))[:64]
    existing = DBI.q("SELECT * FROM submissions WHERE exam_id=? AND siswa_id=?", (exam_id, s["id"]), one=True)
    if existing and st["allow_resubmit"] != "1":
        raise ApiError(409, f"{s['nama']} sudah mengumpulkan. Pengumpulan ulang tidak diizinkan — hubungi guru.")
    evidence = build_evidence(b.get("run_id"), code, b.get("client_evidence"))
    result = run_grade(ex, code, explain, evidence)
    override = json.loads(existing["override"] or "{}") if existing else {}
    if override:
        result = grader.rescore(result, override)
    ts = now()
    ev_store = {k: v for k, v in evidence.items() if k != "code_hash"}
    if existing:
        token = existing["token"]
        DBI.x("""UPDATE submissions SET code=?, explain=?, evidence=?, result=?, score=?, attempts=attempts+1,
                 ip=?, device=?, updated_at=? WHERE id=?""",
              (code, json.dumps(explain, ensure_ascii=False), json.dumps(ev_store, ensure_ascii=False),
               json.dumps(result, ensure_ascii=False), result["total"], h.client, device, ts, existing["id"]))
        sid = existing["id"]
    else:
        token = secrets.token_urlsafe(16)
        sid = DBI.x("""INSERT INTO submissions(exam_id, siswa_id, nis, nama, kelas, code, explain, evidence, result,
                        override, note, score, attempts, token, ip, device, created_at, updated_at)
                       VALUES(?,?,?,?,?,?,?,?,?,?,?,?,1,?,?,?,?,?)""",
                    (exam_id, s["id"], s["nis"], s["nama"], s["kelas"], code, json.dumps(explain, ensure_ascii=False),
                     json.dumps(ev_store, ensure_ascii=False), json.dumps(result, ensure_ascii=False), "{}", "",
                     result["total"], token, h.client, device, ts, ts))
    DBI.x("INSERT INTO attempts(submission_id, code, explain, score, ip, device, created_at) VALUES(?,?,?,?,?,?,?)",
          (sid, code, json.dumps(explain, ensure_ascii=False), result["total"], h.client, device, ts))
    log(f"Kumpul: {s['nama']} ({s['kelas']}) nilai {result['total']}")
    row = DBI.q("SELECT * FROM submissions WHERE id=?", (sid,), one=True)
    out = {"token": token, "nama": s["nama"], "kelas": s["kelas"], "attempts": row["attempts"],
           "show_scores": st["show_scores"] == "1"}
    if st["show_scores"] == "1":
        out["submission"] = student_view(row)
    return out


@route("POST", "/api/results")
def api_results(h):
    tokens = [str(t) for t in (h.body().get("tokens") or [])][:50]
    st = DBI.settings()
    out = []
    for t in tokens:
        row = DBI.q("SELECT * FROM submissions WHERE token=?", (t,), one=True)
        if not row:
            continue
        if st["show_scores"] == "1":
            out.append(student_view(row, include_code=True))
        else:
            out.append({"token": t, "nama": row["nama"], "kelas": row["kelas"], "exam_id": row["exam_id"],
                        "updated_at": row["updated_at"], "attempts": row["attempts"], "hidden": True})
    return {"results": out, "show_scores": st["show_scores"] == "1"}


# ---------------------------------------------------------------------------
# API admin
# ---------------------------------------------------------------------------
@route("POST", "/api/admin/login")
def api_login(h):
    fails = LOGIN_FAILS.get(h.client, [0, 0])
    if fails[0] >= 5 and now() - fails[1] < 60:
        raise ApiError(429, "Terlalu banyak percobaan. Tunggu 1 menit.")
    pin = str(h.body().get("pin", ""))
    if secrets.compare_digest(pin, DBI.settings()["pin"]):
        LOGIN_FAILS.pop(h.client, None)
        tok = secrets.token_urlsafe(24)
        ADMIN_TOKENS[tok] = now() + 12 * 3600
        log("Admin masuk dari", h.client)
        return {"token": tok}
    LOGIN_FAILS[h.client] = [fails[0] + 1 if now() - fails[1] < 60 else 1, now()]
    raise ApiError(403, "PIN salah.")


@route("POST", "/api/admin/logout", admin=True)
def api_logout(h):
    ADMIN_TOKENS.pop(h.headers.get("X-Admin-Token") or "", None)
    return {"ok": True}


def _filtered_rows(h):
    exam_id = h.query.get("exam") or DBI.settings()["active_exam"]
    kelas = h.query.get("kelas") or ""
    sql = "SELECT * FROM submissions WHERE exam_id=?"
    args = [exam_id]
    if kelas.startswith("tingkat:"):
        ids = [s["kelas"] for s in SISWA if s["tingkat"] == kelas[8:]]
        sql += " AND kelas IN (%s)" % ",".join("?" * len(set(ids))) if ids else " AND 0"
        args += sorted(set(ids))
    elif kelas:
        sql += " AND kelas=?"
        args.append(kelas)
    return exam_id, kelas, DBI.q(sql, args)


def _students_in(kelas):
    tingkat = set(DBI.settings()["tingkat"].split(","))
    if kelas.startswith("tingkat:"):
        return [s for s in SISWA if s["tingkat"] == kelas[8:]]
    if kelas:
        return [s for s in SISWA if s["kelas"] == kelas]
    return [s for s in SISWA if s["tingkat"] in tingkat]


@route("GET", "/api/admin/overview", admin=True)
def api_overview(h):
    st = DBI.settings()
    return {"settings": {k: v for k, v in st.items() if k != "pin"}, "urls": lan_addresses(h.server.server_port),
            "kelas": [{"kelas": c["kelas"], "tingkat": c["tingkat"], "jumlah": len(c["siswa"])} for c in class_list()],
            "exams": [{"id": e["id"], "title": e["title"]} for e in exams.EXAMS.values()],
            "rubric": exams.EXAMS[st["active_exam"]]["rubric"], "active_runs": len(RUNS.active()),
            "python": PY_VERSION}


@route("GET", "/api/admin/submissions", admin=True)
def api_subs(h):
    exam_id, kelas, rows = _filtered_rows(h)
    out = []
    for r in rows:
        res = json.loads(r["result"] or "{}")
        info = res.get("info", {})
        run = info.get("run") or {}
        flags = []
        if info.get("forbidden"):
            flags.append("batasan")
        if info.get("syntax_error") or (run.get("error") and not run.get("completed")):
            flags.append("error")
        if any(it.get("manual") for sec in res.get("sections", []) for it in sec["items"]):
            flags.append("manual")
        ev = json.loads(r["evidence"] or "{}")
        if not ev.get("exists"):
            flags.append("tanpa-bukti")
        out.append({"id": r["id"], "nama": r["nama"], "kelas": r["kelas"], "nis": r["nis"], "score": r["score"],
                    "sections": {s["key"]: s["score"] for s in res.get("sections", [])},
                    "attempts": r["attempts"], "updated_at": r["updated_at"], "flags": flags, "ip": r["ip"]})
    out.sort(key=lambda x: (natural_key(x["kelas"]), x["nama"].lower()))
    return {"items": out}


@route("GET", "/api/admin/submission/(\\d+)", admin=True)
def api_sub_detail(h, sid):
    r = DBI.q("SELECT * FROM submissions WHERE id=?", (int(sid),), one=True)
    if not r:
        raise ApiError(404, "Data tidak ditemukan.")
    d = student_view(r, include_code=True)
    d.update({"nis": r["nis"], "ip": r["ip"], "device": r["device"], "note": r["note"] or "",
              "override": json.loads(r["override"] or "{}"), "evidence": json.loads(r["evidence"] or "{}")})
    d["history"] = [dict(x) for x in DBI.q(
        "SELECT id, score, ip, created_at, code FROM attempts WHERE submission_id=? ORDER BY id DESC", (r["id"],))]
    same_class = DBI.q("SELECT id, nama, kelas, code FROM submissions WHERE exam_id=? AND id<>?", (r["exam_id"], r["id"]))
    me = grader.normalized_code(r["code"] or "")
    sims = []
    for o in same_class:
        ratio = difflib.SequenceMatcher(None, me, grader.normalized_code(o["code"] or ""), autojunk=False)
        if ratio.quick_ratio() < 0.8:
            continue
        v = ratio.ratio()
        if v >= 0.8:
            sims.append({"id": o["id"], "nama": o["nama"], "kelas": o["kelas"], "ratio": round(v, 3)})
    d["similar"] = sorted(sims, key=lambda x: -x["ratio"])[:8]
    return d


@route("POST", "/api/admin/submission/(\\d+)/override", admin=True)
def api_override(h, sid):
    r = DBI.q("SELECT * FROM submissions WHERE id=?", (int(sid),), one=True)
    if not r:
        raise ApiError(404, "Data tidak ditemukan.")
    b = h.body()
    ov = {}
    for k, v in (b.get("override") or {}).items():
        if k in grader.ITEMS and v is not None and v != "":
            v = float(v)
            v = int(v) if v.is_integer() else v
            if not 0 <= v <= grader.ITEMS[k]["max"]:
                raise ApiError(400, f"Skor {grader.ITEMS[k]['aspek']} harus 0–{grader.ITEMS[k]['max']}.")
            ov[k] = v
    result = grader.rescore(json.loads(r["result"]), ov)
    DBI.x("UPDATE submissions SET override=?, note=?, result=?, score=? WHERE id=?",
          (json.dumps(ov), str(b.get("note", ""))[:2000], json.dumps(result, ensure_ascii=False), result["total"], r["id"]))
    return {"ok": True, "score": result["total"]}


@route("POST", "/api/admin/submission/(\\d+)/regrade", admin=True)
def api_regrade(h, sid):
    return {"score": _regrade(int(sid))}


def _regrade(sid):
    r = DBI.q("SELECT * FROM submissions WHERE id=?", (sid,), one=True)
    if not r:
        raise ApiError(404, "Data tidak ditemukan.")
    ex = exams.EXAMS[r["exam_id"]]
    ev = json.loads(r["evidence"] or "{}")
    result = run_grade(ex, r["code"], json.loads(r["explain"] or "{}"), ev)
    ov = json.loads(r["override"] or "{}")
    if ov:
        result = grader.rescore(result, ov)
    DBI.x("UPDATE submissions SET result=?, score=? WHERE id=?", (json.dumps(result, ensure_ascii=False), result["total"], sid))
    return result["total"]


@route("POST", "/api/admin/regrade-all", admin=True)
def api_regrade_all(h):
    _, _, rows = _filtered_rows(h)
    for r in rows:
        _regrade(r["id"])
    return {"count": len(rows)}


@route("DELETE", "/api/admin/submission/(\\d+)", admin=True)
def api_delete(h, sid):
    DBI.x("DELETE FROM attempts WHERE submission_id=?", (int(sid),))
    DBI.x("DELETE FROM submissions WHERE id=?", (int(sid),))
    return {"ok": True}


@route("GET", "/api/admin/analytics", admin=True)
def api_analytics(h):
    exam_id, kelas, rows = _filtered_rows(h)
    st = DBI.settings()
    kkm = float(st["kkm"])
    students = _students_in(kelas)
    scores = [r["score"] for r in rows if r["score"] is not None]
    hist = [0] * 10
    for s in scores:
        hist[min(int(s // 10), 9)] += 1
    item_tot, item_cnt, issues = {}, 0, {}
    for r in rows:
        res = json.loads(r["result"] or "{}")
        item_cnt += 1
        for sec in res.get("sections", []):
            for it in sec["items"]:
                item_tot[it["key"]] = item_tot.get(it["key"], 0) + it["score"]
        info = res.get("info", {})
        run = info.get("run") or {}
        for key, cond in (("Memakai if/for/while/def", bool(info.get("forbidden"))),
                          ("Program error saat diuji", bool(info.get("syntax_error") or run.get("error"))),
                          ("Tanpa bukti eksekusi", not json.loads(r["evidence"] or "{}").get("exists")),
                          ("Penjelasan kosong", not any((json.loads(r["explain"] or "{}") or {}).values()))):
            if cond:
                issues[key] = issues.get(key, 0) + 1
    per_item = []
    for k, it in grader.ITEMS.items():
        avg = item_tot.get(k, 0) / item_cnt if item_cnt else 0
        per_item.append({"key": k, "no": it["no"], "aspek": it["aspek"], "max": it["max"], "avg": round(avg, 2),
                         "pct": round(avg / it["max"] * 100, 1) if item_cnt else 0})
    by_class = {}
    for s in students:
        by_class.setdefault(s["kelas"], {"kelas": s["kelas"], "total": 0, "scores": []})["total"] += 1
    for r in rows:
        by_class.setdefault(r["kelas"], {"kelas": r["kelas"], "total": 0, "scores": []})["scores"].append(r["score"])
    per_class = []
    for c in sorted(by_class.values(), key=lambda c: natural_key(c["kelas"])):
        sc = c["scores"]
        per_class.append({"kelas": c["kelas"], "total": c["total"], "submitted": len(sc),
                          "avg": round(statistics.mean(sc), 1) if sc else None, "min": min(sc) if sc else None,
                          "max": max(sc) if sc else None, "tuntas": sum(1 for x in sc if x >= kkm)})
    # kemiripan: per kelas (cepat) — atau semua bila data sedikit
    groups = {}
    for r in rows:
        groups.setdefault(r["kelas"] if len(rows) > 150 else "all", []).append(r)
    pairs = []
    for g in groups.values():
        pairs += similarity_pairs(g)
    return {
        "kkm": kkm, "students": len(students), "submitted": len(rows),
        "avg": round(statistics.mean(scores), 1) if scores else None,
        "median": round(statistics.median(scores), 1) if scores else None,
        "max": max(scores) if scores else None, "min": min(scores) if scores else None,
        "stdev": round(statistics.pstdev(scores), 1) if len(scores) > 1 else None,
        "tuntas": sum(1 for s in scores if s >= kkm), "hist": hist, "per_item": per_item, "per_class": per_class,
        "issues": sorted(([k, v] for k, v in issues.items()), key=lambda x: -x[1]),
        "similar": sorted(pairs, key=lambda p: -p["ratio"])[:30], "active_runs": len(RUNS.active()),
    }


def _rekap(h):
    exam_id, kelas, rows = _filtered_rows(h)
    kkm = float(DBI.settings()["kkm"])
    by_sid = {r["siswa_id"]: r for r in rows}
    out = []
    for s in sorted(_students_in(kelas), key=lambda s: (natural_key(s["kelas"]), s["nama"].lower())):
        r = by_sid.get(s["id"])
        res = json.loads(r["result"]) if r else None
        items = {}
        if res:
            for sec in res["sections"]:
                for it in sec["items"]:
                    items[it["key"]] = it["score"]
        score = r["score"] if r else None
        out.append({"nis": s["nis"], "nama": s["nama"], "kelas": s["kelas"], "score": score,
                    "nilai": round(score) if score is not None else None, "predikat": predikat(score, kkm),
                    "status": "Sudah" if r else "Belum", "items": items, "sub_id": r["id"] if r else None,
                    "waktu": r["updated_at"] if r else None, "note": r["note"] if r else ""})
    return exam_id, kelas, out, kkm


@route("GET", "/api/admin/rekap", admin=True)
def api_rekap(h):
    exam_id, kelas, out, kkm = _rekap(h)
    return {"rows": out, "kkm": kkm}


@route("GET", "/api/admin/export", admin=True)
def api_export(h):
    exam_id, kelas, rows, kkm = _rekap(h)
    ex = exams.EXAMS[exam_id]
    keys = list(grader.ITEMS.keys())
    head = ["No", "NIS", "Nama", "Kelas", "Status", "Nilai", "Predikat"] + \
        [f"{grader.ITEMS[k]['no']}. {grader.ITEMS[k]['aspek']} ({grader.ITEMS[k]['max']})" for k in keys] + \
        ["Waktu kumpul", "Catatan guru"]
    data = []
    for i, r in enumerate(rows, 1):
        waktu = dt.datetime.fromtimestamp(r["waktu"]).strftime("%d-%m-%Y %H:%M") if r["waktu"] else ""
        data.append([i, r["nis"], r["nama"], r["kelas"], r["status"], r["nilai"], r["predikat"]] +
                    [r["items"].get(k) for k in keys] + [waktu, r["note"]])
    label = (kelas.replace("tingkat:", "Tingkat ") if kelas else "Semua") .replace(" ", "_")
    fmt = h.query.get("format", "xlsx")
    fname = f"Nilai_{ex['title'].replace(' ', '_')}_{label}"
    if fmt == "xlsx":
        try:
            import openpyxl
            from openpyxl.styles import Alignment, Font, PatternFill
            from openpyxl.utils import get_column_letter
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Rekap Nilai"
            ws.append([f"Rekap Nilai Ujian Praktik Informatika — {ex['title']}"])
            ws.append([f"Kelas: {label.replace('_', ' ')}   ·   KKM {kkm:g}   ·   Diunduh {dt.datetime.now():%d-%m-%Y %H:%M}"])
            ws.append([])
            ws.append(head)
            for row in data:
                ws.append(row)
            ws["A1"].font = Font(bold=True, size=13)
            hdr = 4
            for c in range(1, len(head) + 1):
                cell = ws.cell(row=hdr, column=c)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="1F2937")
                cell.alignment = Alignment(wrap_text=True, vertical="center")
            ws.row_dimensions[hdr].height = 45
            widths = [5, 11, 32, 12, 9, 7, 9] + [11] * len(keys) + [17, 30]
            for i, w in enumerate(widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = w
            ws.freeze_panes = ws.cell(row=hdr + 1, column=4)
            for r_i, row in enumerate(data, hdr + 1):
                if row[5] is not None and row[5] < kkm:
                    ws.cell(row=r_i, column=6).font = Font(bold=True, color="B91C1C")
            bio = io.BytesIO()
            wb.save(bio)
            h.send(200, bio.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                   {"Content-Disposition": f'attachment; filename="{fname}.xlsx"'})
            return None
        except ImportError:
            pass
    sio = io.StringIO()
    w = csv.writer(sio, delimiter=";")
    w.writerow(head)
    for row in data:
        w.writerow(["" if v is None else v for v in row])
    h.send(200, "﻿" + sio.getvalue(), "text/csv; charset=utf-8",
           {"Content-Disposition": f'attachment; filename="{fname}.csv"'})
    return None


@route("POST", "/api/admin/settings", admin=True)
def api_settings(h):
    b = h.body()
    for k in ("exam_open", "show_scores", "allow_resubmit"):
        if k in b:
            DBI.set(k, "1" if b[k] else "0")
    if "kkm" in b:
        try:
            k = float(b["kkm"])
            if not 0 <= k <= 100:
                raise ValueError
            DBI.set("kkm", f"{k:g}")
        except (TypeError, ValueError):
            raise ApiError(400, "KKM harus angka 0–100.")
    if "tingkat" in b:
        t = [x for x in b["tingkat"] if x in ("X", "XI", "XII")]
        if not t:
            raise ApiError(400, "Pilih minimal satu tingkat.")
        DBI.set("tingkat", ",".join(t))
    if "active_exam" in b and b["active_exam"] in exams.EXAMS:
        DBI.set("active_exam", b["active_exam"])
    if b.get("new_pin"):
        pin = str(b["new_pin"])
        if not re.fullmatch(r"\d{4,8}", pin):
            raise ApiError(400, "PIN harus 4–8 digit angka.")
        DBI.set("pin", pin)
        log("PIN admin diganti.")
    return {"ok": True, "settings": {k: v for k, v in DBI.settings().items() if k != "pin"}}


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="PyLab — compiler Python & ujian praktik (LAN)")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PYLAB_PORT", 8000)))
    ap.add_argument("--host", default="0.0.0.0")
    args = ap.parse_args()
    for d in os.listdir(RUNS_DIR):
        shutil.rmtree(os.path.join(RUNS_DIR, d), ignore_errors=True)

    class Server(ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = False
        request_queue_size = 128

        def server_bind(self):
            # Windows: tolak bila port sudah dipakai program lain (termasuk di 127.0.0.1)
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()

    try:
        srv = Server((args.host, args.port), Handler)
    except OSError as e:
        sys.exit(f"Port {args.port} sudah dipakai program lain ({e}). Coba: python server.py --port 8080")
    st = DBI.settings()
    urls = lan_addresses(args.port)
    line = "=" * 60
    print(line)
    print("  PyLab — Compiler Python & Ujian Praktik")
    print(line)
    print(f"  Python      : {PY_VERSION}   ·   Siswa terdaftar: {len(SISWA)}")
    print(f"  Di laptop ini: http://localhost:{args.port}")
    for u in urls:
        print(f"  Untuk siswa  : {u}")
    print(f"  PIN admin    : {st['pin']}   (ganti di menu Admin > Pengaturan)")
    print(f"  Batas proses : CPU {CPU_LIMIT_SEC} dtk, memori {MEMORY_LIMIT // 1024 // 1024} MB"
          + ("" if JOB.job or os.name != "nt" else "  [job object TIDAK aktif]"))
    print(line)
    print("  Tekan Ctrl+C untuk mematikan server.")
    print(line, flush=True)
    try:
        srv.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("\nServer dimatikan.")
    finally:
        for r in RUNS.active():
            r.kill("Server dimatikan.")


if __name__ == "__main__":
    main()
