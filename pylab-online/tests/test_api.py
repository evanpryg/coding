"""Uji API versi online dengan SQLite di memori:  python tests/test_api.py"""
import base64
import io
import json
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "api", "_lib"))
os.environ["ADMIN_PIN"] = "424242"
import app  # noqa: E402
import store  # noqa: E402

app.set_store(store.SqliteStore(":memory:"))

SEMPURNA = '''
nama_kegiatan = input("Nama kegiatan: ")
jumlah_peserta = int(input("Jumlah peserta: "))
biaya_konsumsi = int(input("Biaya konsumsi per peserta: "))
biaya_dekorasi = int(input("Biaya dekorasi: "))
biaya_perlengkapan = int(input("Biaya perlengkapan: "))
biaya_dokumentasi = int(input("Biaya dokumentasi: "))
biaya_transportasi = int(input("Biaya transportasi: "))
dana_tersedia = int(input("Dana yang tersedia: "))
total_konsumsi = jumlah_peserta * biaya_konsumsi
total_pengeluaran = total_konsumsi + biaya_dekorasi + biaya_perlengkapan + biaya_dokumentasi + biaya_transportasi
biaya_per_peserta = total_pengeluaran / jumlah_peserta
sisa_dana = dana_tersedia - total_pengeluaran
print("Nama kegiatan  :", nama_kegiatan)
print("Jumlah peserta :", jumlah_peserta, "orang")
print("* Konsumsi : Rp", total_konsumsi)
print("* Dekorasi : Rp", biaya_dekorasi)
print("* Perlengkapan : Rp", biaya_perlengkapan)
print("* Dokumentasi : Rp", biaya_dokumentasi)
print("* Transportasi : Rp", biaya_transportasi)
print("Total pengeluaran : Rp", total_pengeluaran)
print("Biaya per peserta : Rp", biaya_per_peserta)
print("Dana tersedia : Rp", dana_tersedia)
print("Sisa dana : Rp", sisa_dana)
'''
BAD = 'nama = input("Nama kegiatan: ")\nprint(nama)\nif nama:\n    print("x")\n'
EXPLAIN = {"variabel": "Variabel menyimpan data, contoh jumlah_peserta dan total_pengeluaran menyimpan angka.",
           "tipe": "nama_kegiatan str karena teks, biaya int karena dihitung, biaya_per_peserta float.",
           "operator": "* untuk kali, + untuk jumlah, / untuk bagi, - untuk kurang."}
EV = {"inputs": ["Seminar Pendidikan", "100", "25000", "500000", "750000", "300000", "450000", "5000000"],
      "output": "Total pengeluaran : Rp 4500000\nSisa dana : Rp 500000\n", "completed": True, "error": None, "same_code": True}


def call(method, path, body=None, headers=None, **query):
    raw = json.dumps(body).encode() if body is not None else b""
    status, hd, out = app.handle(app.Request(method, path, {k: str(v) for k, v in query.items()}, headers or {}, raw, "10.0.0.7"))
    if hd.get("Content-Type", "").startswith("application/json"):
        return status, json.loads(out)
    return status, (hd, out)


def ok(cond, msg):
    print(("  ok  " if cond else "  GAGAL ") + msg)
    if not cond:
        raise SystemExit(1)


ROSTER = {"siswa": [
    {"id": "a1", "nis": "1", "nama": "Budi Santoso", "kelas": "X1", "tingkat": "X"},
    {"id": "a2", "nis": "2", "nama": "Citra Lestari", "kelas": "X1", "tingkat": "X"},
    {"id": "a3", "nis": "3", "nama": "Dewi Anggraini", "kelas": "XI A1", "tingkat": "XI"},
]}

print("Kesehatan & pengaturan")
s, d = call("GET", "/api/health")
ok(s == 200 and d["ok"] and d["pin_set"], "health ok")
s, d = call("GET", "/api/info")
ok(d["mode"] == "online" and d["code_required"] and d["exam_open"], "info: kode ujian wajib")
code = app.settings()["exam_code"]
ok(len(code) == 5, f"kode ujian otomatis dibuat ({code})")

