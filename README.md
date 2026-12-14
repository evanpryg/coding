# coding

## PyLab — Compiler Python & Ujian Praktik

Compiler Python berbasis web untuk kelas, dengan menu ujian studi kasus (*Event Budget Planner*),
penilaian otomatis sesuai rubrik, dan halaman admin ber-PIN. Lihat [pylab/PANDUAN.md](pylab/PANDUAN.md).

Ada **dua cara** memakainya:

| | Folder | Cara kerja |
|---|---|---|
| **Offline / jaringan lokal** | [`pylab/`](pylab) | Server Python di laptop guru; siswa membuka `http://IP-laptop:8000`. Menjalankan: `cd pylab` lalu `python server.py` (atau klik `JALANKAN.bat`). |
| **Online (Vercel)** | [`pylab-online/`](pylab-online) | Python berjalan di peramban siswa (Pyodide), nilai tersimpan di Supabase. Lihat [pylab-online/README.md](pylab-online/README.md). |

### Data yang tidak ikut repo
`pylab/data/siswa.json` (daftar siswa) dan `pylab/data/pylab.db` (nilai, kode siswa, PIN admin)
sengaja di-*ignore*. Buat `siswa.json` dari file Excel rombel:

```
python pylab/tools/import_siswa.py "path/ke/ROMBEL.xlsx"
```
