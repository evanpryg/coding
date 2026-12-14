"""Logika API PyLab versi online (tidak bergantung pada kerangka web).

handle(Request) -> (status, headers, body_bytes)
Dipakai oleh api/index.py (Vercel) dan dev_server.py (uji lokal).
Jalur URL dan bentuk JSON dibuat sama dengan server jaringan lokal (pylab/server.py)
agar tampilan bisa dipakai bersama; yang berbeda: tidak ada /api/run (Python jalan di peramban),
penyimpanan di Supabase, PIN dari variabel lingkungan, dan kode ujian untuk membatasi akses siswa.
"""
import base64
import csv
import datetime as dt
import difflib
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import statistics
import sys
import threading
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "shared"))
sys.path.insert(0, HERE)

import exams  # noqa: E402
import grader  # noqa: E402
import store as store_mod  # noqa: E402

PY_VERSION = "%d.%d.%d" % sys.version_info[:3]
CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
TOKEN_TTL = 12 * 3600


def now():
    return time.time()


def log(*a):
    print(*a, file=sys.stderr, flush=True)


class ApiError(Exception):
    def __init__(self, status, msg, **extra):
        super().__init__(msg)
        self.status, self.msg, self.extra = status, msg, extra


class Request:
    def __init__(self, method, path, query=None, headers=None, body=b"", ip=""):
        self.method, self.path = method, path
        self.query = query or {}
        self.headers = {k.lower(): v for k, v in (headers or {}).items()}
        self.raw = body or b""
        self.ip = ip or "?"

    def json(self):
        if not self.raw:
            return {}
        if len(self.raw) > 4 * 1024 * 1024:
            raise ApiError(413, "Data terlalu besar.")
        try:
            return json.loads(self.raw.decode("utf-8"))
        except Exception:
            raise ApiError(400, "Format data tidak valid.")

    def header(self, name):
        return self.headers.get(name.lower(), "")


class Raw:
    """Balasan non-JSON (unduhan)."""

    def __init__(self, body, ctype, headers=None):
        self.body, self.ctype, self.headers = body, ctype, headers or {}


# ---------------------------------------------------------------------------
# Penyimpanan
# ---------------------------------------------------------------------------
_STORE = None
_STORE_LOCK = threading.Lock()


def get_store():
    global _STORE
    if _STORE is not None:
        return _STORE
    with _STORE_LOCK:
        if _STORE is None:
            url, key = os.environ.get("SUPABASE_URL", ""), os.environ.get("SUPABASE_SERVICE_KEY", "")
            if url and key:
                _STORE = store_mod.SupabaseStore(url, key)
            elif os.environ.get("PYLAB_SQLITE"):
                _STORE = store_mod.SqliteStore(os.environ["PYLAB_SQLITE"])
            else:
                raise ApiError(503, "Basis data belum dikonfigurasi. Isi SUPABASE_URL dan SUPABASE_SERVICE_KEY di Vercel.")
    return _STORE


def set_store(s):
    global _STORE, _SETTINGS
    _STORE = s
    _SETTINGS = None


_SETTINGS = None
_SETTINGS_TS = 0.0
SETTINGS_TTL = 3.0
DEFAULTS = {"exam_open": "1", "show_scores": "1", "allow_resubmit": "1", "kkm": "75", "tingkat": "X,XI,XII",
            "active_exam": "event-budget"}


def settings(force=False):
    global _SETTINGS, _SETTINGS_TS
    if not force and _SETTINGS is not None and now() - _SETTINGS_TS < SETTINGS_TTL:
        return _SETTINGS
    st = get_store()
    cur = {r["key"]: r["value"] for r in st.select("settings")}
    missing = {k: v for k, v in DEFAULTS.items() if k not in cur}
    if "exam_code" not in cur:
        missing["exam_code"] = "".join(secrets.choice(CODE_ALPHABET) for _ in range(5))
    if missing:
        st.upsert("settings", [{"key": k, "value": v} for k, v in missing.items()], "key")
        cur.update(missing)
    _SETTINGS, _SETTINGS_TS = cur, now()
    return cur


def save_setting(key, value):
    global _SETTINGS
    get_store().upsert("settings", [{"key": key, "value": str(value)}], "key")
    _SETTINGS = None


# ---------------------------------------------------------------------------
# Autentikasi admin (token HMAC tanpa status; PIN dari ADMIN_PIN)
# ---------------------------------------------------------------------------
def _pin():
    return os.environ.get("ADMIN_PIN", "")