print("Admin login & impor siswa")
s, d = call("POST", "/api/admin/login", {"pin": "salah"})
ok(s == 403, "PIN salah ditolak")
s, d = call("GET", "/api/admin/overview")
ok(s == 401, "admin tanpa token ditolak")
s, d = call("POST", "/api/admin/login", {"pin": "424242"})
ok(s == 200 and "." in d["token"], "PIN benar -> token")
T = {"X-Admin-Token": d["token"]}
ok(call("GET", "/api/admin/overview", headers={"X-Admin-Token": d["token"][:-3] + "abc"})[0] == 401, "token dipalsukan ditolak")
s, d = call("POST", "/api/admin/siswa", {"kind": "json", "data": json.dumps(ROSTER)}, T)
ok(s == 200 and d["siswa"] == 3 and d["kelas"] == 2, "impor siswa.json")
s, d = call("POST", "/api/admin/siswa", {"kind": "json", "data": "bukan json"}, T)
ok(s == 400, "JSON rusak ditolak")

print("Akses siswa dengan kode ujian")
s, d = call("GET", "/api/siswa")
ok(s == 403 and d.get("need_code"), "daftar siswa tanpa kode ditolak")
s, d = call("GET", "/api/siswa", headers={"X-Exam-Code": code.lower()})
ok(s == 200 and [k["kelas"] for k in d["kelas"]] == ["X1", "XI A1"] and d["kelas"][0]["siswa"][0]["nama"] == "Budi Santoso", "daftar kelas/siswa (kode tidak peka huruf)")
CODE = {"X-Exam-Code": code}

print("Pengumpulan & penilaian")
body = {"kelas": "X1", "siswa_id": "a1", "code": SEMPURNA, "explain": EXPLAIN, "device": "t", "client_evidence": EV}
ok(call("POST", "/api/exam/event-budget/submit", body)[0] == 403, "submit tanpa kode ditolak")
s, d = call("POST", "/api/exam/event-budget/submit", {**body, "siswa_id": "zzz"}, CODE)
ok(s == 400, "siswa tidak dikenal ditolak")
s, d = call("POST", "/api/exam/event-budget/submit", {**body, "kelas": "X2"}, CODE)
ok(s == 400, "kelas tidak cocok ditolak")
s, d = call("POST", "/api/exam/event-budget/submit", body, CODE)
ok(s == 200 and d["submission"]["score"] == 100, f"jawaban sempurna = {d.get('submission', {}).get('score')}")
tok1 = d["token"]
s, d = call("POST", "/api/exam/event-budget/submit", {**body, "siswa_id": "a2", "code": BAD, "explain": {}, "client_evidence": None}, CODE)
ok(s == 200 and d["submission"]["score"] < 50, f"jawaban buruk = {d['submission']['score']}")
tok2 = d["token"]
s, d = call("POST", "/api/exam/event-budget/submit", {**body, "siswa_id": "a3", "kelas": "XI A1", "code": SEMPURNA.replace("jumlah_peserta", "peserta")}, CODE)
ok(s == 200 and d["submission"]["score"] >= 85, f"variasi nama variabel = {d['submission']['score']}")
s, d = call("POST", "/api/exam/event-budget/submit", {**body, "code": SEMPURNA + "\n# ubah"}, CODE)
ok(s == 200 and d["attempts"] == 2 and d["token"] == tok1, "kumpul ulang menaikkan attempts, token tetap")

print("Nilai siswa")
s, d = call("POST", "/api/results", {"tokens": [tok1, tok2, "palsu"]})
ok(len(d["results"]) == 2 and d["results"][0]["code"], "results by token")

