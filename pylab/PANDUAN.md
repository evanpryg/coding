# PyLab — Compiler Python & Ujian Praktik (Jaringan Lokal)

Compiler Python berbasis web untuk kelas. Server berjalan di **laptop guru**, siswa cukup membuka alamatnya
di peramban (Chrome/Edge) lewat Wi-Fi/LAN yang sama. Tidak butuh internet dan tidak butuh instalasi di laptop siswa.

## 1. Menjalankan

1. Pastikan laptop guru sudah terpasang **Python 3.8+** (sudah ada: Python 3.15).
2. Klik dua kali **`JALANKAN.bat`**. Jendela hitam menampilkan:
   - `Untuk siswa : http://192.168.x.x:8000` → tulis alamat ini di papan/proyektor.
   - `PIN admin   : xxxxxx` → PIN halaman guru.
3. Biarkan jendela itu terbuka selama pelajaran. Tutup / tekan `Ctrl+C` untuk mematikan.

**Siswa tidak bisa membuka alamatnya?**
- Laptop guru dan siswa harus di jaringan Wi-Fi yang sama.
- Jalankan **`IZINKAN_FIREWALL.bat`** sekali (klik kanan → *Run as administrator*), atau saat Windows
  menampilkan dialog firewall untuk Python, centang **Private networks** → *Allow access*.
- Set jaringan Wi-Fi sekolah di Windows sebagai *Private network*.
- Port lain: `python server.py --port 8080` (sesuaikan juga port di `IZINKAN_FIREWALL.bat`).

Coba dulu dari laptop guru di `http://localhost:8000`.

## 2. Menu untuk siswa

| Menu | Kegunaan |
|---|---|
| **Compiler** | Latihan bebas. Tidak perlu memilih nama. Banyak berkas, tersimpan otomatis di peramban. **Unduh .py** (`Ctrl+S`) menyimpan salinan ke laptop siswa; **Buka** memuat `.py` dari laptop. |
| **Ujian** | Soal *Event Budget Planner*, editor jawaban, konsol, tab **Penjelasan** dan **Rubrik**. Jawaban tersimpan otomatis. **Kumpulkan** → pilih **kelas** dulu, lalu **nama**. |
| **Nilai Saya** | Nilai + rincian per aspek rubrik (apa yang kurang & saran perbaikan) untuk jawaban yang dikumpulkan dari laptop itu. |

Pintasan: `Ctrl+Enter` jalankan · `Ctrl+S` unduh · `Ctrl+/` komentar · `Tab`/`Shift+Tab` indentasi ·
`↑` di konsol memanggil input sebelumnya (memudahkan mengetik ulang data uji).

Saat program meminta `input()`, siswa mengetik langsung di konsol lalu menekan Enter.
Bila ada error, baris yang salah ditandai merah dan muncul penjelasan dalam bahasa Indonesia.

## 3. Penilaian otomatis (sesuai rubrik)

Saat siswa mengumpulkan, server menjalankan programnya dengan **data pengujian dari soal** dan menganalisis kodenya.

| No | Aspek | Cara dinilai |
|---|---|---|
| 1 | Variabel (10) | Setiap `input()` disimpan ke variabel & nama variabel jelas (bukan `a`, `x1`, `data2`). |
| 2 | Input data (15) | Jumlah `input()` → 8:15 · 6–7:12 · 4–5:8 · 1–3:4. |
| 3 | Konversi (10) | 7 data angka memakai `int()`/`float()`, nama kegiatan tetap `str`. |
| 4 | Perhitungan (4×6) | Rumus dikenali dari kode **dan** hasilnya dicek: konsumsi 2.500.000, total 4.500.000, per peserta 45.000, sisa 500.000. Rumus benar tapi hasil salah → 3. Angka ditulis langsung tanpa operator → 0. |
| 5 | Laporan (16) | 7 unsur laporan muncul di output `print()` dan berlabel. Hiasan tidak dinilai. |
| 6 | Program berjalan (5) | Selesai tanpa error → 5 · error setelah sebagian jalan → 2 · tidak bisa jalan → 0. |
| 7 | Batasan materi (5) | Tidak ada `if`/`for`/`while`/`def`/`lambda`/comprehension. |
| 8 | Bukti hasil (5) | **Pengganti screenshot**: tercatat otomatis bila siswa menjalankan program **versi terakhir** di halaman Ujian dengan 8 data uji dan laporan tampil. |
| 9–11 | Penjelasan (10) | Heuristik kata kunci dari tab *Penjelasan* (menyebut variabel dari programnya, `str`/`int`/`float` + alasan, operator `+ * / -`). **Sebaiknya dicek guru.** |

Urutan input siswa boleh berbeda dari soal — pencocokan memakai teks prompt dan nama variabel
(mis. *"Biaya makan per orang"* dikenali sebagai konsumsi). Aspek yang perlu dicek manual diberi penanda **cek** di halaman admin.

## 4. Halaman Admin (PIN)

- **Ringkasan** — terkumpul, rata-rata, median, tertinggi/terendah, jumlah tuntas (KKM), distribusi nilai,
  **capaian per aspek** (urut dari terlemah — bahan remedial), rekap per kelas, temuan umum, dan
  **pasangan kode yang sangat mirip** (indikasi menyontek).
- **Pengumpulan** — daftar jawaban; klik baris untuk melihat **kode siswa**, hasil uji otomatis, penjelasan,
  bukti eksekusi, riwayat pengumpulan, lalu **koreksi skor per aspek** dan beri catatan.
- **Rekap Nilai** — pilih satu kelas → daftar lengkap (yang belum mengumpulkan juga tampil), nilai dibulatkan,
  predikat, **Unduh Excel/CSV**, atau **Salin kolom nilai** untuk langsung ditempel ke aplikasi/excel rapor.
- **Pengaturan** — buka/tutup pengumpulan, tampilkan/sembunyikan nilai ke siswa, izinkan kumpul ulang,
  KKM, tingkat peserta (X/XI/XII), alamat untuk siswa, ganti PIN, nilai ulang semua.

## 5. Keamanan & batas program siswa

Program siswa dijalankan di proses terpisah dengan pembatasan: tidak bisa membuka/menghapus berkas di laptop guru,
menjalankan perintah sistem, mengakses jaringan, atau membuka jendela. Batas per program: **10 detik CPU**
(menunggu input tidak dihitung), **256 MB memori**, keluaran 256 ribu karakter, dan berhenti otomatis bila
5 menit tanpa aktivitas.

## 6. Data & cadangan

- Semua nilai, kode, dan pengaturan: **`data/pylab.db`** — salin berkas ini untuk cadangan.
- Daftar siswa: `data/siswa.json`. Untuk memperbarui dari Excel rombel:
  `python tools/import_siswa.py "F:/ROMBEL 2026-2027.xlsx"` lalu jalankan ulang server.
- Uji penilai: `python tests/test_grader.py`.

## 7. Struktur

```
JALANKAN.bat          peluncur server
server.py             server web + API (hanya pustaka standar Python; openpyxl opsional untuk .xlsx)
sandbox.py            pelaksana kode siswa yang dibatasi
grader.py             penilaian otomatis sesuai rubrik
exams.py              soal ujian (tambahkan ujian baru di sini)
static/               tampilan (HTML/CSS/JS, tanpa internet)
data/                 database & daftar siswa
```