def _secret():
    s = os.environ.get("SESSION_SECRET")
    return (s or "pylab:" + _pin()).encode("utf-8")


def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def make_token():
    payload = _b64(json.dumps({"exp": now() + TOKEN_TTL}).encode())
    sig = _b64(hmac.new(_secret(), payload.encode(), hashlib.sha256).digest())
    return payload + "." + sig


def token_ok(token):
    if not token or "." not in token or not _pin():
        return False
    payload, sig = token.rsplit(".", 1)
    good = _b64(hmac.new(_secret(), payload.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, good):
        return False
    try:
        pad = "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload + pad))["exp"] > now()
    except Exception:
        return False


def need_admin(req):
    if not token_ok(req.header("x-admin-token") or req.query.get("t")):
        raise ApiError(401, "Sesi admin berakhir. Masukkan PIN lagi.")


def check_code(req):
    code = settings().get("exam_code", "")
    if not code:
        return
    given = (req.header("x-exam-code") or req.query.get("code") or "").strip().upper()
    if not hmac.compare_digest(given, code.upper()):
        raise ApiError(403, "Kode ujian salah atau belum diisi. Tanyakan kode ke guru.", need_code=True)


# ---------------------------------------------------------------------------
# Rute
# ---------------------------------------------------------------------------
ROUTES = []


def route(method, pattern, admin=False):
    rx = re.compile("^" + pattern + "$")

    def deco(fn):
        ROUTES.append((method, rx, fn, admin))
        return fn
    return deco


def handle(req):
    try:
        for m, rx, fn, need in ROUTES:
            if m != req.method:
                continue
            mt = rx.match(req.path)
            if mt:
                if need:
                    need_admin(req)
                res = fn(req, *mt.groups())
                if isinstance(res, Raw):
                    return 200, {"Content-Type": res.ctype, "Cache-Control": "no-store", **res.headers}, res.body
                return _json(200, res)
        raise ApiError(404, "Alamat API tidak dikenal.")
    except ApiError as e:
        return _json(e.status, {"error": e.msg, **e.extra})
    except store_mod.StoreError as e:
        log("STORE ERROR", e)
        return _json(503, {"error": "Basis data bermasalah. Coba lagi sebentar. (" + str(e)[:140] + ")"})
    except Exception as e:  # noqa: BLE001
        import traceback
        log("ERROR", req.method, req.path, repr(e))
        traceback.print_exc()
        return _json(500, {"error": "Terjadi kesalahan di server."})


def _json(status, obj):
    return status, {"Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store"}, \
        json.dumps(obj, ensure_ascii=False).encode("utf-8")


# ---------------------------------------------------------------------------
# Utilitas
# ---------------------------------------------------------------------------
def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def predikat(score, kkm):
    if score is None:
        return "-"
    return "A" if score >= 90 else "B" if score >= 80 else "C" if score >= kkm else "D"


def jl(s, default=None):
    try:
        return json.loads(s) if s else default
    except Exception:
        return default


def dumps(o):
    return json.dumps(o, ensure_ascii=False)


def roster():
    return get_store().select("siswa")


def class_groups(tingkat=None):
    out = {}
    for s in roster():
        if tingkat and s["tingkat"] not in tingkat:
            continue
        out.setdefault(s["kelas"], {"kelas": s["kelas"], "tingkat": s["tingkat"], "siswa": []})["siswa"].append(s)
    order = {"X": 0, "XI": 1, "XII": 2}
    groups = sorted(out.values(), key=lambda c: (order.get(c["tingkat"], 9), natural_key(c["kelas"])))
    for g in groups:
        g["siswa"].sort(key=lambda s: s["nama"].lower())
    return groups


def limit_proc(proc):
    """Batas sumber daya untuk proses penilai di Linux (Vercel)."""
    try:
        import resource
        resource.prlimit(proc.pid, resource.RLIMIT_CPU, (10, 12))
        resource.prlimit(proc.pid, resource.RLIMIT_AS, (1024 * 1024 * 1024, 1024 * 1024 * 1024))
    except Exception:
        pass


GRADE_SEM = threading.Semaphore(4)


def run_grade(exam, code, explain, evidence):
    with GRADE_SEM:
        return exam["grade"](code, explain, evidence, limit_proc)


def make_meta(result, evidence, explain):
    info = result.get("info", {})
    run = info.get("run") or {}
    flags = []
    if info.get("forbidden"):
        flags.append("batasan")
    if info.get("syntax_error") or (run.get("error") and not run.get("completed")):
        flags.append("error")
    if any(it.get("manual") for sec in result["sections"] for it in sec["items"]):
        flags.append("manual")
    if not (evidence or {}).get("exists"):
        flags.append("tanpa-bukti")
    if not any((explain or {}).values()):
        flags.append("penjelasan-kosong")
    return dumps({"sections": {s["key"]: s["score"] for s in result["sections"]},
                  "items": {it["key"]: it["score"] for s in result["sections"] for it in s["items"]},
                  "flags": flags})


def build_evidence(client_ev):
    if isinstance(client_ev, dict) and client_ev.get("inputs") is not None:
        return {"exists": True, "verified": False,
                "inputs": [str(x)[:200] for x in client_ev.get("inputs", [])][:40],
                "output": str(client_ev.get("output", ""))[:30000], "completed": bool(client_ev.get("completed")),
                "error": client_ev.get("error"), "same_code": bool(client_ev.get("same_code"))}
    return {"exists": False}


def student_view(row, include_code=False):
    d = {"id": row["id"], "token": row["token"], "exam_id": row["exam_id"], "nama": row["nama"], "kelas": row["kelas"],
         "score": row["score"], "attempts": row["attempts"], "created_at": row["created_at"],
         "updated_at": row["updated_at"], "result": jl(row.get("result"))}
    if include_code:
        d["code"] = row["code"]
        d["explain"] = jl(row.get("explain"), {})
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
            if len(b) < 40 or min(len(a), len(b)) / max(len(a), len(b)) < threshold:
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
# API publik
# ---------------------------------------------------------------------------
@route("GET", "/api/health")
def api_health(req):
    out = {"mode": "online", "python": PY_VERSION, "pin_set": bool(_pin()), "db": None, "roster": None}
    try:
        h = get_store().health()
        out["db"] = h
        if h["ok"]:
            out["roster"] = len(roster())
            settings()
    except ApiError as e:
        out["db"] = {"kind": None, "ok": False, "missing": [e.msg]}
    except store_mod.StoreError as e:
        out["db"] = {"kind": "supabase", "ok": False, "missing": [str(e)[:200]]}
    out["ok"] = bool(out["db"] and out["db"]["ok"] and out["pin_set"])
    return out


@route("GET", "/api/info")
def api_info(req):
    st = settings()
    ex = exams.EXAMS.get(st["active_exam"])
    return {"mode": "online", "python": PY_VERSION, "exam_open": st["exam_open"] == "1",
            "show_scores": st["show_scores"] == "1", "allow_resubmit": st["allow_resubmit"] == "1",
            "code_required": bool(st.get("exam_code")),
            "exam": {"id": ex["id"], "title": ex["title"]} if ex else None}


@route("GET", "/api/siswa")
def api_siswa(req):
    check_code(req)
    tingkat = set(settings()["tingkat"].split(","))
    groups = class_groups(tingkat)
    return {"kelas": [{"kelas": c["kelas"], "tingkat": c["tingkat"],
                       "siswa": [{"id": s["id"], "nama": s["nama"]} for s in c["siswa"]]} for c in groups]}


@route("GET", "/api/exam/([\\w-]+)")
def api_exam(req, exam_id):
    ex = exams.EXAMS.get(exam_id)
    if not ex:
        raise ApiError(404, "Ujian tidak ditemukan.")
    st = settings()
    d = exams.public(ex)
    d["open"] = st["exam_open"] == "1" and st["active_exam"] == exam_id
    return d


@route("POST", "/api/exam/([\\w-]+)/submit")
def api_submit(req, exam_id):
    ex = exams.EXAMS.get(exam_id)
    if not ex:
        raise ApiError(404, "Ujian tidak ditemukan.")
    st = settings()
    check_code(req)
    if st["exam_open"] != "1" or st["active_exam"] != exam_id:
        raise ApiError(403, "Pengumpulan ujian sedang ditutup oleh guru.")
    b = req.json()
    db = get_store()
    rows = db.select("siswa", where=[("id", "eq", str(b.get("siswa_id", "")))])
    s = rows[0] if rows else None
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
    found = db.select("submissions", where=[("exam_id", "eq", exam_id), ("siswa_id", "eq", s["id"])])
    existing = found[0] if found else None
    if existing and st["allow_resubmit"] != "1":
        raise ApiError(409, f"{s['nama']} sudah mengumpulkan. Pengumpulan ulang tidak diizinkan — hubungi guru.")
    evidence = build_evidence(b.get("client_evidence"))
    result = run_grade(ex, code, explain, evidence)
    override = jl(existing["override"], {}) if existing else {}
    if override:
        result = grader.rescore(result, override)
    ts = now()
    values = {"code": code, "explain": dumps(explain), "evidence": dumps(evidence), "result": dumps(result),
              "meta": make_meta(result, evidence, explain), "score": result["total"], "ip": req.ip, "device": device,
              "updated_at": ts}
    if existing:
        token, sid = existing["token"], existing["id"]
        values["attempts"] = (existing["attempts"] or 1) + 1
        db.update("submissions", values, [("id", "eq", sid)])
        attempts = values["attempts"]
    else:
        token = secrets.token_urlsafe(16)
        row = {"exam_id": exam_id, "siswa_id": s["id"], "nis": s["nis"], "nama": s["nama"], "kelas": s["kelas"],
               "override": "{}", "note": "", "attempts": 1, "token": token, "created_at": ts, **values}
        sid = db.insert("submissions", [row])[0]["id"]
        attempts = 1
    db.insert("attempts", [{"submission_id": sid, "code": code, "explain": dumps(explain), "score": result["total"],
                            "ip": req.ip, "device": device, "created_at": ts}])
    log(f"Kumpul: {s['nama']} ({s['kelas']}) nilai {result['total']}")
    out = {"token": token, "nama": s["nama"], "kelas": s["kelas"], "attempts": attempts,
           "show_scores": st["show_scores"] == "1"}
    if st["show_scores"] == "1":
        out["submission"] = {"id": sid, "token": token, "exam_id": exam_id, "nama": s["nama"], "kelas": s["kelas"],
                             "score": result["total"], "attempts": attempts, "created_at": ts, "updated_at": ts,
                             "result": result}
    return out


@route("POST", "/api/results")
def api_results(req):
    tokens = [str(t) for t in (req.json().get("tokens") or [])][:50]
    st = settings()
    rows = get_store().select("submissions", where=[("token", "in", tokens)]) if tokens else []
    by = {r["token"]: r for r in rows}
    out = []
    for t in tokens:
        row = by.get(t)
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
def api_login(req):
    if not _pin():
        raise ApiError(503, "ADMIN_PIN belum diatur di Vercel (Settings → Environment Variables).")
    db = get_store()
    rec = None
    try:
        rows = db.select("login_fails", where=[("ip", "eq", req.ip)])
        rec = rows[0] if rows else None
    except store_mod.StoreError:
        pass
    if rec and rec["count"] >= 5 and now() - rec["ts"] < 60:
        raise ApiError(429, "Terlalu banyak percobaan. Tunggu 1 menit.")
    pin = str(req.json().get("pin", ""))
    if hmac.compare_digest(pin.encode(), _pin().encode()):
        try:
            db.delete("login_fails", [("ip", "eq", req.ip)])
        except store_mod.StoreError:
            pass
        return {"token": make_token()}
    count = rec["count"] + 1 if rec and now() - rec["ts"] < 60 else 1
    try:
        db.upsert("login_fails", [{"ip": req.ip, "count": count, "ts": now()}], "ip")
    except store_mod.StoreError:
        pass
    time.sleep(0.6)
    raise ApiError(403, "PIN salah.")


@route("POST", "/api/admin/logout", admin=True)
def api_logout(req):
    return {"ok": True}


def _kelas_filter(req):
    kelas = req.query.get("kelas") or ""
    if kelas.startswith("tingkat:"):
        names = sorted({s["kelas"] for s in roster() if s["tingkat"] == kelas[8:]})
        return [("kelas", "in", names)]
    if kelas:
        return [("kelas", "eq", kelas)]
    return []


def _students_in(req):
    kelas = req.query.get("kelas") or ""
    tingkat = set(settings()["tingkat"].split(","))
    rs = roster()
    if kelas.startswith("tingkat:"):
        return [s for s in rs if s["tingkat"] == kelas[8:]]
    if kelas:
        return [s for s in rs if s["kelas"] == kelas]
    return [s for s in rs if s["tingkat"] in tingkat]


def _exam_id(req):
    return req.query.get("exam") or settings()["active_exam"]


@route("GET", "/api/admin/overview", admin=True)
def api_overview(req):
    st = settings(force=True)
    groups = class_groups()
    return {"mode": "online", "settings": {k: v for k, v in st.items()},
            "urls": [], "roster_count": sum(len(g["siswa"]) for g in groups),
            "kelas": [{"kelas": c["kelas"], "tingkat": c["tingkat"], "jumlah": len(c["siswa"])} for c in groups],
            "exams": [{"id": e["id"], "title": e["title"]} for e in exams.EXAMS.values()],
            "rubric": exams.EXAMS[st["active_exam"]]["rubric"], "active_runs": 0, "python": PY_VERSION,
            "pin_from_env": True}


@route("GET", "/api/admin/submissions", admin=True)
def api_subs(req):
    rows = get_store().select(
        "submissions", "id,nama,kelas,nis,score,attempts,updated_at,ip,meta",
        [("exam_id", "eq", _exam_id(req))] + _kelas_filter(req))
    out = []
    for r in rows:
        meta = jl(r.get("meta"), {})
        out.append({"id": r["id"], "nama": r["nama"], "kelas": r["kelas"], "nis": r["nis"], "score": r["score"],
                    "sections": meta.get("sections", {}), "attempts": r["attempts"], "updated_at": r["updated_at"],
                    "flags": meta.get("flags", []), "ip": r["ip"]})
    out.sort(key=lambda x: (natural_key(x["kelas"]), x["nama"].lower()))
    return {"items": out}


@route("GET", "/api/admin/submission/(\\d+)", admin=True)
def api_sub_detail(req, sid):
    db = get_store()
    rows = db.select("submissions", where=[("id", "eq", int(sid))])
    if not rows:
        raise ApiError(404, "Data tidak ditemukan.")
    r = rows[0]
    d = student_view(r, include_code=True)
    d.update({"nis": r["nis"], "ip": r["ip"], "device": r["device"], "note": r["note"] or "",
              "override": jl(r["override"], {}), "evidence": jl(r["evidence"], {})})
    d["history"] = db.select("attempts", "id,score,ip,created_at,code", [("submission_id", "eq", r["id"])],
                             order=("id", "desc"))
    others = db.select("submissions", "id,nama,kelas,code", [("exam_id", "eq", r["exam_id"]), ("id", "neq", r["id"])])
    me = grader.normalized_code(r["code"] or "")
    sims = []
    for o in others:
        oc = grader.normalized_code(o["code"] or "")
        if not me or not oc or min(len(me), len(oc)) / max(len(me), len(oc)) < 0.8:
            continue
        sm = difflib.SequenceMatcher(None, me, oc, autojunk=False)
        if sm.quick_ratio() < 0.8:
            continue
        v = sm.ratio()
        if v >= 0.8:
            sims.append({"id": o["id"], "nama": o["nama"], "kelas": o["kelas"], "ratio": round(v, 3)})
    d["similar"] = sorted(sims, key=lambda x: -x["ratio"])[:8]
    return d


@route("POST", "/api/admin/submission/(\\d+)/override", admin=True)
def api_override(req, sid):
    db = get_store()
    rows = db.select("submissions", where=[("id", "eq", int(sid))])
    if not rows:
        raise ApiError(404, "Data tidak ditemukan.")
    r = rows[0]
    b = req.json()
    ov = {}
    for k, v in (b.get("override") or {}).items():
        if k in grader.ITEMS and v is not None and v != "":
            v = float(v)
            v = int(v) if v.is_integer() else v
            if not 0 <= v <= grader.ITEMS[k]["max"]:
                raise ApiError(400, f"Skor {grader.ITEMS[k]['aspek']} harus 0–{grader.ITEMS[k]['max']}.")
            ov[k] = v
    result = grader.rescore(jl(r["result"]), ov)
    db.update("submissions", {"override": dumps(ov), "note": str(b.get("note", ""))[:2000], "result": dumps(result),
                              "meta": make_meta(result, jl(r["evidence"], {}), jl(r["explain"], {})),
                              "score": result["total"]}, [("id", "eq", r["id"])])
    return {"ok": True, "score": result["total"]}


def _regrade(row):
    ex = exams.EXAMS[row["exam_id"]]
    ev = jl(row["evidence"], {})
    explain = jl(row["explain"], {})
    result = run_grade(ex, row["code"], explain, ev)
    ov = jl(row["override"], {})
    if ov:
        result = grader.rescore(result, ov)
    get_store().update("submissions", {"result": dumps(result), "meta": make_meta(result, ev, explain),
                                       "score": result["total"]}, [("id", "eq", row["id"])])
    return result["total"]


@route("POST", "/api/admin/submission/(\\d+)/regrade", admin=True)
def api_regrade(req, sid):
    rows = get_store().select("submissions", where=[("id", "eq", int(sid))])
    if not rows:
        raise ApiError(404, "Data tidak ditemukan.")
    return {"score": _regrade(rows[0])}


@route("POST", "/api/admin/regrade-all", admin=True)
def api_regrade_all(req):
    rows = get_store().select("submissions", where=[("exam_id", "eq", _exam_id(req))] + _kelas_filter(req))
    start = now()
    done = 0
    for r in rows:
        if now() - start > 45:  # batas waktu fungsi serverless; ulangi tombol bila belum selesai
            raise ApiError(504, f"{done} dari {len(rows)} dinilai ulang sebelum waktu habis. Tekan sekali lagi, atau pilih satu kelas.")
        _regrade(r)
        done += 1
    return {"count": done}


@route("DELETE", "/api/admin/submission/(\\d+)", admin=True)
def api_delete(req, sid):
    db = get_store()
    db.delete("attempts", [("submission_id", "eq", int(sid))])
    db.delete("submissions", [("id", "eq", int(sid))])
    return {"ok": True}


@route("GET", "/api/admin/analytics", admin=True)
def api_analytics(req):
    st = settings()
    kkm = float(st["kkm"])
    db = get_store()
    rows = db.select("submissions", "id,nama,kelas,score,meta", [("exam_id", "eq", _exam_id(req))] + _kelas_filter(req))
    students = _students_in(req)
    scores = [r["score"] for r in rows if r["score"] is not None]
    hist = [0] * 10
    for s in scores:
        hist[min(int(s // 10), 9)] += 1
    item_tot, issues = {}, {}
    names = {"batasan": "Memakai if/for/while/def", "error": "Program error saat diuji",
             "tanpa-bukti": "Tanpa bukti eksekusi", "penjelasan-kosong": "Penjelasan kosong"}
    for r in rows:
        meta = jl(r.get("meta"), {})
        for k, v in (meta.get("items") or {}).items():
            item_tot[k] = item_tot.get(k, 0) + v
        for f in meta.get("flags", []):
            if f in names:
                issues[names[f]] = issues.get(names[f], 0) + 1
    n = len(rows)
    per_item = []
    for k, it in grader.ITEMS.items():
        avg = item_tot.get(k, 0) / n if n else 0
        per_item.append({"key": k, "no": it["no"], "aspek": it["aspek"], "max": it["max"], "avg": round(avg, 2),
                         "pct": round(avg / it["max"] * 100, 1) if n else 0})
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
    pairs = []
    if rows:
        codes = db.select("submissions", "id,nama,kelas,code", [("exam_id", "eq", _exam_id(req))] + _kelas_filter(req))
        groups = {}
        for r in codes:
            groups.setdefault(r["kelas"] if len(codes) > 150 else "all", []).append(r)
        for g in groups.values():
            pairs += similarity_pairs(g)
    return {
        "kkm": kkm, "students": len(students), "submitted": n,
        "avg": round(statistics.mean(scores), 1) if scores else None,
        "median": round(statistics.median(scores), 1) if scores else None,
        "max": max(scores) if scores else None, "min": min(scores) if scores else None,
        "stdev": round(statistics.pstdev(scores), 1) if len(scores) > 1 else None,
        "tuntas": sum(1 for s in scores if s >= kkm), "hist": hist, "per_item": per_item, "per_class": per_class,
        "issues": sorted(([k, v] for k, v in issues.items()), key=lambda x: -x[1]),
        "similar": sorted(pairs, key=lambda p: -p["ratio"])[:30], "active_runs": 0,
    }


def _rekap(req):
    exam_id = _exam_id(req)
    kelas = req.query.get("kelas") or ""
    kkm = float(settings()["kkm"])
    rows = get_store().select("submissions", "id,siswa_id,score,note,updated_at,meta",
                              [("exam_id", "eq", exam_id)] + _kelas_filter(req))
    by_sid = {r["siswa_id"]: r for r in rows}
    out = []
    for s in sorted(_students_in(req), key=lambda s: (natural_key(s["kelas"]), s["nama"].lower())):
        r = by_sid.get(s["id"])
        score = r["score"] if r else None
        out.append({"nis": s["nis"], "nama": s["nama"], "kelas": s["kelas"], "score": score,
                    "nilai": round(score) if score is not None else None, "predikat": predikat(score, kkm),
                    "status": "Sudah" if r else "Belum", "items": (jl(r.get("meta"), {}).get("items", {}) if r else {}),
                    "sub_id": r["id"] if r else None, "waktu": r["updated_at"] if r else None,
                    "note": r["note"] if r else ""})
    return exam_id, kelas, out, kkm


@route("GET", "/api/admin/rekap", admin=True)
def api_rekap(req):
    _, _, out, kkm = _rekap(req)
    return {"rows": out, "kkm": kkm}


@route("GET", "/api/admin/export", admin=True)
def api_export(req):
    exam_id, kelas, rows, kkm = _rekap(req)
    ex = exams.EXAMS[exam_id]
    keys = list(grader.ITEMS.keys())
    head = ["No", "NIS", "Nama", "Kelas", "Status", "Nilai", "Predikat"] + \
        [f"{grader.ITEMS[k]['no']}. {grader.ITEMS[k]['aspek']} ({grader.ITEMS[k]['max']})" for k in keys] + \
        ["Waktu kumpul", "Catatan guru"]
    data = []
    for i, r in enumerate(rows, 1):
        waktu = dt.datetime.fromtimestamp(r["waktu"], dt.timezone(dt.timedelta(hours=7))).strftime("%d-%m-%Y %H:%M") if r["waktu"] else ""
        data.append([i, r["nis"], r["nama"], r["kelas"], r["status"], r["nilai"], r["predikat"]] +
                    [r["items"].get(k) for k in keys] + [waktu, r["note"]])
    label = (kelas.replace("tingkat:", "Tingkat ") if kelas else "Semua").replace(" ", "_")
    fname = f"Nilai_{ex['title'].replace(' ', '_')}_{label}"
    if req.query.get("format", "xlsx") == "xlsx":
        try:
            import openpyxl
            from openpyxl.styles import Alignment, Font, PatternFill
            from openpyxl.utils import get_column_letter
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Rekap Nilai"
            wib = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
            ws.append([f"Rekap Nilai Ujian Praktik Informatika — {ex['title']}"])
            ws.append([f"Kelas: {label.replace('_', ' ')}   ·   KKM {kkm:g}   ·   Diunduh {wib:%d-%m-%Y %H:%M}"])
            ws.append([])
            ws.append(head)
            for row in data:
                ws.append(row)
            ws["A1"].font = Font(bold=True, size=13)
            for c in range(1, len(head) + 1):
                cell = ws.cell(row=4, column=c)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="1F2937")
                cell.alignment = Alignment(wrap_text=True, vertical="center")
            ws.row_dimensions[4].height = 45
            for i, w in enumerate([5, 11, 32, 12, 9, 7, 9] + [11] * len(keys) + [17, 30], 1):
                ws.column_dimensions[get_column_letter(i)].width = w
            ws.freeze_panes = ws.cell(row=5, column=4)
            for r_i, row in enumerate(data, 5):
                if row[5] is not None and row[5] < kkm:
                    ws.cell(row=r_i, column=6).font = Font(bold=True, color="B91C1C")
            bio = io.BytesIO()
            wb.save(bio)
            return Raw(bio.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       {"Content-Disposition": f'attachment; filename="{fname}.xlsx"'})
        except ImportError:
            pass
    sio = io.StringIO()
    w = csv.writer(sio, delimiter=";")
    w.writerow(head)
    for row in data:
        w.writerow(["" if v is None else v for v in row])
    return Raw(("﻿" + sio.getvalue()).encode("utf-8"), "text/csv; charset=utf-8",
               {"Content-Disposition": f'attachment; filename="{fname}.csv"'})


@route("POST", "/api/admin/settings", admin=True)
def api_settings(req):
    b = req.json()
    for k in ("exam_open", "show_scores", "allow_resubmit"):
        if k in b:
            save_setting(k, "1" if b[k] else "0")
    if "kkm" in b:
        try:
            k = float(b["kkm"])
            if not 0 <= k <= 100:
                raise ValueError
            save_setting("kkm", f"{k:g}")
        except (TypeError, ValueError):
            raise ApiError(400, "KKM harus angka 0–100.")
    if "tingkat" in b:
        t = [x for x in b["tingkat"] if x in ("X", "XI", "XII")]
        if not t:
            raise ApiError(400, "Pilih minimal satu tingkat.")
        save_setting("tingkat", ",".join(t))
    if "active_exam" in b and b["active_exam"] in exams.EXAMS:
        save_setting("active_exam", b["active_exam"])
    if b.get("regen_code"):
        save_setting("exam_code", "".join(secrets.choice(CODE_ALPHABET) for _ in range(5)))
    elif "exam_code" in b:
        code = str(b["exam_code"]).strip().upper()
        if code and not re.fullmatch(r"[A-Z0-9]{3,12}", code):
            raise ApiError(400, "Kode ujian 3–12 huruf/angka (kosongkan untuk menonaktifkan).")
        save_setting("exam_code", code)
    if b.get("new_pin"):
        raise ApiError(400, "PIN versi online diatur lewat variabel ADMIN_PIN di Vercel, bukan dari sini.")
    return {"ok": True, "settings": dict(settings(force=True))}


# ---------------------------------------------------------------------------
# Impor daftar siswa
# ---------------------------------------------------------------------------
SHEETS = {"X": (1, 2, 3), "XI": (1, 2, 5), "XII": (1, 2, 6)}  # (kolom NIS, nama, kelas) per sheet rombel


def _sid(nis, nama, kelas):
    return hashlib.sha1((nis or f"{nama}|{kelas}").encode("utf-8")).hexdigest()[:10]  # sama dengan tools/import_siswa.py


def parse_xlsx(raw):
    try:
        import openpyxl
    except ImportError:
        raise ApiError(400, "Pustaka openpyxl tidak tersedia di server. Unggah siswa.json hasil tools/import_siswa.py.")
    try:
        wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True, read_only=True)
    except Exception:
        raise ApiError(400, "Berkas Excel tidak bisa dibaca.")
    out, seen = [], set()
    for sheet, (ci_nis, ci_nama, ci_kelas) in SHEETS.items():
        if sheet not in wb.sheetnames:
            continue
        for row in wb[sheet].iter_rows(min_row=3, values_only=True):
            if len(row) <= max(ci_nis, ci_nama, ci_kelas) or not row[ci_nama] or not row[ci_kelas]:
                continue
            nama = " ".join(str(row[ci_nama]).split())
            kelas = " ".join(str(row[ci_kelas]).split())
            nis = row[ci_nis]
            nis = str(int(nis)) if isinstance(nis, (int, float)) else (str(nis).strip() if nis else "")
            sid = _sid(nis, nama, kelas)
            if sid in seen:
                continue
            seen.add(sid)
            out.append({"id": sid, "nis": nis, "nama": nama, "kelas": kelas, "tingkat": sheet})
    return out


def parse_json_roster(text):
    try:
        d = json.loads(text)
    except Exception:
        raise ApiError(400, "Berkas JSON tidak valid.")
    lst = d.get("siswa") if isinstance(d, dict) else d
    if not isinstance(lst, list):
        raise ApiError(400, "Format siswa.json tidak dikenali.")
    out, seen = [], set()
    for s in lst:
        try:
            nama, kelas = " ".join(str(s["nama"]).split()), " ".join(str(s["kelas"]).split())
            tingkat = str(s.get("tingkat") or kelas.split(" ")[0].rstrip("0123456789"))
            nis = str(s.get("nis") or "")
            sid = str(s.get("id") or _sid(nis, nama, kelas))
        except (KeyError, AttributeError, TypeError):
            continue
        if sid in seen or not nama or not kelas:
            continue
        seen.add(sid)
        out.append({"id": sid, "nis": nis, "nama": nama, "kelas": kelas, "tingkat": tingkat})
    return out


@route("POST", "/api/admin/siswa", admin=True)
def api_import_siswa(req):
    b = req.json()
    kind, payload = b.get("kind"), b.get("data", "")
    if kind == "xlsx":
        try:
            lst = parse_xlsx(base64.b64decode(payload))
        except ValueError:
            raise ApiError(400, "Data berkas rusak.")
    elif kind == "json":
        lst = parse_json_roster(payload)
    else:
        raise ApiError(400, "Jenis berkas tidak dikenal.")
    if not lst:
        raise ApiError(400, "Tidak ada siswa yang terbaca. Periksa sheet X / XI / XII dan kolom nama & kelas.")
    db = get_store()
    db.delete("siswa", [("id", "neq", "__none__")])
    for i in range(0, len(lst), 400):
        db.insert("siswa", lst[i:i + 400])
    classes = {s["kelas"] for s in lst}
    return {"ok": True, "siswa": len(lst), "kelas": len(classes)}