print("Admin: daftar, detail, koreksi, analitik, rekap, ekspor")
s, d = call("GET", "/api/admin/submissions", headers=T)
ok(len(d["items"]) == 3 and set(d["items"][0]["sections"]) == {"A", "B", "C"}, "daftar pengumpulan")
bad = next(i for i in d["items"] if i["nama"] == "Citra Lestari")
ok("batasan" in bad["flags"] and "tanpa-bukti" in bad["flags"], f"penanda {bad['flags']}")
s, det = call("GET", f"/api/admin/submission/{bad['id']}", headers=T)
ok(det["code"] == BAD and len(det["history"]) == 1, "detail + kode siswa")
s, d = call("POST", f"/api/admin/submission/{bad['id']}/override", {"override": {"batasan": 5}, "note": "catatan"}, T)
ok(s == 200 and d["score"] == bad["score"] + 5, "koreksi manual +5")
s, d = call("POST", f"/api/admin/submission/{bad['id']}/override", {"override": {"batasan": 9}}, T)
ok(s == 400, "skor di luar rentang ditolak")
s, d = call("POST", f"/api/admin/submission/{bad['id']}/regrade", {}, T)
ok(s == 200 and d["score"] == bad["score"] + 5, "nilai ulang mempertahankan koreksi")
s, d = call("GET", "/api/admin/analytics", headers=T)
ok(d["submitted"] == 3 and d["students"] == 3 and d["max"] == 100 and len(d["per_item"]) == 14, "analitik")
s, d = call("GET", "/api/admin/analytics", headers=T, kelas="X1")
ok(d["submitted"] == 2 and d["students"] == 2, "analitik per kelas")
s, d = call("GET", "/api/admin/rekap", headers=T, kelas="tingkat:X")
ok(len(d["rows"]) == 2 and d["rows"][0]["nama"] == "Budi Santoso" and d["rows"][0]["nilai"] == 100, "rekap per tingkat")
s, (hd, out) = call("GET", "/api/admin/export", headers=T, kelas="X1", format="xlsx")
ok(s == 200 and out[:2] == b"PK", "ekspor xlsx")
s, (hd, out) = call("GET", "/api/admin/export", headers=T, kelas="X1", format="csv")
ok(b"Budi Santoso" in out and b"Nilai" in out, "ekspor csv")
s, (hd, out) = call("GET", "/api/admin/export", t=T["X-Admin-Token"], kelas="X1", format="csv")
ok(s == 200, "ekspor lewat token di query")

print("Pengaturan")
s, d = call("POST", "/api/admin/settings", {"exam_open": False}, T)
ok(call("POST", "/api/exam/event-budget/submit", body, CODE)[0] == 403, "pengumpulan ditutup")
call("POST", "/api/admin/settings", {"exam_open": True, "allow_resubmit": False}, T)
ok(call("POST", "/api/exam/event-budget/submit", body, CODE)[0] == 409, "kumpul ulang dilarang")
call("POST", "/api/admin/settings", {"allow_resubmit": True, "show_scores": False}, T)
s, d = call("POST", "/api/exam/event-budget/submit", body, CODE)
ok("submission" not in d, "nilai disembunyikan dari siswa")
s, d = call("POST", "/api/results", {"tokens": [tok1]})
ok(d["results"][0].get("hidden"), "results disembunyikan")
s, d = call("POST", "/api/admin/settings", {"new_pin": "111111"}, T)
ok(s == 400, "PIN tidak bisa diganti dari UI online")
s, d = call("POST", "/api/admin/settings", {"exam_code": "uji7"}, T)
ok(app.settings()["exam_code"] == "UJI7", "ganti kode ujian")
call("POST", "/api/admin/settings", {"exam_code": ""}, T)
ok(call("GET", "/api/siswa")[0] == 200, "tanpa kode ujian = terbuka")
s, d = call("DELETE", f"/api/admin/submission/{bad['id']}", headers=T)
ok(len(call("GET", "/api/admin/submissions", headers=T)[1]["items"]) == 2, "hapus pengumpulan")

