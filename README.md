# coding

## PyLab — Compiler Python & Ujian Praktik

Compiler Python berbasis web untuk kelas, dengan menu ujian studi kasus (*Event Budget Planner*),
penilaian otomatis sesuai rubrik, dan halaman admin ber-PIN. Lihat [pylab/PANDUAN.md](pylab/PANDUAN.md).

Menjalankan (jaringan lokal): `cd pylab` lalu `python server.py` (atau klik `JALANKAN.bat`).

### Data yang tidak ikut repo
`pylab/data/siswa.json` (daftar siswa) dan `pylab/data/pylab.db` (nilai, kode siswa, PIN admin)
sengaja di-*ignore*. Buat `siswa.json` dari file Excel rombel:

```
python pylab/tools/import_siswa.py "path/ke/ROMBEL.xlsx"
```
