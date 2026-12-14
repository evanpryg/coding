"""Penilaian otomatis studi kasus "Event Budget Planner" sesuai rubrik.

Rubrik (total 100):
  A. Program Python           85  (analisis kode + menjalankan dengan data uji)
  B. Bukti hasil program       5  (pengganti screenshot: jalannya program terakhir di mode ujian)
  C. Penjelasan singkat       10  (heuristik kata kunci; guru dapat mengoreksi)

Semua skor otomatis dapat dikoreksi guru di halaman admin.
"""
import ast
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tokenize

from sandbox import FIELD_ORDER, match_field

APP_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX = os.path.join(APP_DIR, "sandbox.py")

TEST_VALUES = {
    "nama": "Seminar Pendidikan", "peserta": "100", "konsumsi": "25000", "dekorasi": "500000",
    "perlengkapan": "750000", "dokumentasi": "300000", "transportasi": "450000", "dana": "5000000",
}
FIELD_LABEL = {
    "nama": "nama kegiatan", "peserta": "jumlah peserta", "konsumsi": "biaya konsumsi per peserta",
    "dekorasi": "biaya dekorasi", "perlengkapan": "biaya perlengkapan", "dokumentasi": "biaya dokumentasi",
    "transportasi": "biaya transportasi", "dana": "dana tersedia",
}
NUMERIC = [f for f in FIELD_ORDER if f != "nama"]
ALL6 = {"peserta", "konsumsi", "dekorasi", "perlengkapan", "dokumentasi", "transportasi"}
EXPECT = {"konsumsi_total": 2500000, "total": 4500000, "per_peserta": 45000, "sisa": 500000}

# key, nomor rubrik, aspek, skor maks, level skor yang sah, kriteria
RUBRIC = [
    {"key": "A", "title": "Program Python (.py)", "max": 85, "items": [
        {"key": "variabel", "no": 1, "aspek": "Variabel", "max": 10, "levels": [0, 5, 10],
         "kriteria": "10: semua data disimpan dalam variabel bernama jelas · 5: sebagian data tidak disimpan dalam variabel atau namanya tidak jelas · 0: tidak memakai variabel."},
        {"key": "input", "no": 2, "aspek": "Input data", "max": 15, "levels": [0, 4, 8, 12, 15],
         "kriteria": "Memakai input() untuk 8 data. 15: 8 data · 12: 6–7 data · 8: 4–5 data · 4: 1–3 data · 0: tidak ada."},
        {"key": "konversi", "no": 3, "aspek": "Konversi tipe data", "max": 10, "levels": [0, 5, 10],
         "kriteria": "10: jumlah peserta dan semua biaya dikonversi ke int/float dengan benar, nama kegiatan tetap str · 5: sebagian benar · 0: tidak ada konversi."},
        {"key": "hit_konsumsi", "no": 4, "aspek": "Perhitungan: total biaya konsumsi", "max": 6, "levels": [0, 3, 6],
         "kriteria": "Jumlah peserta × biaya konsumsi. 6: benar · 3: rumus benar, hasil salah · 0: salah/tidak ada."},
        {"key": "hit_total", "no": 4, "aspek": "Perhitungan: total pengeluaran", "max": 6, "levels": [0, 3, 6],
         "kriteria": "6: benar · 3: rumus benar, hasil salah · 0: salah/tidak ada."},
        {"key": "hit_perpeserta", "no": 4, "aspek": "Perhitungan: biaya per peserta", "max": 6, "levels": [0, 3, 6],
         "kriteria": "6: benar · 3: rumus benar, hasil salah · 0: salah/tidak ada."},
        {"key": "hit_sisa", "no": 4, "aspek": "Perhitungan: sisa dana", "max": 6, "levels": [0, 3, 6],
         "kriteria": "6: benar · 3: rumus benar, hasil salah · 0: salah/tidak ada."},
        {"key": "laporan", "no": 5, "aspek": "Laporan output", "max": 16, "levels": [0, 4, 8, 12, 16],
         "kriteria": "Memuat 7 unsur dengan print(). 16: 7 unsur, berlabel dan tertata · 12: 5–6 unsur · 8: 3–4 unsur · 4: 1–2 unsur · 0: tidak ada. Hiasan tidak dinilai."},
        {"key": "berjalan", "no": 6, "aspek": "Program berjalan", "max": 5, "levels": [0, 2, 5],
         "kriteria": "5: berjalan sampai selesai tanpa kesalahan · 2: berjalan tetapi ada kesalahan kecil · 0: tidak dapat dijalankan."},
        {"key": "batasan", "no": 7, "aspek": "Batasan materi", "max": 5, "levels": [0, 5],
         "kriteria": "5: hanya materi Bab 3, tanpa percabangan, perulangan, maupun fungsi buatan sendiri · 0: memakai salah satunya."},
    ]},
    {"key": "B", "title": "Bukti Hasil Program", "max": 5, "items": [
        {"key": "bukti", "no": 8, "aspek": "Bukti eksekusi (pengganti screenshot)", "max": 5, "levels": [0, 2, 5],
         "kriteria": "5: program versi terakhir dijalankan dengan data pengujian dan laporan tampil lengkap · 2: hanya sebagian · 0: tidak ada."},
    ]},
    {"key": "C", "title": "Penjelasan Singkat", "max": 10, "items": [
        {"key": "jelas_variabel", "no": 9, "aspek": "Penjelasan variabel", "max": 3, "levels": [0, 1, 3],
         "kriteria": "3: menjelaskan fungsi variabel dengan contoh dari programnya · 1: kurang tepat · 0: tidak ada."},
        {"key": "jelas_tipe", "no": 10, "aspek": "Penjelasan tipe data", "max": 3, "levels": [0, 1, 3],
         "kriteria": "3: menyebut tipe data yang dipakai (str, int/float) beserta alasannya · 1: kurang tepat · 0: tidak ada."},
        {"key": "jelas_operator", "no": 11, "aspek": "Penjelasan operator", "max": 4, "levels": [0, 2, 4],
         "kriteria": "4: menjelaskan operator aritmetika yang dipakai (+, *, /, -) pada perhitungannya · 2: sebagian · 0: tidak ada."},
    ]},
]
ITEMS = {it["key"]: it for sec in RUBRIC for it in sec["items"]}


