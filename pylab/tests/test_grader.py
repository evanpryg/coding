"""Uji cepat penilaian otomatis:  python tests/test_grader.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import grader  # noqa: E402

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

print("=" * 40)
print("EVENT BUDGET PLANNER")
print("=" * 40)
print("Nama kegiatan  :", nama_kegiatan)
print("Jumlah peserta :", jumlah_peserta, "orang")
print("RINCIAN PENGELUARAN")
print("* Konsumsi     : Rp", total_konsumsi)
print("* Dekorasi     : Rp", biaya_dekorasi)
print("* Perlengkapan : Rp", biaya_perlengkapan)
print("* Dokumentasi  : Rp", biaya_dokumentasi)
print("* Transportasi : Rp", biaya_transportasi)
print("Total pengeluaran :", total_pengeluaran)
print("Biaya per peserta :", biaya_per_peserta)
print("Dana tersedia     :", dana_tersedia)
print("Sisa dana         :", sisa_dana)
'''

TANPA_KONVERSI = '''
nama = input("Nama kegiatan: ")
peserta = input("Jumlah peserta: ")
konsumsi = input("Biaya konsumsi: ")
dekorasi = input("Biaya dekorasi: ")
total = peserta * konsumsi
print(nama, total)
'''

PAKAI_IF_DAN_FSTRING = '''
a = input()
b = float(input("peserta "))
c = float(input("konsumsi "))
d = float(input("dekorasi "))
e = float(input("perlengkapan "))
f = float(input("dokumentasi "))
g = float(input("transportasi "))
h = float(input("dana "))
tk = b * c
t = tk + d + e + f + g
print(f"Nama {a}")
print(f"Peserta {b}")
print(f"Konsumsi {tk:,.0f} Dekorasi {d:,.0f} Perlengkapan {e:,.0f} Dokumentasi {f:,.0f} Transportasi {g:,.0f}")
print(f"Total {t:,.0f}")
print(f"Per peserta {t // b:,.0f}")
print(f"Dana {h:,.0f}")
if h - t >= 0:
    print(f"Sisa dana {h - t:,.0f}")
'''

HARDCODE = '''
nama = input("Nama kegiatan: ")
print("Nama kegiatan:", nama)
print("Total pengeluaran: 4500000")
total_pengeluaran = 4500000
print("Sisa dana: 500000")
'''

SYNTAX = '''
nama = input("Nama kegiatan: ")
peserta = int(input("Jumlah peserta: ")
print(nama
'''

URUTAN_LAIN = '''
dana = int(input("Masukkan dana yang tersedia: "))
nama_acara = input("Masukkan nama acara: ")
transport = int(input("Biaya transport: "))
peserta = int(input("Banyak orang: "))
makan = int(input("Biaya makan per orang: "))
dekor = int(input("Dekorasi: "))
alat = int(input("Perlengkapan: "))
foto = int(input("Dokumentasi: "))
total_makan = peserta * makan
total = total_makan + dekor
total = total + alat + foto
total += transport
print("Acara", nama_acara, "untuk", peserta, "peserta")
print("Makan", total_makan, "| Dekor", dekor, "| Alat", alat, "| Foto", foto, "| Transport", transport)
print("Total pengeluaran", total)
print("Per peserta", total / peserta)
print("Dana tersedia", dana)
print("Sisa dana", dana - total)
'''

EXPLAIN_BAIK = {
    "variabel": "Variabel dipakai untuk menyimpan data, misalnya jumlah_peserta menyimpan banyak peserta dan total_pengeluaran menyimpan hasil penjumlahan.",
    "tipe": "nama_kegiatan memakai str karena berupa teks, sedangkan biaya memakai int agar bisa dihitung. biaya_per_peserta bertipe float.",
    "operator": "Operator * untuk total konsumsi, + untuk total pengeluaran, / untuk biaya per peserta, dan - untuk sisa dana.",
}
EV_OK = {"exists": True, "same_code": True, "completed": True, "error": None,
         "inputs": ["Seminar Pendidikan", "100", "25000", "500000", "750000", "300000", "450000", "5000000"],
         "output": "Total pengeluaran : 4500000\nSisa dana : 500000\n"}


def show(name, code, explain=None, ev=None):
    r = grader.grade(code, explain or {}, ev)
    print(f"\n=== {name}: {r['total']} ===")
    for sec in r["sections"]:
        for it in sec["items"]:
            print(f"  [{it['score']:>2}/{it['max']:>2}] {it['aspek']}: {' | '.join(it['notes'])}" + (f"  <{it['flag']}>" if it.get("flag") else ""))
    if r["info"].get("run") and r["info"]["run"].get("error"):
        print("  run error:", r["info"]["run"]["error"])
    return r


if __name__ == "__main__":
    r = show("SEMPURNA", SEMPURNA, EXPLAIN_BAIK, EV_OK)
    assert r["total"] == 100, r["total"]
    r = show("TANPA_KONVERSI", TANPA_KONVERSI)
    r = show("PAKAI_IF_DAN_FSTRING", PAKAI_IF_DAN_FSTRING)
    r = show("HARDCODE", HARDCODE)
    r = show("SYNTAX", SYNTAX)
    r = show("URUTAN_LAIN", URUTAN_LAIN, EXPLAIN_BAIK, EV_OK)
    print("\nOK")