print("Impor Excel")
import openpyxl  # noqa: E402
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "X"
ws.append(["JUDUL"])
ws.append(["No", "NIS", "NAMA SISWA", "KELAS", "JK"])
ws.append([1, 26130001, "Rafa Prasetio", "X ICP 1", "L"])
ws.append([2, 26130002, "Sari Dewi", "X ICP 1", "P"])
buf = io.BytesIO()
wb.save(buf)
s, d = call("POST", "/api/admin/siswa", {"kind": "xlsx", "data": base64.b64encode(buf.getvalue()).decode()}, T)
ok(s == 200 and d["siswa"] == 2, "impor xlsx")
ok(app.roster()[0]["id"] == app._sid("26130001", "Rafa Prasetio", "X ICP 1"), "ID siswa sama dengan versi lokal")

print("Pembatasan eksekusi: kode siswa tidak boleh membaca variabel lingkungan")
os.environ["SUPABASE_SERVICE_KEY"] = "RAHASIA-123"
res = app.grader.run_with_test_data('import os\nprint("KUNCI=", os.environ.get("SUPABASE_SERVICE_KEY"))\n', {})
out = "".join(x[1] for x in res["segments"] if x[0] == "out")
ok("RAHASIA" not in out and "None" in out, "variabel lingkungan tidak bocor ke kode siswa")

print("Supabase: bentuk permintaan REST")
calls = []


class FakeResp:
    def __init__(self, body=b"[]"):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def read(self):
        return self.body


def fake_urlopen(req, timeout=0):
    calls.append((req.get_method(), req.full_url, dict(req.header_items()), req.data))
    return FakeResp(b'[{"id": 5}]' if req.get_method() == "POST" else b"[]")


store.urllib.request.urlopen = fake_urlopen
sb = store.SupabaseStore("https://abc.supabase.co/", "sb_secret_xyz")
sb.select("submissions", "id,nama", [("exam_id", "eq", "event budget"), ("kelas", "in", ["X 1", 'a"b']), ("id", "neq", 3)],
          order=("id", "desc"))
m, url, hdr, _ = calls[-1]
ok(m == "GET" and url.startswith("https://abc.supabase.co/rest/v1/submissions?select=id,nama&exam_id=eq.event%20budget"), "select: URL & filter eq")
ok('kelas=in.(%22X%201%22,%22a%5C%22b%22)' in url and "id=neq.3" in url and "order=id.desc" in url, "select: filter in/neq/order")
ok(hdr.get("Apikey") == "sb_secret_xyz" and "Authorization" not in hdr, "kunci baru lewat apikey saja")
sb2 = store.SupabaseStore("https://abc.supabase.co", "eyJhbGciOi.jwt.sig")
sb2.select("siswa")
ok(calls[-1][2].get("Authorization") == "Bearer eyJhbGciOi.jwt.sig", "kunci JWT lama memakai Bearer")
ids = sb.insert("submissions", [{"nama": "Ä"}])
m, url, hdr, data = calls[-1]
ok(m == "POST" and hdr.get("Prefer") == "return=representation" and ids == [{"id": 5}] and "Ä".encode() in data, "insert")
sb.upsert("settings", [{"key": "a", "value": "1"}], "key")
m, url, hdr, _ = calls[-1]
ok("on_conflict=key" in url and "merge-duplicates" in hdr.get("Prefer"), "upsert")
sb.update("submissions", {"score": 1}, [("id", "eq", 9)])
ok(calls[-1][0] == "PATCH" and "id=eq.9" in calls[-1][1], "update")
sb.delete("attempts", [("submission_id", "eq", 9)])
ok(calls[-1][0] == "DELETE" and "submission_id=eq.9" in calls[-1][1], "delete")
n = len(calls)
page = [{"id": i} for i in range(1000)]
seq = iter([FakeResp(json.dumps(page).encode()), FakeResp(json.dumps(page[:10]).encode())])
store.urllib.request.urlopen = lambda req, timeout=0: (calls.append((req.get_method(), req.full_url, {}, None)), next(seq))[1]
rows = sb.select("siswa")
ok(len(rows) == 1010 and "offset=1000" in calls[-1][1] and "limit=1000" in calls[n][1], "paginasi 1000 baris")

print("\nSEMUA UJI LULUS")
