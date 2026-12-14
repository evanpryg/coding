"""Definisi ujian. Untuk menambah ujian baru, tambahkan entri di EXAMS dan
sediakan fungsi penilai dengan tanda tangan grade(code, explain, evidence, job_assign)."""
import grader

EVENT_BUDGET_SOAL = """
<section>
  <h3><span class="sec">A</span>Latar Belakang</h3>
  <p>BES SMA Progresif Bumi Shalawat akan menyelenggarakan kegiatan seminar pendidikan. Panitia membutuhkan bantuan
  untuk menghitung estimasi anggaran agar dana yang disiapkan mencukupi seluruh kebutuhan. Buatlah program Python
  sederhana yang membantu panitia menghitung total anggaran kegiatan berdasarkan berbagai komponen pengeluaran.</p>
</section>
<section>
  <h3><span class="sec">B</span>Instruksi Tugas</h3>
  <p>Buat program Python bernama <b>Event Budget Planner</b> yang menerima input:</p>
  <ol class="cols">
    <li>Nama kegiatan</li><li>Jumlah peserta</li><li>Biaya konsumsi per peserta</li><li>Biaya dekorasi</li>
    <li>Biaya perlengkapan</li><li>Biaya dokumentasi</li><li>Biaya transportasi</li><li>Dana yang tersedia</li>
  </ol>
</section>
<section>
  <h3><span class="sec">C</span>Ketentuan Program</h3>
  <ol>
    <li>Menghitung total biaya konsumsi.</li>
    <li>Menghitung total seluruh pengeluaran kegiatan.</li>
    <li>Menghitung estimasi biaya kegiatan per peserta.</li>
    <li>Menghitung sisa dana setelah seluruh pengeluaran.</li>
  </ol>
</section>
<section>
  <h3><span class="sec">D</span>Tampilan Output</h3>
  <p>Laporan anggaran memuat: nama kegiatan, jumlah peserta, rincian setiap komponen pengeluaran, total pengeluaran,
  biaya per peserta, dana yang tersedia, dan sisa dana.</p>
  <div class="sample-label">Contoh tampilan output (data pengujian)</div>
<pre class="sample">========================================
          EVENT BUDGET PLANNER
       SMA Progresif Bumi Shalawat
========================================
Nama kegiatan  : Seminar Pendidikan
Jumlah peserta : 100 orang
----------------------------------------
RINCIAN PENGELUARAN
* Konsumsi     : Rp 2.500.000
* Dekorasi     :   Rp 500.000
* Perlengkapan :   Rp 750.000
* Dokumentasi  :   Rp 300.000
* Transportasi :   Rp 450.000
----------------------------------------
Total pengeluaran : Rp 4.500.000
Biaya per peserta :    Rp 45.000
Dana tersedia     : Rp 5.000.000
Sisa dana         :   Rp 500.000
========================================
     *  *  *  TERIMA KASIH  *  *  *</pre>
  <p class="muted">Hiasan boleh dikreasikan sendiri; pemisah ribuan tidak wajib.</p>
</section>
<section>
  <h3><span class="sec">E</span>Ketentuan Teknis</h3>
  <ol>
    <li>Gunakan variabel untuk menyimpan setiap data.</li>
    <li>Gunakan tipe data yang sesuai.</li>
    <li>Gunakan <code>input()</code> untuk menerima data.</li>
    <li>Gunakan konversi tipe data apabila diperlukan.</li>
    <li>Gunakan operator aritmetika untuk melakukan perhitungan.</li>
    <li>Gunakan <code>print()</code> untuk menampilkan laporan.</li>
    <li>Program harus dapat dijalankan tanpa kesalahan.</li>
  </ol>
  <div class="callout warn"><b>Batasan:</b> gunakan hanya materi Bab 3. <b>Tidak boleh</b> memakai percabangan
  (<code>if</code>), perulangan (<code>for</code>/<code>while</code>), maupun fungsi buatan sendiri (<code>def</code>).</div>
</section>
<section>
  <h3><span class="sec">F</span>Pengujian</h3>
  <p>Jalankan program dan ketik data berikut (angka diketik tanpa titik dan tanpa "Rp"):</p>
  <table class="kv">
    <tr><td>Nama kegiatan</td><td>Seminar Pendidikan</td><td>Dokumentasi</td><td>300000</td></tr>
    <tr><td>Jumlah peserta</td><td>100</td><td>Transportasi</td><td>450000</td></tr>
    <tr><td>Konsumsi/orang</td><td>25000</td><td>Dana tersedia</td><td>5000000</td></tr>
    <tr><td>Dekorasi</td><td>500000</td><td>Perlengkapan</td><td>750000</td></tr>
  </table>
</section>
<section>
  <h3><span class="sec">G</span>Pengumpulan</h3>
  <ol>
    <li><b>Kode program</b> — yang ada di editor saat kamu menekan <i>Kumpulkan</i>.</li>
    <li><b>Bukti hasil program</b> (pengganti screenshot) — tercatat otomatis saat kamu menjalankan program
    versi terakhir dengan data pengujian di atas.</li>
    <li><b>Penjelasan singkat</b> tentang variabel, tipe data, dan operator — isi di tab <i>Penjelasan</i>.</li>
  </ol>
</section>
"""

EVENT_BUDGET_STARTER = '''# =============================================
#  UJIAN PRAKTIK INFORMATIKA - Event Budget Planner
#  Tulis programmu di bawah ini.
# =============================================

'''

EXAMS = {
    "event-budget": {
        "id": "event-budget",
        "title": "Event Budget Planner",
        "subtitle": "Ujian Praktik Informatika · Studi Kasus",
        "mapel": "Informatika (Bab 3)",
        "soal_html": EVENT_BUDGET_SOAL,
        "starter": EVENT_BUDGET_STARTER,
        "test_values": grader.TEST_VALUES,
        "explain_fields": [
            {"key": "variabel", "label": "Variabel",
             "hint": "Jelaskan fungsi variabel dan beri contoh variabel dari programmu (mis. jumlah_peserta menyimpan …)."},
            {"key": "tipe", "label": "Tipe data",
             "hint": "Sebutkan tipe data yang kamu pakai (str, int/float) dan alasan memilihnya."},
            {"key": "operator", "label": "Operator",
             "hint": "Jelaskan operator aritmetika (+, *, /, -) dan di perhitungan mana kamu memakainya."},
        ],
        "rubric": grader.RUBRIC,
        "grade": grader.grade,
    }
}


def public(exam):
    return {k: v for k, v in exam.items() if k != "grade"}
