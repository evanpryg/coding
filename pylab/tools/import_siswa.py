"""Impor daftar siswa dari file Excel rombel ke data/siswa.json.

Pemakaian:
    python tools/import_siswa.py "F:/ROMBEL 2026-2027.xlsx"

Membaca sheet X, XI, dan XII (kolom nama + kelas). Butuh paket openpyxl
(pip install openpyxl). Server membaca ulang siswa.json saat dinyalakan.
"""
import hashlib
import json
import os
import re
import sys

try:
    import openpyxl
except ImportError:
    sys.exit("Paket openpyxl belum terpasang. Jalankan: pip install openpyxl")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "siswa.json")

# sheet -> (kolom NIS, kolom nama, kolom kelas)  (indeks 0)
SHEETS = {
    "X": (1, 2, 3),
    "XI": (1, 2, 5),
    "XII": (1, 2, 6),
}


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def main(path):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    siswa = []
    seen = set()
    for sheet, (ci_nis, ci_nama, ci_kelas) in SHEETS.items():
        if sheet not in wb.sheetnames:
            print(f"! Sheet {sheet} tidak ditemukan, dilewati")
            continue
        ws = wb[sheet]
        for row in ws.iter_rows(min_row=3, values_only=True):
            if len(row) <= max(ci_nis, ci_nama, ci_kelas):
                continue
            nama, kelas = row[ci_nama], row[ci_kelas]
            if not nama or not kelas:
                continue
            nama = " ".join(str(nama).split())
            kelas = " ".join(str(kelas).split())
            nis = row[ci_nis]
            nis = str(int(nis)) if isinstance(nis, (int, float)) else (str(nis).strip() if nis else "")
            key = nis or f"{nama}|{kelas}"
            if key in seen:
                continue
            seen.add(key)
            sid = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]
            siswa.append({"id": sid, "nis": nis, "nama": nama, "kelas": kelas, "tingkat": sheet})
    siswa.sort(key=lambda s: (["X", "XI", "XII"].index(s["tingkat"]), natural_key(s["kelas"]), s["nama"].lower()))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"sumber": os.path.basename(path), "siswa": siswa}, f, ensure_ascii=False, indent=1)
    kelas = sorted({s["kelas"] for s in siswa}, key=natural_key)
    print(f"OK: {len(siswa)} siswa, {len(kelas)} kelas -> {OUT}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