# ---------------------------------------------------------------------------
# Utilitas angka
# ---------------------------------------------------------------------------
_NUM_RE = re.compile(r"\d[\d.,]*\d|\d")


def numbers_in(text):
    """Semua tafsiran angka pada teks (mendukung 2.500.000 / 2,500,000 / 2500000.0)."""
    out = set()
    for t in _NUM_RE.findall(text or ""):
        cands = []
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
            cands.append(t.replace(".", ""))
        if re.fullmatch(r"\d{1,3}(\.\d{3})+,\d+", t):
            cands.append(t.replace(".", "").replace(",", "."))
        if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", t):
            cands.append(t.replace(",", ""))
        cands.append(t)
        cands.append(t.replace(",", "."))
        for c in cands:
            try:
                out.add(float(c))
            except ValueError:
                pass
    return out


def rp(n):
    return f"{n:,}".replace(",", ".")


def has_num(text, value):
    return any(abs(v - value) < 0.51 for v in numbers_in(text))


# ---------------------------------------------------------------------------
# Analisis statis
# ---------------------------------------------------------------------------
CONV = {"int", "float"}
PASS_THROUGH = {"int", "float", "str", "eval", "round", "abs"}


def _parents(tree):
    for node in ast.walk(tree):
        for ch in ast.iter_child_nodes(node):
            ch._pl_parent = node


def _const_str(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return (_const_str(node.left) or "") + (_const_str(node.right) or "")
    return ""


def _is_call(node, names):
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in names


def _ordered_statements(tree):
    stmts = [n for n in ast.walk(tree) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))]
    return sorted(stmts, key=lambda n: (n.lineno, n.col_offset))


