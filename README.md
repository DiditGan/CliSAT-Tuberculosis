========================================================================
APLIKASI ANALISIS JARINGAN INTERAKSI PROTEIN (PPI) MENGGUNAKAN 
ALGORITMA CLISAT UNTUK PENEMUAN TARGET OBAT TUBERKULOSIS
========================================================================

Author  : [NAMA ABANG]
NIM     : [NIM ABANG]
Kampus  : [NAMA KAMPUS]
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
3. Menampilkan visualisasi jaringan dan evaluasi biologis (Enrichment Analysis).

Tujuannya adalah membantu peneliti menemukan kandidat target obat yang 
potensial untuk penyakit Tuberkulosis (TBC).

========================================================================
2. STRUKTUR FOLDER & FILE
========================================================================
Berikut adalah penjelasan isi dari setiap folder dalam proyek ini:

[TBC_CliSAT_Project/]        <-- Folder Utama
 │
 ├── [data/]                 <-- Tempat penyimpanan data mentah
 │    └── string_interactions.tsv  (Contoh dataset)
 │
 ├── [modules/]              <-- Pustaka (Library) Algoritma Utama
 │    ├── clisat.py          <-- Implementasi Algoritma CliSAT (Branch & Bound)
 │    ├── api_string.py      <-- Modul koneksi ke API STRING DB
 │    └── utils.py           <-- Fungsi bantuan (visualisasi lokal, dll)
 │
 ├── [notebooks/]            <-- Dokumen Eksperimen Data Science
 │    ├── 1_Data_Prep.ipynb  <-- Pembersihan Data
 │    ├── 2_Modeling.ipynb   <-- Uji Coba Algoritma
 │    └── 3_Evaluation.ipynb <-- Evaluasi Performa & Biologis
 │
 ├── [web_app/]              <-- Source Code Aplikasi Web (Flask)
 │    ├── app.py             <-- Server Utama (Backend)
 │    ├── templates/         <-- File HTML (Tampilan Website)
 │    │    ├── index.html    (Halaman Depan/Input)
 │    │    └── result.html   (Halaman Hasil Analisis)
 │    └── static/            <-- Penyimpanan Gambar Hasil & CSS
 │
 ├── requirement.txt        <-- Daftar library Python yang dibutuhkan
 └── README.txt              <-- File panduan ini

========================================================================
3. PERSYARATAN SISTEM (SYSTEM REQUIREMENTS)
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
   Contoh: cd Documents/KodinganYedhit/TBC_CliSAT_Project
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