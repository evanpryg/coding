# PyLab Online (Vercel + Supabase)

Versi **online** PyLab. Versi jaringan lokal tetap ada dan tidak berubah fungsinya di folder [`../pylab`](../pylab).

| | Offline / LAN (`pylab/`) | Online (`pylab-online/`) |
|---|---|---|
| Python siswa dijalankan di | laptop guru (server) | **peramban siswa** (Pyodide, Python 3.14) |
| Penilaian rubrik | server guru | fungsi serverless Vercel (Python) |
| Data nilai | SQLite di laptop guru | **Supabase** (PostgreSQL) |
| PIN admin | disimpan di database, bisa diganti di web | variabel lingkungan `ADMIN_PIN` |
| Akses siswa | alamat IP laptop guru (1 jaringan) | tautan `https://....vercel.app` dari mana saja |
| Batasan keamanan | sandbox + job object Windows | sandbox di peramban; penilai di Linux |

Siswa mengerjakan di peramban, jadi **Python-nya tidak membebani server**: ratusan siswa bisa menjalankan program
bersamaan. Server hanya dipakai saat mengumpulkan (penilaian ±1–3 detik) dan membuka halaman guru.

## Pasang (sekali, ±15 menit)

### 1. Supabase (database gratis)
1. Buat akun & proyek baru di <https://supabase.com> (pilih wilayah terdekat, mis. Singapore).
2. **SQL Editor → New query**, tempel seluruh isi [`schema.sql`](schema.sql), lalu **Run**.
3. **Project Settings → API** (atau *API Keys*): salin **Project URL** dan **service_role / secret key**.
   Kunci ini **rahasia**: hanya dimasukkan ke Vercel, jangan ke Git atau chat.

### 2. Vercel
1. Unggah repo ini ke GitHub (sudah), lalu di <https://vercel.com> pilih **Add New → Project** dan impor repo.
2. **Root Directory: `pylab-online`**. **Framework Preset: Other**. Build/Output dibiarkan kosong.
3. **Environment Variables** (Production):

   | Nama | Isi |
   |---|---|
   | `ADMIN_PIN` | PIN halaman guru (6+ karakter, bebas angka/huruf) |
   | `SUPABASE_URL` | Project URL dari langkah 1 |
   | `SUPABASE_SERVICE_KEY` | service_role / secret key dari langkah 1 |
   | `SESSION_SECRET` | *(opsional)* teks acak panjang untuk menandatangani sesi admin |

4. **Deploy**. Setelah selesai, buka `https://<proyek>.vercel.app/api/health`. Hasil yang benar:
   `"ok": true`, `"pin_set": true`, `"db": {"ok": true}`. Jika ada yang salah, pesannya tertulis di situ.

### 3. Siapkan ujian
1. Buka `https://<proyek>.vercel.app/#/admin`, masuk dengan `ADMIN_PIN`.
2. **Pengaturan → Daftar siswa → Unggah** `ROMBEL 2026-2027.xlsx` (atau `siswa.json`). Daftar siswa disimpan di
   Supabase, **bukan** di repo.
3. **Pengaturan → Kode ujian**: kode 5 karakter dibuat otomatis. Tulis di papan tulis; siswa memasukkannya sekali
   saat menekan *Kumpulkan*. Tanpa kode, orang yang tahu tautan bisa melihat daftar nama siswa dan mengumpulkan.
4. Bagikan tautan ke siswa. Menu Compiler tidak butuh nama atau kode.

Mengubah `ADMIN_PIN`/kunci: ubah di Vercel → *Settings → Environment Variables* → **Redeploy**.

## Menjalankan di komputer sendiri (uji)

```
python pylab-online/dev_server.py        # http://localhost:3000, PIN uji 123456, SQLite di pylab-online/.dev/
python pylab-online/tests/test_api.py    # uji API (SQLite di memori)
python pylab-online/tests/test_shared.py # salinan modul bersama masih sama dengan ../pylab
```

## Memperbarui penilai

`api/_lib/shared/{grader,sandbox,exams}.py` adalah **salinan** dari `pylab/`. Setelah mengubah rubrik atau penilai
di `pylab/`, jalankan `python pylab-online/tools/sync_shared.py` lalu commit. `tests/test_shared.py` memberi tahu
bila lupa.

## Yang perlu diketahui

* **Belum diuji langsung di Vercel/Supabase** (butuh akun Anda). Yang sudah diuji: seluruh API dengan SQLite,
  bentuk permintaan REST ke Supabase (URL, header, paginasi), dan Python/Pyodide di peramban. Lakukan uji coba kecil
  dengan 1–2 siswa sebelum ujian sungguhan; `/api/health` membantu mendiagnosis.
* **Bukti hasil program** (aspek B, 5 poin) dikirim oleh peramban siswa sehingga *tidak terverifikasi*; di versi
  LAN server yang merekam sendiri. Jawaban tetap dinilai ulang di server (kode dijalankan dengan data uji), hanya
  aspek bukti yang berpegang pada laporan siswa. Penanda "tanpa bukti" tetap tampil di tabel guru.
* **Pyodide ± 13 MB** diunduh sekali per siswa lalu di-*cache* peramban. Kelas dengan Wi-Fi lambat: biarkan siswa
  membuka halaman 1–2 menit sebelum mulai.
* Peramban lama (tanpa `SharedArrayBuffer`) tidak bisa menjalankan `input()`; pakai Chrome/Edge/Firefox terbaru.
* Program dihentikan otomatis bila berjalan >15 detik (bukan menunggu input) atau mengeluarkan >256 ribu karakter.
* Nilai ulang massal dibatasi ±45 detik per permintaan (batas fungsi serverless); tekan lagi atau pilih satu kelas.
* Paket gratis Supabase *dijeda* setelah 1 minggu tanpa aktivitas; buka sebelum hari ujian.