class Static:
    def __init__(self, code):
        self.code = code
        self.tree = ast.parse(code)
        _parents(self.tree)
        self._collect_inputs()
        self._forbidden()
        self._assignments()

    # -- input() ---------------------------------------------------------
    def _collect_inputs(self):
        self.inputs = []
        for node in ast.walk(self.tree):
            if not _is_call(node, {"input"}):
                continue
            prompt = _const_str(node.args[0]) if node.args else ""
            convs, target, cur = [], None, node
            while hasattr(cur, "_pl_parent"):
                p = cur._pl_parent
                if _is_call(p, PASS_THROUGH) and cur in p.args:
                    convs.append(p.func.id)
                    cur = p
                    continue
                if isinstance(p, ast.Attribute) and p.value is cur and isinstance(getattr(p, "_pl_parent", None), ast.Call):
                    cur = p._pl_parent
                    continue
                if isinstance(p, ast.Assign) and p.value is cur:
                    t = p.targets[0]
                    target = t.id if isinstance(t, ast.Name) else None
                elif isinstance(p, ast.AnnAssign) and p.value is cur and isinstance(p.target, ast.Name):
                    target = p.target.id
                elif isinstance(p, ast.NamedExpr) and p.value is cur:
                    target = p.target.id
                break
            conv = next((c for c in convs if c in CONV), None) or ("eval" if "eval" in convs else None)
            self.inputs.append({"line": node.lineno, "col": node.col_offset, "prompt": prompt, "target": target,
                                "conv": conv, "converted_to_str": "str" in convs and not conv})
        self.inputs.sort(key=lambda i: (i["line"], i["col"]))
        used = set()
        for inp in self.inputs:
            f = match_field(inp["prompt"] + " " + (inp["target"] or ""), used)
            if f:
                used.add(f)
            inp["field"] = f

    def hints(self):
        return {str(i["line"]): i["target"] or "" for i in self.inputs}

    def apply_dynamic_fields(self, dyn_inputs):
        """Samakan pemetaan field dengan hasil eksekusi (berdasarkan baris + urutan)."""
        by_line = {}
        for d in dyn_inputs:
            by_line.setdefault(d.get("line"), []).append(d.get("field"))
        for inp in self.inputs:
            lst = by_line.get(inp["line"])
            if lst:
                inp["field"] = lst.pop(0)

    # -- konstruksi terlarang ------------------------------------------
    def _forbidden(self):
        found = []
        kinds = [
            ((ast.If, ast.IfExp, ast.Match), "percabangan"),
            ((ast.For, ast.While, ast.AsyncFor, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp), "perulangan"),
            ((ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef), "fungsi/kelas buatan sendiri"),
        ]
        for node in ast.walk(self.tree):
            for types, label in kinds:
                if isinstance(node, types):
                    found.append({"jenis": label, "line": getattr(node, "lineno", None),
                                  "node": type(node).__name__})
        self.forbidden = sorted(found, key=lambda f: f["line"] or 0)
        self.imports = sorted({a.name.split(".")[0] for n in ast.walk(self.tree) if isinstance(n, ast.Import) for a in n.names}
                              | {n.module.split(".")[0] for n in ast.walk(self.tree) if isinstance(n, ast.ImportFrom) and n.module})
        self.prints = sum(1 for n in ast.walk(self.tree) if _is_call(n, {"print"}))

    # -- variabel & rumus ----------------------------------------------
    def _assignments(self):
        self.field_vars = {f: set() for f in FIELD_ORDER}
        for inp in self.inputs:
            if inp["target"] and inp["field"]:
                self.field_vars[inp["field"]].add(inp["target"])
        self.assigned = []  # nama variabel yang diberi nilai (urut)
        self.const_assign = {}
        self.sym = {}
        self.later_conv = {}
        for st in _ordered_statements(self.tree):
            if isinstance(st, ast.Assign):
                targets = [t.id for t in st.targets if isinstance(t, ast.Name)]
                value = st.value
            elif isinstance(st, ast.AnnAssign):
                targets = [st.target.id] if isinstance(st.target, ast.Name) and st.value is not None else []
                value = st.value
            else:  # AugAssign
                targets = [st.target.id] if isinstance(st.target, ast.Name) else []
                value = st.value
            for t in targets:
                if t not in self.assigned:
                    self.assigned.append(t)
            # alias / konversi belakangan:  x = int(y)  atau  x = y
            src = None
            if isinstance(st, ast.AugAssign):
                pass
            elif _is_call(value, PASS_THROUGH) and value.args and isinstance(value.args[0], ast.Name):
                src = value.args[0].id
                if value.func.id in CONV:
                    self.later_conv[src] = value.func.id
            elif isinstance(value, ast.Name):
                src = value.id
            if src:
                for f, vs in self.field_vars.items():
                    if src in vs:
                        for t in targets:
                            vs.add(t)
            if any(_is_call(n, {"input"}) for n in ast.walk(value)):
                continue
            s = self.symbolic(value)
            for t in targets:
                if isinstance(st, ast.AugAssign):
                    self.sym[t] = self.sym.get(t, frozenset()) | s
                else:
                    self.sym[t] = s
                if isinstance(value, ast.Constant) and isinstance(value.value, (int, float)):
                    self.const_assign[t] = value.value
        # konversi belakangan pada pemanggilan inline, mis. print(int(x) * 2)
        for node in ast.walk(self.tree):
            if _is_call(node, CONV) and node.args and isinstance(node.args[0], ast.Name):
                self.later_conv.setdefault(node.args[0].id, node.func.id)

    def field_of_var(self, name):
        for f, vs in self.field_vars.items():
            if name in vs:
                return f
        return None

    def symbolic(self, expr):
        if expr is None:
            return frozenset()
        if isinstance(expr, ast.Name):
            f = self.field_of_var(expr.id)
            if f:
                return frozenset({f})
            return self.sym.get(expr.id, frozenset())
        out = set()
        for ch in ast.iter_child_nodes(expr):
            if isinstance(ch, ast.expr):
                out |= self.symbolic(ch)
        return frozenset(out)

    def formulas(self):
        res = {"konsumsi": False, "total": False, "per_peserta": False, "sisa": False}
        for node in ast.walk(self.tree):
            if isinstance(node, ast.BinOp):
                l, r = self.symbolic(node.left), self.symbolic(node.right)
                both = l | r
                if isinstance(node.op, ast.Mult) and {"peserta", "konsumsi"} <= both:
                    res["konsumsi"] = True
                if isinstance(node.op, ast.Add) and ALL6 <= both:
                    res["total"] = True
                if isinstance(node.op, (ast.Div, ast.FloorDiv)) and ALL6 <= l and "peserta" in r:
                    res["per_peserta"] = True
                if isinstance(node.op, ast.Sub) and "dana" in l and ALL6 <= r:
                    res["sisa"] = True
            elif _is_call(node, {"sum"}):
                if ALL6 <= self.symbolic(node):
                    res["total"] = True
        for node in ast.walk(self.tree):  # total += ...
            if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add) and isinstance(node.target, ast.Name):
                if ALL6 <= self.sym.get(node.target.id, frozenset()):
                    res["total"] = True
        return res

    def literal_numbers(self):
        return {n.value for n in ast.walk(self.tree) if isinstance(n, ast.Constant)
                and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)}


