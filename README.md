========================================================================
APLIKASI ANALISIS JARINGAN INTERAKSI PROTEIN (PPI) MENGGUNAKAN 
ALGORITMA CLISAT UNTUK PENEMUAN TARGET PROTEIN INTI TUBERKULOSIS
========================================================================

Author  : Yedhit Trisakti Tamma
NIM     : 123220160
Kampus  : Universitas Pembangunan Nasional "Veteran" Yogyakarta
Tahun   : 2026

========================================================================
1. DESKRIPSI SINGKAT
========================================================================
Aplikasi ini adalah perangkat lunak berbasis web untuk menganalisis 
jaringan interaksi protein (Protein-Protein Interaction/PPI). 

Sistem ini berfungsi untuk:
1. Mengambil data interaksi protein dari STRING DB (via File atau API).
2. Membangun graf jaringan dan mencari "Maximum Clique" (kelompok protein 
   yang saling terhubung kuat) menggunakan Algoritma CliSAT.
3. Menampilkan visualisasi jaringan dan evaluasi hasil.

Tujuannya adalah membantu peneliti menemukan kandidat target protein inti 
untuk penyakit Tuberkulosis (TBC).

========================================================================
2. PERSYARATAN SISTEM (SYSTEM REQUIREMENTS)
========================================================================
Sebelum menjalankan program, pastikan komputer memiliki:
- Python versi 3.8 atau terbaru.
- Koneksi Internet (untuk fitur pencarian API Online).

Library Python yang Wajib Diinstall:
- flask
- pandas
- networkx
- matplotlib
- seaborn
- requests
- dll sesuai dengan isi file requirement.txt

Cara Install Library:
Buka Terminal / Command Prompt, lalu ketik:
>> pip install -r requirement.txt

(Atau manual: pip install flask pandas networkx matplotlib seaborn requests)

========================================================================
4. CARA MENJALANKAN PROGRAM
========================================================================
Ikuti langkah berikut untuk memulai aplikasi web:

1. Buka Terminal (CMD / PowerShell / VS Code Terminal).
2. Arahkan direktori ke folder proyek ini.
   Contoh: cd ../KodinganYedhit
3. Jalankan perintah berikut:
   >> python web_app/app.py
4. Tunggu hingga muncul pesan: "Running on http://127.0.0.1:5000"
5. Buka Browser (Chrome/Edge), lalu ketik alamat tersebut.
6. Aplikasi siap digunakan.

========================================================================
5. CARA PENGGUNAAN
========================================================================
Terdapat dua mode analisis:

Mode A: Upload File (Offline)
- Pilih Tab "Upload File".
- Masukkan file dataset berformat .tsv (dari STRING DB).
- Tentukan Threshold (saran: > 0.7).
- Klik "Jalankan Analisis".

Mode B: Cari Online (API)
- Pilih Tab "Cari Online".
- Masukkan nama protein (pisahkan dengan koma).
  Contoh TBC: rpoB, katG, inhA, gyrA
  Contoh Manusia: TLR4, TNF, IFNG
- Pilih Spesies dan Threshold.
- Klik "Cari & Analisis".

========================================================================
6. TROUBLESHOOTING
========================================================================
- Jika muncul "ModuleNotFoundError", pastikan semua library sudah diinstall.
- Jika gambar grafik tidak muncul, pastikan folder 'web_app/static' ada.
- Jika koneksi API gagal, cek koneksi internet Anda atau situs STRING-DB.org.
========================================================================