UNCLEAR_RE = re.compile(r"^(?:[a-z]{1,2}|(?:var|data|nilai|angka|input|inp|temp|tmp|hasil|bil|num|x|y|z|a|b|c|n|v)_?\d+|[a-z]\d*|var|data|tmp|temp)$", re.I)


def unclear_name(name):
    return len(name) <= 2 or bool(UNCLEAR_RE.match(name))


# ---------------------------------------------------------------------------
# Eksekusi dengan data uji
# ---------------------------------------------------------------------------
def run_with_test_data(code, hints, job_assign=None, timeout=10):
    work = tempfile.mkdtemp(prefix="grade_")
    try:
        with open(os.path.join(work, "main.py"), "w", encoding="utf-8") as f:
            f.write(code)
        with open(os.path.join(work, "grade.json"), "w", encoding="utf-8") as f:
            json.dump({"values": TEST_VALUES, "hints": hints}, f)
        flags = 0
        if os.name == "nt":
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
        # Lingkungan bersih: kode siswa tidak boleh bisa membaca variabel lingkungan (mis. kunci database di server online)
        keep = ("PATH", "SYSTEMROOT", "SystemRoot", "WINDIR", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL")
        env = {k: os.environ[k] for k in keep if k in os.environ}
        proc = subprocess.Popen([sys.executable, "-I", "-u", SANDBOX, "grade", work], cwd=work,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                creationflags=flags, env=env)
        if job_assign:
            job_assign(proc)
        timed_out = False
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, err = proc.communicate()
            timed_out = True
        report = None
        rp = os.path.join(work, "__report__.json")
        if os.path.exists(rp):
            try:
                with open(rp, encoding="utf-8") as f:
                    report = json.load(f)
            except Exception:
                report = None
        stderr = err.decode("utf-8", "replace")[-4000:]
        if report is None:
            report = {"completed": False, "segments": [], "inputs": [], "globals": {},
                      "error": {"type": "Timeout" if timed_out else "Crash",
                                "msg": "Waktu habis (program terlalu lama / menunggu)" if timed_out else "Program berhenti mendadak",
                                "line": None}}
        report["stderr"] = stderr
        report["timed_out"] = timed_out
        return report
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ---------------------------------------------------------------------------
# Penilaian
# ---------------------------------------------------------------------------
def _item(key, score, notes, tips=None, auto_note=None):
    it = ITEMS[key]
    return {"key": key, "score": score, "max": it["max"], "notes": notes, "tips": tips or [], "flag": auto_note}


def _transcript(segments):
    parts = []
    for s in segments:
        if s[0] == "out":
            parts.append(s[1])
        else:
            parts.append(s[1] + s[2] + "\n")
    return "".join(parts)


def grade(code, explain=None, evidence=None, job_assign=None):
    explain = explain or {}
    items = {}
    info = {"syntax_error": None, "run": None, "forbidden": [], "imports": []}

    try:
        st = Static(code)
    except SyntaxError as e:
        st = None
        info["syntax_error"] = {"line": e.lineno, "msg": e.msg}
    except Exception as e:  # noqa: BLE001
        st = None
        info["syntax_error"] = {"line": None, "msg": str(e)}

    if st is None:
        return _grade_unparseable(code, explain, evidence, info)

    report = run_with_test_data(code, st.hints(), job_assign)
    st.apply_dynamic_fields(report.get("inputs", []))
    st._assignments()  # hitung ulang dengan pemetaan field hasil eksekusi
    segs = report.get("segments", [])
    output = "".join(s[1] for s in segs if s[0] == "out")
    lines = [ln for ln in output.splitlines() if ln.strip()]
    err = report.get("error")
    info["run"] = {"completed": report.get("completed"), "error": err, "transcript": _transcript(segs)[:20000],
                   "inputs": report.get("inputs", []), "stderr": report.get("stderr", ""),
                   "timed_out": report.get("timed_out")}
    info["forbidden"] = st.forbidden
    info["imports"] = st.imports
    input_vars = {v for vs in st.field_vars.values() for v in vs}

    # 2. Input data -------------------------------------------------------
    n_in = len(st.inputs)
    covered = sorted({i["field"] for i in st.inputs if i["field"]}, key=FIELD_ORDER.index)
    missing = [f for f in FIELD_ORDER if f not in covered]
    sc = 15 if n_in >= 8 else 12 if n_in >= 6 else 8 if n_in >= 4 else 4 if n_in >= 1 else 0
    notes = [f"Ditemukan {n_in} pemanggilan input()."]
    tips = []
    if n_in < 8:
        if missing:
            notes.append("Data yang belum diminta lewat input(): " + ", ".join(FIELD_LABEL[f] for f in missing) + ".")
        tips.append("Minta ke-8 data (nama kegiatan, jumlah peserta, konsumsi/peserta, dekorasi, perlengkapan, dokumentasi, transportasi, dana tersedia) dengan input().")
    items["input"] = _item("input", sc, notes, tips)

    # 1. Variabel ---------------------------------------------------------
    stored = [i for i in st.inputs if i["target"]]
    not_stored = [i for i in st.inputs if not i["target"]]
    data_vars = [v for v in st.assigned]
    unclear = [v for v in data_vars if unclear_name(v)]
    notes, tips = [], []
    if not st.assigned:
        sc = 0
        notes.append("Program tidak menyimpan data ke dalam variabel.")
        tips.append("Simpan setiap data ke variabel, contoh: jumlah_peserta = int(input(\"Jumlah peserta: \"))")
    else:
        notes.append(f"{len(st.assigned)} variabel dipakai: " + ", ".join(st.assigned[:14]) + (" …" if len(st.assigned) > 14 else ""))
        stored_fields = {i["field"] for i in stored if i["field"]}
        ok_all = not not_stored and len(stored_fields) >= 8 and not unclear
        if len(stored_fields) < 8 and not not_stored:
            notes.append(f"Baru {len(stored_fields)} dari 8 data yang disimpan dalam variabel.")
        if not_stored:
            notes.append(f"{len(not_stored)} input() tidak disimpan ke variabel (baris " + ", ".join(str(i['line']) for i in not_stored) + ").")
        if unclear:
            notes.append("Nama variabel kurang jelas: " + ", ".join(unclear[:8]) + ".")
            tips.append("Gunakan nama yang menjelaskan isi, mis. biaya_dekorasi, total_pengeluaran, sisa_dana.")
        sc = 10 if ok_all else 5
        if ok_all:
            notes.append("Semua data disimpan dalam variabel bernama jelas.")
    items["variabel"] = _item("variabel", sc, notes, tips)

    # 3. Konversi ---------------------------------------------------------
    notes, tips = [], []
    num_inputs = [i for i in st.inputs if i["field"] in NUMERIC]
    converted, wrong_eval, not_conv = [], [], []
    for i in num_inputs:
        c = i["conv"] or (st.later_conv.get(i["target"]) if i["target"] else None)
        if c in CONV:
            converted.append(i)
        elif c == "eval":
            wrong_eval.append(i)
        else:
            not_conv.append(i)
    name_inputs = [i for i in st.inputs if i["field"] == "nama"]
    name_bad = any((i["conv"] in CONV) or (i["target"] and st.later_conv.get(i["target"]) in CONV) for i in name_inputs)
    if len(converted) >= 7 and not name_bad and not wrong_eval:
        sc = 10
        notes.append("Jumlah peserta dan semua biaya dikonversi ke int/float; nama kegiatan tetap str.")
    elif converted or wrong_eval:
        sc = 5
        notes.append(f"{len(converted)} dari 7 data angka dikonversi dengan int()/float().")
        if not_conv:
            notes.append("Belum dikonversi: " + ", ".join(FIELD_LABEL.get(i["field"], "?") + f" (baris {i['line']})" for i in not_conv) + ".")
        if wrong_eval:
            notes.append("Memakai eval() — gunakan int() atau float() untuk konversi.")
        if name_bad:
            notes.append("Nama kegiatan ikut dikonversi ke angka, seharusnya tetap str.")
        tips.append("Bungkus input angka dengan int(): biaya_dekorasi = int(input(\"Biaya dekorasi: \"))")
    else:
        sc = 0
        notes.append("Tidak ada konversi tipe data — input() selalu menghasilkan str sehingga tidak bisa dihitung.")
        tips.append("Gunakan int() atau float() pada input angka.")
    items["konversi"] = _item("konversi", sc, notes, tips)

    # 4. Perhitungan ------------------------------------------------------
    forms = st.formulas()
    gl = report.get("globals", {})
    computed_vals = [(k, v) for k, v in gl.items() if isinstance(v, (int, float)) and k not in input_vars]
    lits = st.literal_numbers()
    str_lits = [n.value for n in ast.walk(st.tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    op_types = {"konsumsi": ast.Mult, "total": ast.Add, "per_peserta": (ast.Div, ast.FloorDiv), "sisa": ast.Sub}

    def val_ok(expected, label_words, unique=True):
        if any(abs(v - expected) < 0.51 for _, v in computed_vals):
            return True
        return any(has_num(ln, expected) and (unique or any(w in ln.lower() for w in label_words)) for ln in lines)

    calc_specs = [
        ("hit_konsumsi", "konsumsi", EXPECT["konsumsi_total"], ("konsumsi",), True,
         "total biaya konsumsi", "total_konsumsi = jumlah_peserta * biaya_konsumsi"),
        ("hit_total", "total", EXPECT["total"], ("total", "pengeluaran"), True,
         "total pengeluaran", "total_pengeluaran = total_konsumsi + biaya_dekorasi + biaya_perlengkapan + biaya_dokumentasi + biaya_transportasi"),
        ("hit_perpeserta", "per_peserta", EXPECT["per_peserta"], ("per", "tiap", "setiap", "rata"), True,
         "biaya per peserta", "biaya_per_peserta = total_pengeluaran / jumlah_peserta"),
        ("hit_sisa", "sisa", EXPECT["sisa"], ("sisa", "kembali", "lebih", "saldo"), False,
         "sisa dana", "sisa_dana = dana_tersedia - total_pengeluaran"),
    ]
    for key, fkey, expected, words, unique, label, example in calc_specs:
        notes, tips, flag = [], [], None
        formula = forms[fkey]
        correct = val_ok(expected, words, unique)
        hard = expected in lits or float(expected) in lits or any(has_num(x, expected) for x in str_lits)
        if not any(isinstance(n, ast.BinOp) and isinstance(n.op, op_types[fkey]) for n in ast.walk(st.tree)):
            hard = hard or correct
        if correct and formula:
            sc = 6
            notes.append(f"Rumus {label} benar dan hasilnya tepat ({rp(expected)}).")
        elif correct and hard and not formula:
            sc = 0
            notes.append(f"Hasil {label} tampak ditulis langsung sebagai angka, bukan dihitung dengan operator.")
            tips.append("Hitung dengan operator: " + example)
        elif correct:
            sc = 6
            notes.append(f"Hasil {label} tepat ({rp(expected)}).")
            flag = "Rumus tidak dikenali otomatis — mohon cek manual."
        elif formula:
            sc = 3
            notes.append(f"Rumus {label} sudah ada, tetapi hasilnya dengan data uji tidak sama dengan {rp(expected)}.")
            tips.append("Periksa urutan input, konversi tipe data, dan variabel yang dipakai di rumus.")
        else:
            sc = 0
            notes.append(f"Perhitungan {label} tidak ditemukan atau salah.")
            tips.append("Contoh: " + example)
        items[key] = _item(key, sc, notes, tips, flag)

    # 5. Laporan output ---------------------------------------------------
    notes, tips = [], []
    low_out = output.lower()
    comp_vals = {"konsumsi": (EXPECT["konsumsi_total"], 25000), "dekorasi": (500000,), "perlengkapan": (750000,),
                 "dokumentasi": (300000,), "transportasi": (450000,)}
    comp_found = [k for k, vals in comp_vals.items() if any(has_num(output, v) for v in vals)]
    sisa_lines = [ln for ln in lines if has_num(ln, 500000)]
    unsur = {
        "Nama kegiatan": "seminar pendidikan" in low_out,
        "Jumlah peserta": any(has_num(ln, 100) for ln in lines),
        "Rincian tiap komponen": len(comp_found) == 5,
        "Total pengeluaran": has_num(output, EXPECT["total"]),
        "Biaya per peserta": has_num(output, EXPECT["per_peserta"]),
        "Dana tersedia": has_num(output, 5000000),
        "Sisa dana": any("sisa" in ln.lower() for ln in sisa_lines) or len(sisa_lines) >= 2,
    }
    n_unsur = sum(unsur.values())
    labeled = all(re.search(r"[A-Za-z]{3,}", ln) for ln in lines if _NUM_RE.search(ln)) if lines else False
    if st.prints == 0:
        sc = 0
        notes.append("Tidak ada print() untuk menampilkan laporan.")
    else:
        if n_unsur == 7:
            sc = 16 if labeled else 12
        else:
            sc = 12 if n_unsur >= 5 else 8 if n_unsur >= 3 else 4 if n_unsur >= 1 else 0
        notes.append(f"{n_unsur} dari 7 unsur laporan tampil.")
        miss = [k for k, v in unsur.items() if not v]
        if miss:
            notes.append("Belum tampil/benar: " + ", ".join(miss) + ".")
            if "Rincian tiap komponen" in miss:
                notes.append("Komponen rincian yang tampil: " + (", ".join(comp_found) if comp_found else "tidak ada") + ".")
            tips.append("Tampilkan seluruh unsur laporan sesuai contoh output pada soal, masing-masing dengan label.")
        if n_unsur == 7 and not labeled:
            notes.append("Beberapa angka tampil tanpa label keterangan.")
            tips.append("Beri label pada setiap baris, mis. print(\"Sisa dana :\", sisa_dana).")
    items["laporan"] = _item("laporan", sc, notes, tips)

    # 6. Program berjalan -------------------------------------------------
    notes, tips = [], []
    if report.get("completed") and not err:
        sc = 5
        notes.append("Program berjalan sampai selesai dengan data uji tanpa kesalahan.")
    elif err and (output.strip() or report.get("inputs")):
        sc = 2
        notes.append(f"Program berhenti dengan kesalahan {err.get('type')}" + (f" di baris {err['line']}" if err.get("line") else "") + f": {err.get('msg')}")
        tips.append(explain_error(err))
    else:
        sc = 0
        notes.append("Program tidak dapat dijalankan" + (f": {err.get('type')} — {err.get('msg')}" if err else "."))
        if err:
            tips.append(explain_error(err))
    items["berjalan"] = _item("berjalan", sc, notes, [t for t in tips if t])

    # 7. Batasan ----------------------------------------------------------
    notes, tips = [], []
    if st.forbidden:
        sc = 0
        kinds = {}
        for f in st.forbidden:
            kinds.setdefault(f["jenis"], []).append(str(f["line"]))
        for k, ls in kinds.items():
            notes.append(f"Memakai {k} (baris {', '.join(ls)}).")
        tips.append("Studi kasus ini hanya boleh memakai variabel, input, konversi, operator, dan print — tanpa if/for/while/def.")
    else:
        sc = 5
        notes.append("Tidak memakai percabangan, perulangan, maupun fungsi buatan sendiri.")
    if st.imports:
        notes.append("Catatan: memakai import " + ", ".join(st.imports) + ".")
    items["batasan"] = _item("batasan", sc, notes, tips)

    # B & C ---------------------------------------------------------------
    items["bukti"] = grade_evidence(evidence, code)
    items.update(grade_explanations(explain, st.assigned))
    return finalize(items, info)


def _grade_unparseable(code, explain, evidence, info):
    items = {}
    se = info["syntax_error"]
    where = f" baris {se['line']}" if se.get("line") else ""
    base_note = f"Kode tidak dapat dibaca Python (SyntaxError{where}: {se['msg']})."
    n_in = len(re.findall(r"\binput\s*\(", code))
    for key in ITEMS:
        if ITEMS[key]["no"] <= 7:
            items[key] = _item(key, 0, [base_note], ["Perbaiki kesalahan penulisan kode terlebih dahulu, lalu jalankan ulang."])
    sc = 15 if n_in >= 8 else 12 if n_in >= 6 else 8 if n_in >= 4 else 4 if n_in >= 1 else 0
    items["input"] = _item("input", sc, [f"Ditemukan {n_in} input() (dibaca tanpa menjalankan kode)."],
                           [], "Dinilai dari teks kode karena ada SyntaxError — mohon cek manual.")
    if re.search(r"^\s*[A-Za-z_]\w*\s*=", code, re.M):
        items["variabel"] = _item("variabel", 5, ["Ada variabel, tetapi program tidak dapat dibaca utuh."], [],
                                  "Dinilai dari teks kode — mohon cek manual.")
    if re.search(r"\b(int|float)\s*\(", code):
        items["konversi"] = _item("konversi", 5, ["Ada konversi int()/float(), tetapi program tidak dapat dibaca utuh."], [],
                                  "Dinilai dari teks kode — mohon cek manual.")
    items["berjalan"] = _item("berjalan", 0, [base_note], [explain_error({"type": "SyntaxError", "msg": se["msg"], "line": se.get("line")})])
    if not re.search(r"\b(if|for|while|def|lambda)\b", code):
        items["batasan"] = _item("batasan", 5, ["Tidak terlihat percabangan/perulangan/fungsi buatan."], [],
                                 "Dinilai dari teks kode — mohon cek manual.")
    items["bukti"] = grade_evidence(evidence, code)
    names = re.findall(r"^\s*([A-Za-z_]\w*)\s*=", code, re.M)
    items.update(grade_explanations(explain, names))
    return finalize(items, info)


def grade_evidence(ev, code):
    notes, tips = [], []
    if not ev or not ev.get("exists"):
        return _item("bukti", 0, ["Belum ada bukti program dijalankan di mode ujian."],
                     ["Jalankan program di halaman ujian dan masukkan data pengujian dari soal sebelum mengumpulkan."])
    typed = [str(x) for x in ev.get("inputs", [])]
    matched = []
    for f, v in TEST_VALUES.items():
        if f == "nama":
            if any(v.lower() in t.lower() for t in typed):
                matched.append(f)
        elif any(has_num(t, float(v)) for t in typed):
            matched.append(f)
    out = ev.get("output", "")
    report_ok = has_num(out, EXPECT["total"]) and has_num(out, EXPECT["sisa"])
    ok_run = ev.get("completed") and not ev.get("error")
    same = ev.get("same_code")
    flag = None if ev.get("verified", True) else "Bukti dikirim dari peramban (server sempat dimulai ulang) — mohon cek."
    if same and len(matched) == 8 and report_ok and ok_run:
        notes.append("Program versi terakhir dijalankan dengan seluruh data pengujian dan laporan tampil lengkap.")
        return _item("bukti", 5, notes, [], flag)
    notes.append("Program sudah dijalankan, tetapi buktinya belum lengkap:")
    if not same:
        notes.append("• kode diubah setelah terakhir dijalankan.")
    if len(matched) < 8:
        miss = [FIELD_LABEL[f] for f in TEST_VALUES if f not in matched]
        notes.append("• data pengujian belum dipakai: " + ", ".join(miss) + ".")
    if not ok_run:
        notes.append("• program berhenti karena kesalahan / tidak selesai.")
    elif not report_ok:
        notes.append("• laporan total pengeluaran / sisa dana belum tampil dengan benar.")
    tips.append("Jalankan ulang versi terakhir dengan data uji dari soal, tunggu sampai laporan tampil, lalu kumpulkan.")
    return _item("bukti", 2, notes, tips, flag)


def grade_explanations(explain, var_names):
    items = {}
    flag = "Dinilai otomatis dari kata kunci — guru dapat mengoreksi."
    # Variabel
    t = (explain.get("variabel") or "").strip()
    low = t.lower()
    used = [v for v in dict.fromkeys(var_names) if len(v) >= 3 and re.search(r"(?<![\w])" + re.escape(v.lower()) + r"(?![\w])", low)]
    if len(t) < 8:
        items["jelas_variabel"] = _item("jelas_variabel", 0, ["Penjelasan variabel belum diisi."],
                                        ["Jelaskan fungsi variabel dan beri contoh nama variabel dari programmu."], flag)
    elif len(used) >= 2 and len(t) >= 30:
        items["jelas_variabel"] = _item("jelas_variabel", 3, ["Menjelaskan variabel dengan contoh dari program: " + ", ".join(used[:6]) + "."], [], flag)
    else:
        items["jelas_variabel"] = _item("jelas_variabel", 1, ["Penjelasan ada, tetapi kurang contoh variabel dari programmu" + (f" (ditemukan: {', '.join(used)})" if used else "") + "."],
                                        ["Sebutkan minimal dua variabel dari programmu beserta kegunaannya."], flag)
    # Tipe data
    t = (explain.get("tipe") or "").strip()
    low = t.lower()
    has_str = bool(re.search(r"\bstr\b|string|teks", low))
    has_num_t = bool(re.search(r"\bint\b|integer|\bfloat\b|bilangan|desimal|angka", low))
    reason = bool(re.search(r"karena|agar|supaya|sebab|sehingga|untuk|digunakan|dipakai|bisa dihitung|dapat dihitung", low))
    if len(t) < 8:
        items["jelas_tipe"] = _item("jelas_tipe", 0, ["Penjelasan tipe data belum diisi."],
                                    ["Sebutkan tipe data str dan int/float yang dipakai beserta alasannya."], flag)
    elif has_str and has_num_t and reason:
        items["jelas_tipe"] = _item("jelas_tipe", 3, ["Menyebut tipe str dan int/float beserta alasannya."], [], flag)
    else:
        miss = []
        if not has_str:
            miss.append("tipe str (untuk nama kegiatan)")
        if not has_num_t:
            miss.append("tipe int/float (untuk angka)")
        if not reason:
            miss.append("alasan pemakaiannya")
        items["jelas_tipe"] = _item("jelas_tipe", 1, ["Penjelasan tipe data kurang lengkap: belum menyebut " + ", ".join(miss) + "."],
                                    ["Contoh: nama kegiatan memakai str karena berupa teks; biaya memakai int karena akan dihitung."], flag)
    # Operator
    t = (explain.get("operator") or "").strip()
    low = t.lower()
    ops = {
        "+": bool(re.search(r"\+|tambah|jumlah", low)),
        "*": bool(re.search(r"\*|kali|perkalian|×", low)),
        "/": bool(re.search(r"/|bagi|pembagian|÷", low)),
        "-": bool(re.search(r"\s-\s|\(-\)|'-'|\"-\"|kurang|pengurangan|minus|−", low)),
    }
    n = sum(ops.values())
    if len(t) < 8 or n == 0:
        items["jelas_operator"] = _item("jelas_operator", 0, ["Penjelasan operator belum diisi."] if len(t) < 8 else ["Belum menyebut operator aritmetika yang dipakai."],
                                        ["Jelaskan operator +, *, /, - dan di perhitungan mana masing-masing dipakai."], flag)
    elif n == 4:
        items["jelas_operator"] = _item("jelas_operator", 4, ["Menjelaskan keempat operator (+, *, /, -)."], [], flag)
    else:
        miss = [k for k, v in ops.items() if not v]
        items["jelas_operator"] = _item("jelas_operator", 2, ["Baru menjelaskan sebagian operator; belum: " + " ".join(miss) + "."],
                                        ["Lengkapi penjelasan untuk operator " + " ".join(miss) + "."], flag)
    return items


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


def finalize(items, info, override=None):
    override = override or {}
    sections = []
    total = 0
    for sec in RUBRIC:
        s_items = []
        s_total = 0
        for it in sec["items"]:
            r = dict(items.get(it["key"]) or _item(it["key"], 0, ["Tidak dinilai."]))
            r["auto"] = r["score"]
            if it["key"] in override and override[it["key"]] is not None:
                r["score"] = override[it["key"]]
                r["manual"] = True
            r.update({"no": it["no"], "aspek": it["aspek"], "kriteria": it["kriteria"], "levels": it["levels"]})
            s_items.append(r)
            s_total += r["score"]
        sections.append({"key": sec["key"], "title": sec["title"], "max": sec["max"], "score": s_total, "items": s_items})
        total += s_total
    return {"total": total, "max": 100, "sections": sections, "info": info}


def rescore(result, override):
    """Terapkan koreksi guru pada hasil otomatis yang sudah tersimpan."""
    items = {}
    for sec in result["sections"]:
        for it in sec["items"]:
            d = dict(it)
            d["score"] = d.get("auto", d["score"])
            d.pop("manual", None)
            items[it["key"]] = d
    return finalize(items, result.get("info", {}), override)


def normalized_code(code):
    """Kode tanpa komentar/spasi untuk deteksi kemiripan."""
    try:
        toks = []
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            if tok.type in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
                continue
            toks.append(tok.string.lower())
        return " ".join(toks)
    except Exception:
        return re.sub(r"\s+", " ", re.sub(r"#.*", "", code)).lower()
