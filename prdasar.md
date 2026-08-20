# PRD: NUSADATA
## **Bahasa Pemrograman Data Nusantara**
### *Bicara soal Data, Pakai Bahasa Kita Sendiri*

---

| | |
|---|---|
| **Nama Bahasa** | NUSADATA (Nusantara + Data) |
| **Versi Dokumen** | 1.0.0 |
| **Tanggal Dibuat** | 18 Agustus 2026 |
| **Status** | Production-Ready Specification |
| **Target Rilis** | Full Working 2026 |
| **Ekstensi File** | `.nds` (Nusadata) |
| **Dasar Bahasa** | Python 3.12+ |
| **Lisensi** | Open Source — MIT License |
| **Tagline** | *"Data Kita, Bahasa Kita, Masa Depan Kita"* |

---

## Daftar Isi

1. [Executive Summary](#1-executive-summary)
2. [Latar Belakang & Mengapa NUSADATA Harus Ada](#2-latar-belakang--mengapa-nusadata-harus-ada)
3. [Visi, Misi & Jiwa Nasionalisme](#3-visi-misi--jiwa-nasionalisme)
4. [Target Pengguna & Personas](#4-target-pengguna--personas)
5. [Filosofi Syntax NUSADATA](#5-filosofi-syntax-nusadata)
6. [Keyword & Tata Bahasa Lengkap](#6-keyword--tata-bahasa-lengkap)
7. [Arsitektur Teknis](#7-arsitektur-teknis)
8. [Tipe Data](#8-tipe-data)
9. [Variabel & Konstanta](#9-variabel--konstanta)
10. [Operator](#10-operator)
11. [Kontrol Alur (if/else/loop)](#11-kontrol-alur-ifelseloop)
12. [Fungsi (Aksi)](#12-fungsi-aksi)
13. [Objek & Class (Bentuk)](#13-objek--class-bentuk)
14. [Modul & Import (Pake)](#14-modul--import-pake)
15. [Fitur Data: Import & Baca Data](#15-fitur-data-import--baca-data)
16. [Fitur Data: Analisis & statistik](#16-fitur-data-analisis--statistik)
17. [Fitur Data: Visualisasi (Grafik & Chart)](#17-fitur-data-visualisasi-grafik--chart)
18. [Fitur Data: Data Cleaning (Bersih-Bersih)](#18-fitur-data-data-cleaning-bersih-bersih)
19. [Fitur Data: Machine Learning](#19-fitur-data-machine-learning)
20. [Fitur Data: Real-time & Streaming Data](#20-fitur-data-real-time--streaming-data)
21. [Fitur Data: Query Database (SQL-style)](#21-fitur-data-query-database-sql-style)
22. [Fitur Data: Export & Simpan Data](#22-fitur-data-export--simpan-data)
23. [Contoh Program Lengkap (Use Case)](#23-contoh-program-lengkap-use-case)
24. [Perbandingan dengan Python, R, SQL & Excel](#24-perbandingan-dengan-python-r-sql--excel)
25. [Spesifikasi Teknis Lengkap](#25-spesifikasi-teknis-lengkap)
26. [CLI Tools & Cara Install](#26-cli-tools--cara-install)
27. [Panduan "Level SMP" — Mulai dari Nol](#27-panduan-level-smp--mulai-dari-nol)
28. [Roadmap Pengembangan](#28-roadmap-pengembangan)
29. [Metrik Keberhasilan](#29-metriks-keberhasilan)
30. [Risiko & Mitigasi](#30-risiko--mitigasi)
31. [Cheat Sheet Lengkap](#31-cheat-sheet-lengkap)
32. [Glossary & Istilah](#32-glossary--istilah)
33. [Kesimpulan](#33-kesimpulan)

---

# 1. Executive Summary

**NUSADATA** adalah bahasa pemrograman data berbasis Python yang ditulis sepenuhnya dalam **Bahasa Indonesia** dengan gaya komunikasi **Generasi Z** — kasual, langsung, mudah dipahami, tetapi tetap profesional dan powerful.

NUSADATA dirancang khusus untuk menjadi **satu-satunya bahasa pemrograman data** yang dibutuhkan di Indonesia, menggantikan perluasan belajar Python, R, SQL, dan Excel sekaligus.

### Proposisi Nilai Utama

> "Kalau Python itu kayak buku kuliah tebal berbahasa Inggris yang bikin ngantuk, NUSADATA itu kayak ngobrol sama data analyst jago yang jelasin dengan bahasa kita — santai, ngerti maksud kita, tapi hasilnya tetep seprofesional analyst senior."

### Mengapa NUSADATA Berbeda?

| Aspek | Python | R | SQL | Excel | **NUSADATA** |
|-------|--------|---|-----|-------|--------------|
| Bahasa Syntax | Inggris | Inggris | Inggris | Grafis | **Indonesia Gen Z** |
| Learning Curve | Sedang | Curam | Sedang | Mudah | **Sangat Mudah** |
| Data Science | ✅ | ✅ | ❌ | ❌ | **✅** |
| Visualisasi | Perlu Library | Built-in | ❌ | Bawaan | **Built-in** |
| ML/AI | Perlu Library | Perlu Library | ❌ | ❌ | **Built-in** |
| Database | Perlu Setup | Perlu Setup | ✅ | Terbatas | **Built-in** |
| Real-time | Sulit | ❌ | ❌ | ❌ | **Built-in** |
| Target User | Dev | Statistikawan | DBA | Umum | **Semua** |
| Nasionalisme | ❌ | ❌ | ❌ | ❌ | **🇮🇩 Full** |

---

# 2. Latar Belakang & Mengapa NUSADATA Harus Ada

## 2.1 Masalah yang Dihadapi

### Masalah 1: Bahasa Penghalang
Semua bahasa pemrograman data populer menggunakan syntax berbahasa Inggris:
- Pelajar Indonesia harus belajar **coding + bahasa Inggris teknis** sekaligus
- Error message dalam bahasa Inggris membingungkan pemula
- Dokumentasi resmi semuanya berbahasa Inggris

### Masalah 2: Terpecah-pecah
Untuk jadi data analyst yang kompeten, seseorang harus belajar:
- **Python** — untuk analisis data
- **R** — untuk statistik
- **SQL** — untuk query database
- **Excel** — untuk visualisasi sederhana

Ini membuang waktu berbulan-bulan hanya untuk belajar syntax.

### Masalah 3: Terlalu Teknis untuk Pemula
- Python memiliki syntax yang kaku bagi pemula (`import pandas as pd`, `df.head()`)
- R memiliki syntax yang membingungkan (`<-`, `read.csv()`, `ggplot()`)
- Tidak ada bahasa yang dirancang khusus untuk konteks pembelajaran data di Indonesia

## 2.2 Solusi: NUSADATA

| Masalah | Solusi NUSADATA |
|---------|-----------------|
| Syntax bahasa Inggris | Syntax Bahasa Indonesia Gen Z |
| Error membingungkan | Error message ramah dalam bahasa manusia |
| Terpecah-pecah | Satu bahasa untuk semua kebutuhan data |
| Terlalu teknis | Coding seperti menjelaskan ke anak 7 tahun |
| Sulit belajar | Cheat sheet, tutorial, dan dokumentasi 100% Indonesia |

## 2.3 Target Pasar

| Segmen | Jumlah (Indonesia 2026) |
|--------|-------------------------|
| Pelajar SMP | 17 juta+ |
| Pelajar SMA | 5 juta+ |
| Mahasiswa | 4 juta+ |
| Data Analyst | 200 ribu+ |
| Developer | 6 juta+ |
| Guru Dosen | 3 juta+ |

**Kesimpulan:** NUSADATA memiliki potensi pasar **30+ juta** pengguna potensial di Indonesia.

---

# 3. Visi, Misi & Jiwa Nasionalisme

## 3.1 Visi

> **"Menjadi bahasa pemrograman data pertama dari Indonesia yang dipakai secara nyata oleh pelajar, analis, hingga profesional — dan menjadi alternatif serius untuk Python, R, SQL, dan Excel di tahun 2026."**

## 3.2 Misi

1. **Menurunkan barrier belajar** — siapapun bisa belajar data dalam Bahasa Indonesia
2. **Menyediakan syntax gen Z** yang tetap terasa canggih dan profesional
3. **Membangun ekosistem lengkap** — compiler, IDE, library, komunitas
4. **Menghasilkan output analisis** yang se-profesional Python/R
5. **Menciptakan komunitas data Indonesia** yang saling mendukung

## 3.3 Jiwa Nasionalisme 🇮🇩

NUSADATA bukan hanya bahasa pemrograman — ini adalah **pernyataan identitas**:

| Nilai | Implementasi dalam NUSADATA |
|-------|----------------------------|
| **Nusantara** | Nama "NUSADATA" = Nusantara + Data |
| **Bahasa Ibu** | 100% syntax Bahasa Indonesia |
| **Gotong Royong** | Open source, komunitas saling membantu |
| **Mandiri** | Tidak bergantung pada vendor asing |
| **Cerdas** | Membangun SDM data Indonesia yang unggul |
| **Bhinneka Tunggal Ika** | Support untuk dataset bahasa daerah |

### Token & Keyword Bernuansa Nasional

| Konsep | Keyword NUSADATA | Alasan |
|--------|------------------|--------|
| Import library | `pake` | "Pakai modul ini" — natural |
| Import data | `masukin` | "Masukin data dari file" |
| Export data | `keluarin` | "Keluarin data ke file" |
| Tampilkan | `tampilin` | "Tampilin hasilnya" |
| Simpan | `simpen` | "Simpen dulu hasilnya" |
| Hapus | `buang` | "Buang data yang ga guna" |
| Filter | `saring` | "Saring data yang relevan" |
| Sort | `urutin` | "Urutin dari besar ke kecil" |
| Group | `kelompokin` | "Kelompokin berdasarkan kategori" |
| Merge | `gabungin` | "Gabungin dua tabel" |
| Split | `pisahin` | "Pisahin jadi beberapa bagian" |
| Analyze | `analisisin` | "Analisisin datanya" |
| Visualize | `gambarrin` | "Gambarrin jadi chart" |
| Predict | `tebakin` | "Tebakin hasilnya" |
| Train model | `latihin` | "Latihin modelnya" |
| Clean data | `bersihin` | "Bersihin data yang kotor" |
| Missing value | `yang_kosong` | "Data yang kosong" |
| Duplicate | `yang_duplikat` | "Data yang duplikat" |
| Column | `kolom` | Langsung jelas |
| Row/baris | `baris` | Langsung jelas |
| Table/tabel | `tabel` | Langsung jelas |
| Query | `tanya` | "Tanya ke database" |
| Connect | `sambung` | "Sambung ke database" |
| Disconnect | `putus` | "Putus koneksi" |
| Save | `simpen` | "Simpen hasilnya" |
| Load | `buka` | "Buka file datanya" |
| Run/jalankan | `jalanin` | "Jalanin kodenya" |
| Print output | `tampilin` | "Tampilin hasilnya" |
| Return | `balikin` | "Balikin hasilnya" |
| True | `bener` | Natural |
| False | `salah` | Natural |
| Null/None | `kosong` | Self-explanatory |
| Error | `gagal` | "Proses gagal" |
| Success | `berhasil` | "Proses berhasil" |

---

# 4. Target Pengguna & Personas

## 4.1 Personas Detail

### Persona 1: Rina (Pelajar SMP, 13 tahun)
- **Latar belakang**: Baru mulai belajar data di pelajaran TIK
- **Kebutuhan**: Bahasa yang mudah tanpa perlu jago bahasa Inggris
- **Frustrasi**: Bingung dengan Python syntax yang kaku
- **Tujuan**: Bisa analisis data penjualan kantin sekolah dalam seminggu

### Persona 2: Andi (Mahasiswa Teknik Informatika, 20 tahun)
- **Latar belakang**: Belajar data science tapi bingung mulai dari mana
- **Kebutuhan**: Tool yang produktif untuk tugas dan skripsi
- **Frustrasi**: Terlalu banyak boilerplate di Python
- **Tujuan**: Bikin model prediksi dalam hitungan hari

### Persona 3: Bu Sari (Guru TIK SMA, 40 tahun)
- **Latar belakang**: Mengajar TIK, ingin ajarkan data analysis
- **Kebutuhan**: Materi pembelajaran terstruktur berbahasa Indonesia
- **Frustrasi**: Sulit menjelaskan konsep coding dalam bahasa Inggris
- **Tujuan**: Bisa mengajarkan analisis data ke 30 siswa per kelas

### Persona 4: Mas Budi (Data Analyst Kantoran, 28 tahun)
- **Latar belakang**: Kerja di perusahaan, harus analisis data harian
- **Kebutuhan**: Tool yang cepat dan produktif
- **Frustrasi**: Terlalu banyak boilerplate code di Python
- **Tujuan**: Deliver laporan data lebih cepat

### Persona 5: Raka (Pelajar SMA, 16 tahun)
- **Latar belakang**: Tertarik data science tapi bingung mulai dari mana
- **Kebutuhan**: Bahasa yang fun dan mudah dipahami
- **Frustrasi**: Tutorial online semuanya bahasa Inggris
- **Tujuan**: Bisa bikin project data analysis untuk PORTOFOLIO

## 4.2 User Journey Map

```
RINA (Pelajar SMP, 13 tahun)
──────────────────────────────────────────────────────────────────────
[Hari 1]                  [Hari 3]                  [Hari 7]
    │                         │                         │
    ▼                         ▼                         ▼
Install NUSADATA          Baca data CSV             Buat visualisasi
    │                         │                         │
    ▼                         ▼                         ▼
Pelajari syntax dasar     Analisis sederhana       Share hasil ke
(punya, masukin, tampilin) (rata-rata, total)       teman & guru
    │                         │                         │
    ▼                         ▼                         ▼
Pahami dalam 15 menit    Bikin 3 analisis         Bangga dan mau
                         dengan chart             belajar lebih dalam
```

---

# 5. Filosofi Syntax NUSADATA

## 5.1 Prinsip Desain

### Prinsip 1: "Ngobrol sama Komputer"
Syntax harus terasa kayak lagi ngobrol sama temen, bukan lagi nulis surat dinas.

```
❌  Python:  df = pd.read_csv('data.csv')
❌  R:       data <- read.csv("data.csv")
✅  NUSADATA: masukin data dari "data.csv"
```

### Prinsip 2: "Singkat Padat Jelas"
Gak perlu banyak karakter aneh. Tulis apa yang kamu maksud.

```
❌  Python:  print(df['harga'].mean())
❌  R:       mean(data$harga)
✅  NUSADATA: tampilin data.kolom("harga").rata_rata()
```

### Prinsip 3: "Konsisten itu Kunci"
Polakonsistensi yang sama digunakan untuk fitur yang serupa.

| Aksi | Keyword | Konsisten untuk |
|------|---------|-----------------|
| Import data | `masukin` | Semua jenis data |
| Tampilkan | `tampilin` | Semua output |
| Filter | `saring` | Semua jenis filter |
| Sort | `urutin` | Semua jenis sort |
| Group | `kelompokin` | Semua grouping |
| Simpan | `simpen` | Semua export |

### Prinsip 4: "Error yang Membantu"
Error message harus menjelaskan masalah dan cara memperbaikinya.

```
❌  Python:  KeyError: 'column_name'
❌  R:       Error in data$column_name : object not found
✅  NUSADATA: 
    ┌─────────────────────────────────────────────────────┐
    │  ⚠️  Eh, kolom "hrga" ga ditemukan ya...            │
    │                                                     │
    │  Yang kamu maksud mungkin: "harga"?                 │
    │  Coba cek ejaannya lagi ya! 😊                      │
    │                                                     │
    │  💡 Tips: Ketik data.kolom_semua()                  │
    │     untuk lihat semua kolom yang tersedia.          │
    └─────────────────────────────────────────────────────┘
```

### Prinsip 5: "Coding seperti Bercerita"
Setiap baris kode harus terasa seperti kalimat yang bisa dibaca oleh anak 7 tahun.

```nusadata
// Ini cerita tentang data penjualan kantin
// Langkah 1: Buka datanya dulu
masukin data dari "penjualan_kantin.csv"

// Langkah 2: Lihat isinya apa aja
tampilin data.lima_baris_pertama()

// Langkah 3: Cari total penjualan
tampilin "Total penjualan: Rp " + teks(data.kolom("total").jumlah())

// Langkah 4: Gambarrin chart-nya
gambarrin data pakai "batang" dari kolom "produk" dan "total"
```

## 5.2 Referensi Keyword Lengkap

### Keyword Inti

| Konsep Pemrograman | Keyword NUSADATA | Contoh |
|-------------------|------------------|--------|
| Variable | `punya` | `punya nama = "Budi"` |
| Function | `aksi` | `aksi sapa(nama):` |
| Condition if | `kalo` | `kalo umur > 17:` |
| Condition else | `kalo_gak` | `kalo_gak:` |
| Condition elif | `atau_kalo` | `atau_kalo umur > 12:` |
| Loop for | `ulang` | `ulang i dari 1 sampai 5:` |
| Loop while | `ulang` | `ulang hitungan <= 10:` |
| Loop each | `setiap` | `setiap barang dalam keranjang:` |
| Return | `balikin` | `balikin hasil` |
| Print | `tampilin` | `tampilin "Halo"` |
| Import | `pake` | `pake nusadata.stats` |
| Class | `bentuk` | `bentuk Produk:` |
| True/False | `bener` / `salah` | `punya aktif = bener` |
| Null | `kosong` | `punya data = kosong` |
| Break | `stop` | `stop` |
| Continue | `lanjut` | `lanjut` |
| Try | `coba` | `coba:` |
| Catch | `tangkap` | `tangkap error:` |
| Finally | `akhirnya` | `akhirnya:` |
| Raise/Throw | `lempar` | `lempar error("gagal")` |

### Keyword Data Spesifik

| Konsep Data | Keyword NUSADATA | Contoh |
|------------|------------------|--------|
| Read CSV | `masukin` | `masukin data dari "file.csv"` |
| Read Excel | `masukin` | `masukin excel dari "file.xlsx"` |
| Read JSON | `masukin` | `masukin json dari "file.json"` |
| Read Database | `sambung` | `sambung ke database "toko"` |
| Read API | `ambil` | `ambil dari "https://api.com/data"` |
| Filter | `saring` | `saring data di mana "harga" > 10000` |
| Sort | `urutin` | `urutin data berdasarkan "tanggal"` |
| Group | `kelompokin` | `kelompokin data berdasarkan "kategori"` |
| Statistics | `hitung` | `hitung data.rata_rata()` |
| Visualize | `gambarrin` | `gambarrin data pakai "batang"` |
| Clean | `bersihin` | `bersihin data dari yang kosong` |
| Predict | `tebakin` | `tebakin data dengan model "regresi"` |
| Train | `latihin` | `latihin model pakai data.latih` |
| Export | `keluarin` | `keluarin data ke "hasil.csv"` |
| Save | `simpen` | `simpen hasil ke "output.xlsx"` |
| Query | `tanya` | `tanya ke database "SELECT * FROM produk"` |
| Merge | `gabungin` | `gabungin data1 dan data2` |
| Pivot | `putar` | `putar data berdasarkan "kategori"` |
| Melt | `leleh` | `leleh data dari lebar ke panjang` |
| Aggregate | `rangkum` | `rangkum data dengan "jumlah"` |

### Keyword Matematika & Statistik

| Operasi | Keyword NUSADATA | Contoh |
|---------|------------------|--------|
| Mean/Rata-rata | `rata_rata` | `data.kolom("umur").rata_rata()` |
| Median | `tengah` | `data.kolom("umur").tengah()` |
| Modus | `paling_banyak` | `data.kolom("warna").paling_banyak()` |
| Std Dev | `sebaran` | `data.kolom("umur").sebaran()` |
| Variance | `penyebaran` | `data.kolom("umur").penyebaran()` |
| Min | `terkecil` | `data.kolom("harga").terkecil()` |
| Max | `terbesar` | `data.kolom("harga").terbesar()` |
| Sum | `jumlah` | `data.kolom("total").jumlah()` |
| Count | `banyak` | `data.kolom("nama").banyak()` |
| Correlation | `hubungan` | `data.hubungan("umur", "pendapatan")` |
| Covariance | `kovariansi` | `data.kovariansi("x", "y")` |
| Percentile | `persentil` | `data.kolom("umur").persentil(75)` |
| Skewness | `kemiringan` | `data.kolom("umur").kemiringan()` |
| Kurtosis | `keruncingan` | `data.kolom("umur").keruncingan()` |

## 5.3 Aturan Penamaan

| Tipe | Format | Contoh |
|------|--------|--------|
| Variabel | `snake_case` | `nama_pengguna`, `total_harga` |
| Fungsi | `snake_case` | `hitung_rata_rata()`, `bersihin_data()` |
| Class/Bentuk | `PascalCase` | `DataPengguna`, `ModelPrediksi` |
| Konstanta | `UPPER_SNAKE_CASE` | `MAKSIMAL_BARIS`, `PORT_DEFAULT` |
| File | `snake_case.nds` | `analisis_penjualan.nds` |

## 5.4 Aturan Komentar

```nusadata
// Komentar satu baris

/*
   Komentar multi baris
   Bisa panjang sesuka hati
*/

tampilin "Kode ini tetap jalan" // Komentar di akhir baris juga bisa
```

---

# 6. Keyword & Tata Bahasa Lengkap

## 6.1 Grammar Formal (EBNF)

```ebnf
(* Program *)
program         = { statement } ;

(* Statements *)
statement       = variable_declaration
                | function_declaration
                | class_declaration
                | condition_statement
                | loop_statement
                | function_call
                | return_statement
                | assignment
                | data_import
                | data_operation
                | visualization
                | try_statement ;

(* Variable Declaration *)
variable_declaration = "punya" IDENTIFIER "=" expression NEWLINE ;

(* Function Declaration *)
function_declaration = "aksi" IDENTIFIER "(" [ parameter_list ] ")" ":"
                       NEWLINE INDENT { statement } DEDENT ;

(* Class Declaration *)
class_declaration = "bentuk" IDENTIFIER [ "dari" IDENTIFIER ] ":"
                    NEWLINE INDENT { class_body } DEDENT ;

(* Condition *)
condition_statement = "kalo" expression ":"
                      NEWLINE INDENT { statement } DEDENT
                      { "atau_kalo" expression ":" NEWLINE INDENT { statement } DEDENT }
                      [ "kalo_gak" ":" NEWLINE INDENT { statement } DEDENT ] ;

(* Loops *)
for_loop    = "ulang" IDENTIFIER "dari" expression "sampai" expression ":"
              NEWLINE INDENT { statement } DEDENT ;
while_loop  = "ulang" expression ":"
              NEWLINE INDENT { statement } DEDENT ;
foreach     = "setiap" IDENTIFIER "dalam" expression ":"
              NEWLINE INDENT { statement } DEDENT ;

(* Data Import *)
data_import = "masukin" IDENTIFIER "dari" expression NEWLINE ;

(* Data Operation *)
data_operation = IDENTIFIER "." method_call { "." method_call } ;

(* Visualization *)
visualization = "gambarrin" expression "pakai" expression
                [ "dari" expression ] NEWLINE ;

(* Try-Catch *)
try_statement = "coba" ":" NEWLINE INDENT { statement } DEDENT
                "tangkap" IDENTIFIER ":" NEWLINE INDENT { statement } DEDENT
                [ "akhirnya" ":" NEWLINE INDENT { statement } DEDENT ] ;
```

---

# 7. Arsitektur Teknis

## 7.1 Arsitektur High-Level

```
┌──────────────────────────────────────────────────────────────────────┐
│                       ARSITEKTUR NUSADATA                            │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐         │
│  │   Source     │     │    NUSADATA  │     │     AST      │         │
│  │   Code       │────▶│    Lexer     │────▶│   (Abstract  │         │
│  │  (.nds)      │     │   & Parser   │     │ Syntax Tree) │         │
│  └──────────────┘     └──────────────┘     └──────┬───────┘         │
│                                                     │                │
│                                         ┌──────────┴──────────┐     │
│                                         │                     │     │
│  ┌──────────────────────────────────┐   │  ┌──────────────┐   │     │
│  │         NUSADATA Runtime         │   │  │    CODE      │   │     │
│  │                                  │   │  │  GENERATOR   │   │     │
│  │  ┌────────────┐ ┌────────────┐  │   │  │  (Python)    │   │     │
│  │  │  DataFrame │ │  Statistik │  │   │  └──────┬───────┘   │     │
│  │  │   Engine   │ │   Engine   │  │   │         │           │     │
│  │  └────────────┘ └────────────┘  │   │  ┌──────▼───────┐   │     │
│  │                                  │   │  │   Python     │   │     │
│  │  ┌────────────┐ ┌────────────┐  │   │  │   Output     │   │     │
│  │  │  Visual    │ │     ML     │  │   │  │   (.py)      │   │     │
│  │  │  Engine    │ │   Engine   │  │   │  └──────────────┘   │     │
│  │  └────────────┘ └────────────┘  │   │                     │     │
│  │                                  │   └─────────────────────┘     │
│  │  ┌────────────┐ ┌────────────┐  │                               │
│  │  │  Database  │ │  Real-time │  │                               │
│  │  │  Connector │ │   Engine   │  │                               │
│  │  └────────────┘ └────────────┘  │                               │
│  │                                  │                               │
│  │  ┌────────────┐ ┌────────────┐  │                               │
│  │  │  Cleaning  │ │  File I/O  │  │                               │
│  │  │   Engine   │ │   Engine   │  │                               │
│  │  └────────────┘ └────────────┘  │                               │
│  └──────────────────────────────────┘                               │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

## 7.2 Pipeline Transpilasi

### Tahap 1: Lexical Analysis (Tokenization)
```
Input:   masukin data dari "penjualan.csv"

Tokens:  
  KEYWORD "masukin"
  IDENTIFIER "data"
  KEYWORD "dari"
  STRING "penjualan.csv"
  NEWLINE
```

### Tahap 2: Parsing → AST
```
AST:
  DataImport
  ├── name: "data"
  ├── source: "penjualan.csv"
  └── type: CSV
```

### Tahap 3: Code Generation (Python)
```python
# Output Python code
import pandas as pd
data = pd.read_csv("penjualan.csv")
```

## 7.3 Dependency Stack

| Komponen | Teknologi | Fungsi |
|----------|-----------|--------|
| Core | Python 3.12+ | Runtime utama |
| Lexer/Parser | PLY / Lark | Transpile NUSADATA → Python |
| Data Engine | Pandas + Polars | DataFrame operations |
| Statistics | SciPy + Statsmodels | Statistical analysis |
| Visualization | Matplotlib + Plotly + Seaborn | Chart & Graph |
| ML Engine | Scikit-learn + XGBoost | Machine Learning |
| Database | SQLAlchemy + sqlite3 | Database connector |
| Real-time | WebSockets + AsyncIO | Real-time streaming |
| CLI | Click + Rich | Command line tools |
| Package Manager | Custom (pip-based) | Install & manage packages |

---

# 8. Tipe Data

## 8.1 Tipe Data Dasar

```nusadata
// Teks (String)
punya nama = "Budi Santoso"

// Angka Bulat (Integer)
punya umur = 17

// Angka Desimal (Float)
punya tinggi = 165.5

// Benar/Salah (Boolean)
punya aktif = bener

// Kosong (Null/None)
punya alamat = kosong
```

## 8.2 Tipe Data Koleksi

```nusadata
// Daftar (List/Array)
punya buah = ["apel", "mangga", "jeruk"]

// Peta (Dictionary/Map)
punya pengguna = {
    "nama": "Raka",
    "umur": 17,
    "hobi": ["coding", "gaming"]
}

// Tuple (tidak bisa diubah)
punya koordinat = (6.9214, 107.6192)

// Set (kumpulan unik)
punya warna = {"merah", "biru", "hijau"}
```

## 8.3 Tipe Data NUSADATA Spesifik

```nusadata
// Tabel (DataFrame)
punya data = masukin dari "penjualan.csv"
// Ini otomatis jadi DataFrame!

// Seri (Series) 
punya kolom_harga = data.kolom("harga")

// Model ML
punya model = bentuk ModelKlasifikasi()

// Chart
punya grafik = bentuk Grafik()
```

## 8.4 Konversi Tipe

```nusadata
// Teks → Angka
punya angka = angka("100")           // 100

// Angka → Teks
punya teks = teks(100)               // "100"

// Teks → Desimal
punya des = desimal("3.14")          // 3.14

// Angka → Boolean
punya bool1 = bener_dari(1)          // bener
punya bool2 = bener_dari(0)          // salah

// Teks → Daftar
punya daftar = daftar("a,b,c")       // ["a", "b", "c"]

// Daftar → Teks
punya gabungan = gabungin(["a","b","c"])  // "a,b,c"
```

---

# 9. Variabel & Konstanta

## 9.1 Deklarasi Variabel

```nusadata
// Deklarasi dasar
punya nama = "Rina"
punya umur = 13
punya nilai = 85.5
punya lulus = bener

// Deklarasi banyak sekaligus
punya nama, umur, kota = "Budi", 17, "Bandung"

// Deklarasi dengan tipe eksplisit (opsional)
punya nama: teks = "Andi"
punya umur: angka = 20
punya rata_rata: desimal = 85.5
```

## 9.2 Pengubahan Nilai

```nusadata
punya skor = 80
tampilin skor  // 80

skor = 95
tampilin skor  // 95
```

## 9.3 Konstanta

```nusadata
// Konstanta (tidak bisa diubah)
konstanta PI = 3.14159
konstanta MAKSIMAL_UPLOAD = 5
konstanta PORT_DEFAULT = 8080

// Ini akan error:
PI = 3.14  // ❌ ERROR: Konstanta ga bisa diubah!
```

---

# 10. Operator

## 10.1 Operator Aritmatika

```nusadata
punya a = 10
punya b = 3

tampilin a + b    // 13 (tambah)
tampilin a - b    // 7 (kurang)
tampilin a * b    // 30 (kali)
tampilin a / b    // 3.333... (bagi)
tampilin a % b    // 1 (sisa bagi)
tampilin a ** b   // 1000 (pangkat)
```

## 10.2 Operator Perbandingan

```nusadata
punya x = 10
punya y = 20

tampilin x == y    // salah (sama dengan)
tampilin x != y    // bener (tidak sama)
tampilin x > y     // salah (lebih besar)
tampilin x < y     // bener (lebih kecil)
tampilin x >= 10   // bener (lebih besar sama dengan)
tampilin x <= 5    // salah (lebih kecil sama dengan)
```

## 10.3 Operator Logika

```nusadata
punya umur = 20
punya penghasilan = 5000000

// AND
kalo umur >= 18 dan penghasilan >= 3000000:
    tampilin "Bisa apply kartu kredit"

// OR
kalo umur < 12 atau umur > 65:
    tampilin "Dapat diskon"

// NOT
punya mahasiswa = bener
kalo bukan mahasiswa:
    tampilin "Bayar tarif normal"
```

## 10.4 Operator Assignment

```nusadata
punya x = 10

x += 5     // x = x + 5 → 15
x -= 3     // x = x - 3 → 12
x *= 2     // x = x * 2 → 24
x /= 4     // x = x / 4 → 6
x %= 5     // x = x % 5 → 1
x **= 3    // x = x ** 3 → 216
```

## 10.5 Operator String

```nusadata
punya depan = "Halo"
punya belakang = "Dunia"

// Concatenation
tampilin depan + " " + belakang  // "Halo Dunia"

// Repetition
tampilin "Ha" * 3               // "HaHaHa"

// Length
tampilin panjang(depan)         // 4
```

---

# 11. Kontrol Alur (if/else/loop)

## 11.1 Kondisi (if-else)

### Dasar
```nusadata
punya umur = 15

kalo umur >= 17:
    tampilin "Udah boleh bikin KTP"
kalo_gak:
    tampilin "Masih di bawah umur"
```

### Bertingkat (elif)
```nusadata
punya nilai = 85

kalo nilai >= 90:
    tampilin "A - Sangat Bagus! 🎉"
atau_kalo nilai >= 80:
    tampilin "B - Bagus! 👍"
atau_kalo nilai >= 70:
    tampilin "C - Lumayan"
atau_kalo nilai >= 60:
    tampilin "D - Perlu belajar lagi"
kalo_gak:
    tampilin "E - Ayo semangat! 💪"
```

### Nested
```nusadata
punya jenis = "L"
punya umur = 25

kalo jenis == "L":
    kalo umur >= 20:
        tampilin "Laki-laki dewasa"
    kalo_gak:
        tampilin "Laki-laki remaja"
kalo_gak:
    kalo umur >= 20:
        tampilin "Perempuan dewasa"
    kalo_gak:
        tampilin "Perempuan remaja"
```

## 11.2 Perulangan (Loop)

### For Loop
```nusadata
// Dasar
ulang i dari 1 sampai 5:
    tampilin "Hitung ke-" + teks(i)

// Dengan step
ulang i dari 0 sampai 10 step 2:
    tampilin "Genap: " + teks(i)

// Reverse
ulang i dari 10 sampai 1 step -1:
    tampilin teks(i)
```

### While Loop
```nusadata
punya hitungan = 1

ulang hitungan <= 5:
    tampilin "Hitungan: " + teks(hitungan)
    hitungan = hitungan + 1
```

### For Each Loop
```nusadata
punya buah = ["apel", "mangga", "jeruk"]

setiap b dalam buah:
    tampilin "Buah: " + b
```

### Break & Continue
```nusadata
// Stop (break)
ulang i dari 1 sampai 100:
    kalo i > 5:
        stop
    tampilin teks(i)

// Lanjut (continue)
ulang i dari 1 sampai 10:
    kalo i % 2 == 0:
        lanjut
    tampilin "Ganjil: " + teks(i)
```

---

# 12. Fungsi (Aksi)

## 12.1 Fungsi Sederhana

```nusadata
// Tanpa parameter
aksi sapa():
    tampilin "Halo, selamat datang!"

sapa()
```

## 12.2 Fungsi dengan Parameter

```nusadata
aksi sapa_orang(nama):
    tampilin "Halo, " + nama + "!"

sapa_orang("Budi")
sapa_orang("Sari")
```

## 12.3 Fungsi dengan Return

```nusadata
aksi tambah(a, b):
    balikin a + b

punya hasil = tambah(5, 3)
tampilin "5 + 3 = " + teks(hasil)  // 8
```

## 12.4 Fungsi Default Parameter

```nusadata
aksi sapa(nama = "Teman", sapaan = "Halo"):
    balikin sapaan + ", " + nama + "!"

tampilin sapa()                    // "Halo, Teman!"
tampilin sapa("Budi")             // "Halo, Budi!"
tampilin sapa("Sari", "Hayo")     // "Hayo, Sari!"
```

## 12.5 Fungsi Lambda

```nusadata
punya kali_dua = aksi(x): balikin x * 2

tampilin kali_dua(5)  // 10
```

## 12.6 Fungsi Rekursif

```nusadata
aksi faktorial(n):
    kalo n <= 1:
        balikin 1
    balikin n * faktorial(n - 1)

tampilin "Faktorial 5 = " + teks(faktorial(5))  // 120
```

---

# 13. Objek & Class (Bentuk)

## 13.1 Dasar Class

```nusadata
bentuk Produk:
    nama: teks
    harga: angka
    stok: angka = 0

    aksi tampilkan_info():
        tampilin self.nama + " - Rp" + format_rupiah(self.harga)

    aksi tersedia():
        balikin self.stok > 0

    aksi tambah_stok(jumlah):
        self.stok += jumlah

// Membuat instance
punya laptop = Produk()
laptop.nama = "Laptop ASUS"
laptop.harga = 12000000
laptop.stok = 5

laptop.tampilkan_info()  // "Laptop ASUS - Rp12.000.000"
```

## 13.2 Konstruktor

```nusadata
bentuk Pengguna:
    nama: teks
    email: teks
    dibuat: waktu

    aksi Pengguna(nama, email):
        self.nama = nama
        self.email = email
        self.dibuat = sekarang()

    aksi info():
        balikin {
            "nama": self.nama,
            "email": self.email,
            "dibuat": self.dibuat
        }

punya user = Pengguna("Budi", "budi@email.com")
tampilin user.info()
```

## 13.3 Pewarisan

```nusadata
bentuk Hewan:
    nama: teks
    suara: teks

    aksi bersuara():
        tampilin self.nama + " bilang: " + self.suara

bentuk Kucing dari Hewan:
    warna: teks

    aksi mengeong():
        tampilin "Meong~"

punya kucing = Kucing()
kucing.nama = "Kitty"
kucing.suara = "Meong"
kucing.warna = "Putih"

kucing.bersuara()    // Kitty bilang: Meong
kucing.mengeong()    // Meong~
```

## 13.4 Encapsulation

```nusadata
bentuk RekeningBank:
    privat saldo: angka = 0
    publik pemilik: teks

    aksi RekeningBank(pemilik, saldo_awal = 0):
        self.pemilik = pemilik
        self.saldo = saldo_awal

    aksi setor(jumlah):
        kalo jumlah > 0:
            self.saldo += jumlah
            balikin bener
        balikin salah

    aksi tarik(jumlah):
        kalo jumlah > 0 dan jumlah <= self.saldo:
            self.saldo -= jumlah
            balikin bener
        balikin salh

    aksi tampil_info():
        tampilin "Pemilik: " + self.pemilik
        tampilin "Saldo: Rp" + format_rupiah(self.saldo)

punya rekening = RekeningBank("Budi", 1000000)
rekening.setor(500000)
rekening.tarik(200000)
rekening.tampil_info()
```

---

# 14. Modul & Import (Pake)

## 14.1 Import Modul NUSADATA

```nusadata
// Import modul data
pake nusadata.data
pake nusadata.stats
pake nusadata.chart
pake nusadata.ml
pake nusadata.clean
pake nusadata.db
pake nusadata.time
```

## 14.2 Import dari Python

```nusadata
// Import library Python
pake_python pandas sebagai pd
pake_python numpy sebagai np
pake_python matplotlib.pyplot sebagai plt

// Gunakan seperti biasa
punya df = pd.baca_csv("data.csv")
```

## 14.3 Import dari File Lokal

```nusadata
// Import file .nds lokal
pake "utils/helpers.nds"
pake "models/produk.nds"

// Import dengan nama alias
pake "utils/helpers.nds" sebagai h
```

---

# 15. Fitur Data: Import & Baca Data

## 15.1 Baca CSV

```nusadata
// Baca CSV sederhana
punya data = masukin dari "penjualan.csv"

// Baca dengan opsi
punya data = masukin dari "penjualan.csv" dengan:
    pemisah: ","
    encoding: "utf-8"
    header: bener
    baris_awal: 0
    max_baris: 1000

// Lihat 5 baris pertama
tampilin data.lima_baris_pertama()

// Lihat info data
tampilin data.info()

// Lihat ukuran data
tampilin "Baris: " + teks(data.jumlah_baris())
tampilin "Kolom: " + teks(data.jumlah_kolom())
```

## 15.2 Baca Excel

```nusadata
// Baca Excel
punya data = masukin excel dari "laporan.xlsx"

// Baca sheet tertentu
punya data = masukin excel dari "laporan.xlsx" dengan:
    sheet: "Sheet1"

// Baca multiple sheets
punya data1 = masukin excel dari "laporan.xlsx" dengan:
    sheet: ["Penjualan", "Produk"]
```

## 15.3 Baca JSON

```nusadata
// Baca JSON
punya data = masukin json dari "data.json"

// Baca JSON dari URL
punya data = masukin json dari "https://api.example.com/data"
```

## 15.4 Baca dari Database

```nusadata
// Sambung ke database
sambung ke database "mysql://user:pass@localhost/toko"

// Query langsung
punya data = tanya "SELECT * FROM produk WHERE harga > 100000"

// Tutup koneksi
putus
```

## 15.5 Baca dari API

```nusadata
// Ambil data dari API
punya data = ambil dari "https://api.example.com/users"

// Dengan headers
punya data = ambil dari "https://api.example.com/users" dengan:
    headers: {
        "Authorization": "Bearer token123"
    }

// POST request
punya data = kirim ke "https://api.example.com/users" dengan:
    method: "POST"
    body: {
        "nama": "Budi",
        "email": "budi@email.com"
    }
```

## 15.6 Baca dari Web Scraping

```nusadata
// Scrape data dari website
punya data = ambil dari web "https://example.com/data"

// Dengan CSS selector
punya data = ambil dari web "https://example.com" dengan:
    selector: "table.data"
```

---

# 16. Fitur Data: Analisis & Statistik

## 16.1 Statistik Deskriptif

```nusadata
// Lihat info data
tampilin data.info()

// Statistik deskriptif
tampilin data.ringkasan()

// Output:
// ┌─────────────┬───────────┬───────────┬───────────┐
// │ Kolom       │ Count     │ Mean      │ Std       │
// ├─────────────┼───────────┼───────────┼───────────┤
// │ harga       │ 1000      │ 150000    │ 50000     │
// │ stok        │ 1000      │ 50        │ 20        │
// │ rating      │ 1000      │ 4.2       │ 0.8       │
// └─────────────┴───────────┴───────────┴───────────┘

// Statistik per kolom
punya kolom_harga = data.kolom("harga")

tampilin kolom_harga.rata_rata()      // Mean
tampilin kolom_harga.tengah()         // Median
tampilin kolom_harga.paling_banyak()  // Modus
tampilin kolom_harga.sebaran()        // Std Dev
tampilin kolom_harga.penyebaran()     // Variance
tampilin kolom_harga.terkecil()       // Min
tampilin kolom_harga.terbesar()       // Max
tampilin kolom_harga.jumlah()         // Sum
tampilin kolom_harga.banyak()         // Count
tampilin kolom_harga.persentil(25)    // 25th percentile
tampilin kolom_harga.persentil(75)    // 75th percentile
```

## 16.2 Korelasi

```nusadata
// Korelasi antar kolom numerik
tampilin data.korelasi()

// Korelasi spesifik
tampilin data.hubungan("umur", "pendapatan")

// Korelasi seluruh kolom
tampilin data.peta_korelasi()
```

## 16.3 Tabel Frekuensi

```nusadata
// Frekuensi satu kolom
tampilin data.frekuensi("kategori")

// Frekuensi silang
tampilin data.frekuensi_silang("kategori", "status")

// Persentase
tampilin data.persentase("kategori")
```

## 16.4 Group By & Aggregasi

```nusadata
// Group by sederhana
punya hasil = data.kelompokin("kategori").jumlah()
tampilin hasil

// Group by dengan multiple aggregasi
punya hasil = data.kelompokin("kategori") dengan:
    "harga": ["rata_rata", "min", "max"]
    "stok": ["jumlah"]

tampilin hasil

// Pivot table
punya pivot = data.putar(
    index: "kategori",
    columns: "bulan",
    values: "total",
    aggfunc: "jumlah"
)
tampilin pivot
```

---

# 17. Fitur Data: Visualisasi (Grafik & Chart)

## 17.1 Chart Dasar

```nusadata
// Bar Chart (Batang)
gambarrin data pakai "batang" dari kolom "kategori" dan "total"

// Line Chart (Garis)
gambarrin data pakai "garis" dari kolom "tanggal" dan "penjualan"

// Pie Chart (Lingkaran)
gambarrin data pakai "lingkaran" dari kolom "kategori" dan "persentase"

// Scatter Plot (Titik)
gambarrin data pakai "titik" dari kolom "umur" dan "pendapatan"

// Histogram
gambarrin data pakai "histogram" dari kolom "umur"

// Box Plot
gambarrin data pakai "kotak" dari kolom "harga"

// Heatmap
gambarrin data pakai "panas" dari matriks_korelasi
```

## 17.2 Chart dengan Customisasi

```nusadata
// Bar Chart dengan opsi
gambarrin data pakai "batang" dari kolom "produk" dan "penjualan" dengan:
    judul: "Penjualan per Produk"
    label_x: "Nama Produk"
    label_y: "Total Penjualan (Rp)"
    warna: ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4"]
    ukuran: (12, 8)
    simpen: "grafik_penjualan.png"

// Line Chart dengan multiple lines
gambarrin data pakai "garis" dari kolom "tanggal" dan:
    - "penjualan_2025" dengan warna "biru"
    - "penjualan_2026" dengan warna "merah"
    dengan:
        judul: "Perbandingan Penjualan"
        legenda: bener
        grid: bener
```

## 17.3 Dashboard

```nusadata
// Buat dashboard
bentuk Dashboard(judul, data):
    tampilan:
        <div class="dashboard">
            <h1>{{ judul }}</h1>
            <div class="charts">
                {{ gambarrin data pakai "batang" dari kolom "kategori" }}
                {{ gambarrin data pakai "garis" dari kolom "tanggal" }}
                {{ gambarrin data pakai "lingkaran" dari kolom "status" }}
            </div>
            <div class="stats">
                {{ data.ringkasan() }}
            </div>
        </div>

// Tampilkan dashboard
Dashboard("Dashboard Penjualan", data_penjualan)
```

---

# 18. Fitur Data: Data Cleaning (Bersih-Bersih)

## 18.1 Cek Kualitas Data

```nusadata
// Cek info data
tampilin data.info()

// Cek missing values
tampilin data.yang_kosong()

// Cek duplicates
tampilin data.yang_duplikat()

// Cek tipe data
tampilin data.tipe_data()

// Ringkasan kualitas
tampilin data.kualitas()
```

## 18.2 Handle Missing Values

```nusadata
// Hapus baris dengan missing values
punya bersih = data.bersihin dari yang kosong

// Isi missing values dengan mean
punya bersih = data.isi_kosong dengan "rata_rata"

// Isi missing values dengan median
punya bersih = data.isi_kosong dengan "tengah"

// Isi missing values dengan modus
punya bersih = data.isi_kosong dengan "paling_banyak"

// Isi dengan nilai spesifik
punya bersih = data.isi_kosong dengan 0

// Isi dengan forward fill
punya bersih = data.isi_kosong dengan "isi_depan"

// Isi dengan backward fill
punya bersih = data.isi_kosong dengan "isi_belakang"
```

## 18.3 Handle Duplicates

```nusadata
// Hapus duplikat
punya bersih = data.buang_duplikat()

// Hapus duplikat berdasarkan kolom tertentu
punya bersih = data.buang_duplikat berdasarkan ["nama", "email"]

// Tandai duplikat
punya data_dengan_tanda = data.tandai_duplikat()
```

## 18.4 Transformasi Data

```nusadata
// Rename kolom
punya data_baru = data.ganti_nama({
    "old_name": "new_name"
})

// Drop kolom
punya data_baru = data.buang_kolom ["kolom_gak_perlu"]

// Ambil kolom tertentu
punya data_baru = data.ambil_kolom ["nama", "harga", "stok"]

// Tambah kolom baru
punya data_baru = data.tambah_kolom "total" dari "harga" * "kuantitas"

// Ubah tipe data
punya data_baru = data.ganti_tipe("harga", "angka")

// Sort data
punya data_terurut = data.urutin berdasarkan "tanggal" dengan "menurun"
```

## 18.5 Outlier Detection

```nusadata
// Deteksi outlier dengan IQR
punya outlier = data.cari_outlier dari kolom "harga" dengan "iqr"

// Deteksi outlier dengan Z-score
punya outlier = data.cari_outlier dari kolom "harga" dengan "zscore"

// Hapus outlier
punya bersih = data.buang_outlier dari kolom "harga"
```

## 18.6 Text Cleaning

```nusadata
// Bersihin teks
punya kolom_bersih = data.kolom("nama").bersihin dengan:
    lowercase: bener
    hapus_spasi: bener
    hapus_simbol: bener
    ganti_null: "Tidak Diketahui"
```

---

# 19. Fitur Data: Machine Learning

## 19.1 Preprocessing

```nusadata
// Split data
punya data_latih, data_uji = data.pisah dengan:
    ratio: 0.8
    acak: bener
    seed: 42

// Feature scaling
punya data_scaled = data.scaling dengan "standar" dari kolom ["harga", "stok"]

// Encode kategorikal
punya data_encoded = data.encode dari kolom "kategori" dengan "one_hot"
```

## 19.2 Model Klasifikasi

```nusadata
// Regresi Logistik
punya model = bentuk ModelKlasifikasi dengan "regresi_logistik"
model.latih(data_latih, target: "lulus")
punya prediksi = model.tebak(data_uji)
tampilin model.akurasi()

// Decision Tree
punya model = bentuk ModelKlasifikasi dengan "pohon_keputusan"
model.latih(data_latih, target: "lulus")
punya prediksi = model.tebak(data_uji)

// Random Forest
punya model = bentuk ModelKlasifikasi dengan "hutan_acak"
model.latih(data_latih, target: "lulus", pohon: 100)
punya prediksi = model.tebak(data_uji)

// K-Nearest Neighbors
punya model = bentuk ModelKlasifikasi dengan "tetangga_terdekat"
model.latih(data_latih, target: "lulus", k: 5)
punya prediksi = model.tebak(data_uji)

// Support Vector Machine
punya model = bentuk ModelKlasifikasi dengan "svm"
model.latih(data_latih, target: "lulus")
punya prediksi = model.tebak(data_uji)

// Naive Bayes
punya model = bentuk ModelKlasifikasi dengan "naive_bayes"
model.latih(data_latih, target: "lulus")
punya prediksi = model.tebak(data_uji)
```

## 19.3 Model Regresi

```nusadata
// Linear Regression
punya model = bentuk ModelRegresi dengan "linear"
model.latih(data_latih, target: "harga")
punya prediksi = model.tebak(data_uji)
tampilin model.skor_r2()

// Polynomial Regression
punya model = bentuk ModelRegresi dengan "polinomial" dengan degree: 2
model.latih(data_latih, target: "harga")
punya prediksi = model.tebak(data_uji)

// Ridge Regression
punya model = bentuk ModelRegresi dengan "ridge" dengan alpha: 1.0
model.latih(data_latih, target: "harga")
punya prediksi = model.tebak(data_uji)
```

## 19.4 Clustering

```nusadata
// K-Means Clustering
punya model = bentuk ModelClustering dengan "kmeans" dengan k: 3
model.latih(data)
punya label = model.label()
tampilin model.pusat()

// DBSCAN
punya model = bentuk ModelClustering dengan "dbscan"
model.latih(data, epsilon: 0.5, min_samples: 5)
punya label = model.label()
```

## 19.5 Evaluasi Model

```nusadata
// Classification metrics
tampilin model.akurasi()
tampilin model.presisi()
tampilin model.recall()
tampilin model.f1_score()
tampilin model.confusion_matrix()
tampilin model.classification_report()

// Regression metrics
tampilin model.mse()
tampilin model.rmse()
tampilin model.mae()
tampilin model.r2_score()

// Clustering metrics
tampilin model.silhouette_score()
tampilin model.calinski_harabasz()
```

## 19.6 Cross Validation

```nusadata
// K-Fold Cross Validation
punya skor = model.validasi silang dengan data dengan:
    folds: 5
    metrik: "akurasi"

tampilin "Rata-rata akurasi: " + teks(skor.rata_rata())
tampilin "Std dev: " + teks(skor.sebaran())
```

## 19.7 Hyperparameter Tuning

```nusadata
// Grid Search
punya model_terbaik = model.cari_parameter terbaik dengan data dengan:
    grid: {
        "k": [3, 5, 7, 9]
        "metric": ["euclidean", "manhattan"]
    }
    cv: 5
```

---

# 20. Fitur Data: Real-time & Streaming Data

## 20.1 Real-time Data Source

```nusadata
// Connect ke streaming data
sambung ke stream "wss://api.example.com/stream" sebagai data_stream

// Listen untuk data baru
setiap data baru dalam data_stream:
    tampilin "Data baru: " + teks(data)
    proses(data)

// Disconnect
putus dari stream
```

## 20.2 Real-time Database

```nusadata
// Sambung ke database real-time
sambung ke realtime "mysql://user:pass@localhost/toko"

// Listen untuk perubahan
setiap perubahan di tabel "produk":
    kalo perubahan.tipe == "tambah":
        tampilin "Produk baru: " + perubahan.data.nama
    kalo perubahan.tipe == "update":
        tampilin "Produk diupdate: " + perubahan.data.nama
    kalo perubahan.tipe == "hapus":
        tampilin "Produk dihapus: " + perubahan.data.id
```

## 20.3 Real-time Visualization

```nusadata
// Live chart
gambarrin live data_stream pakai "garis" dari kolom "waktu" dan "nilai" dengan:
    refresh: 1  // Update setiap 1 detik
    max_points: 100  // Tampilkan 100 data terakhir
```

## 20.4 Real-time Dashboard

```nusadata
// Live dashboard
bentuk LiveDashboard(data_stream):
    tampilan:
        <div class="live-dashboard">
            <h1>Real-time Dashboard</h1>
            {{ gambarrin live data_stream pakai "garis" }}
            <div class="stats">
                Terbaru: {{ data_stream.terbaru() }}
                Total: {{ data_stream.total() }}
            </div>
        </div>
```

---

# 21. Fitur Data: Query Database (SQL-style)

## 21.1 Connect Database

```nusadata
// MySQL
sambung ke database "mysql://user:password@localhost/nama_database"

// PostgreSQL
sambung ke database "postgresql://user:password@localhost/nama_database"

// SQLite
sambung ke database "sqlite:///path/to/database.db"

// SQL Server
sambung ke database "mssql://user:password@localhost/nama_database"
```

## 21.2 Query SQL

```nusadata
// SELECT
punya data = tanya "SELECT * FROM produk"

// WHERE
punya data = tanya "SELECT * FROM produk WHERE harga > 100000"

// JOIN
punya data = tanya """
    SELECT p.nama, k.nama as kategori 
    FROM produk p 
    JOIN kategori k ON p.kategori_id = k.id
"""

// GROUP BY
punya data = tanya """
    SELECT kategori, COUNT(*) as jumlah 
    FROM produk 
    GROUP BY kategori
"""

// ORDER BY
punya data = tanya "SELECT * FROM produk ORDER BY harga DESC"

// LIMIT
punya data = tanya "SELECT * FROM produk LIMIT 10"
```

## 21.3 Query Builder (NUSADATA Style)

```nusadata
// Query Builder
punya data = tanya database "produk" dengan:
    pilih: ["nama", "harga", "stok"]
    saring: "harga" > 100000
    urutkan: "harga" dengan "menurun"
    ambil: 10

// Complex Query
punya data = tanya database "produk" dengan:
    pilih: ["produk.nama", "kategori.nama as kategori", "produk.harga"]
    gabung: "kategori" pada "kategori_id"
    saring: "produk.harga" > 100000
    saring: "kategori.aktif" == bener
    kelompokin: "kategori.nama" dengan "jumlah"
    urutkan: "jumlah" dengan "menurun"
```

## 21.4 Insert, Update, Delete

```nusadata
// INSERT
tanya database "produk" tambah dengan {
    "nama": "Laptop ASUS",
    "harga": 12000000,
    "stok": 5
}

// UPDATE
tanya database "produk" update dengan {
    "stok": 10
} saring "id" == 1

// DELETE
tanya database "produk" hapus saring "id" == 1
```

---

# 22. Fitur Data: Export & Simpan Data

## 22.1 Export ke CSV

```nusadata
// Simpan ke CSV
keluarin data ke "hasil_analisis.csv"

// Dengan opsi
keluarin data ke "hasil_analisis.csv" dengan:
    index: salh
    encoding: "utf-8"
    pemisah: ","
```

## 22.2 Export ke Excel

```nusadata
// Simpan ke Excel
keluarin data ke "laporan.xlsx"

// Dengan multiple sheets
keluarin data_penjualan ke "laporan.xlsx" dengan sheet: "Penjualan"
keluarin data_produk ke "laporan.xlsx" dengan sheet: "Produk"
```

## 22.3 Export ke JSON

```nusadata
// Simpan ke JSON
keluarin data ke "data.json"

// Dengan format
keluarin data ke "data.json" dengan:
    orientasi: "records"
    indentasi: 2
```

## 22.4 Export ke Database

```nusadata
// Simpan ke database
simpen data ke tabel "produk_baru"

// Dengan opsi
simpen data ke tabel "produk_baru" dengan:
    metode: "replace"  // replace, append, fail
    index: salh
```

## 22.5 Export ke Visualisasi

```nusadata
// Simpan chart sebagai gambar
gambarrin data pakai "batang" simpen sebagai "grafik.png"

// Simpan chart sebagai HTML interaktif
gambarrin data pakai "garis" simpen sebagai "grafik.html"
```

---

# 23. Contoh Program Lengkap (Use Case)

## 23.1 Analisis Data Penjualan Kantin Sekolah

```nusadata
/*
   Program Analisis Penjualan Kantin Sekolah
   Dibuat oleh: Rina (Pelajar SMP)
   Tanggal: 18 Agustus 2026
*/

// Langkah 1: Buka datanya
masukin data dari "penjualan_kantin.csv"

// Langkah 2: Lihat isinya
tampilin data.lima_baris_pertama()
tampilin data.info()

// Langkah 3: Bersihin data
bersihin data dari yang kosong
buang_duplikat dari data

// Langkah 4: Analisis sederhana
tampilin "=== RINGKASAN PENJUALAN ==="
tampilin "Total baris data: " + teks(data.jumlah_baris())
tampilin "Total kolom: " + teks(data.jumlah_kolom())
tampilin ""

tampilin "=== STATISTIK HARGA ==="
tampilin "Rata-rata harga: Rp " + teks(data.kolom("harga").rata_rata())
tampilin "Harga termurah: Rp " + teks(data.kolom("harga").terkecil())
tampilin "Harga termahal: Rp " + teks(data.kolom("harga").terbesar())

// Langkah 5: Kelompokin per kategori
tampilin "=== PENJUALAN PER KATEGORI ==="
punya per_kategori = data.kelompokin("kategori").jumlah()
tampilin per_kategori

// Langkah 6: Gambarrin chart
gambarrin data pakai "batang" dari kolom "kategori" dan "total" dengan:
    judul: "Penjualan per Kategori"
    label_x: "Kategori"
    label_y: "Total Penjualan (Rp)"
    warna: ["#FF6B6B", "#4ECDC4", "#45B7D1"]

gambarrin data pakai "lingkaran" dari kolom "kategori" dan "persentase" dengan:
    judul: "Persentase Penjualan per Kategori"

// Langkah 7: Simpen hasilnya
keluarin per_kategori ke "ringkasan_penjualan.csv"
gambarrin data pakai "batang" simpen sebagai "grafik_penjualan.png"

tampilin "✅ Analisis selesai! Hasilnya udah disimpen ya."
```

## 23.2 Prediksi Harga Rumah

```nusadata
/*
   Program Prediksi Harga Rumah
   Dibuat oleh: Andi (Mahasiswa)
   Tanggal: 18 Agustus 2026
*/

// Langkah 1: Buka data
masukin data dari "data_rumah.csv"
tampilin data.lima_baris_pertama()

// Langkah 2: Bersihin data
bersihin data dari yang kosong

// Langkah 3: Pilih fitur yang relevan
punya data_model = data.ambil_kolom ["luas", "kamar", "garasi", "harga"]

// Langkah 4: Split data
punya data_latih, data_uji = data_model.pisah dengan:
    ratio: 0.8
    acak: bener
    seed: 42

// Langkah 5: Bangun model
punya model = bentuk ModelRegresi dengan "linear"
model.latih(data_latih, target: "harga")

// Langkah 6: Evaluasi model
punya prediksi = model.tebak(data_uji)
tampilin "=== HASIL EVALUASI ==="
tampilin "R2 Score: " + teks(model.r2_score())
tampilin "MAE: " + teks(model.mae())
tampilin "RMSE: " + teks(model.rmse())

// Langkah 7: Prediksi harga rumah baru
punya rumah_baru = {
    "luas": 120,
    "kamar": 3,
    "garasi": 1
}
punya harga_prediksi = model.tebak(rumah_baru)
tampilin "Harga prediksi rumah: Rp " + teks(harga_prediksi)

// Langkah 8: Visualisasi
gambarrin data pakai "titik" dari kolom "luas" dan "harga" dengan:
    judul: "Hubungan Luas vs Harga Rumah"
    label_x: "Luas (m²)"
    label_y: "Harga (Rp)"

// Langkah 9: Simpen model
simpen model ke "model_prediksi_rumah.nds"
tampilin "✅ Model berhasil disimpan!"
```

## 23.3 Analisis Sentimen Review Produk

```nusadata
/*
   Program Analisis Sentimen Review Produk
   Dibuat oleh: Mas Budi (Data Analyst)
   Tanggal: 18 Agustus 2026
*/

// Langkah 1: Buka data
masukin data dari "review_produk.csv"

// Langkah 2: Lihat data
tampilin data.lima_baris_pertama()

// Langkah 3: Bersihin teks
punya data_bersih = data.bersihin_kolom "review" dengan:
    lowercase: bener
    hapus_simbol: bener
    hapus_angka: bener

// Langkah 4: Analisis sentimen
punya data_sentimen = data_bersih.analisis_sentimen dari kolom "review"

// Langkah 5: Lihat hasil
tampilin "=== HASIL ANALISIS SENTIMEN ==="
tampilin data_sentimen.frekuensi("sentimen")

// Langkah 6: Gambarrin hasil
gambarrin data_sentimen pakai "lingkaran" dari kolom "sentimen" dan "persentase" dengan:
    judul: "Distribusi Sentimen Review Produk"

// Langkah 7: Cari review positif & negatif
tampilin "=== CONTOH REVIEW POSITIF ==="
punya positif = data_sentimen.saring("sentimen", "==", "positif")
tampilin positif.ambil_kolom ["review", "rating"].lima_baris_pertama()

tampilin "=== CONTOH REVIEW NEGATIF ==="
punya negatif = data_sentimen.saring("sentimen", "==", "negatif")
tampilin negatif.ambil_kolom ["review", "rating"].lima_baris_pertama()

// Langkah 8: Simpen hasil
keluarin data_sentimen ke "hasil_sentimen.csv"
tampilin "✅ Analisis sentimen selesai!"
```

---

# 24. Perbandingan dengan Python, R, SQL & Excel

## 24.1 Baca Data

```python
# Python
import pandas as pd
df = pd.read_csv('data.csv')
print(df.head())
```

```r
# R
data <- read.csv("data.csv")
print(head(data))
```

```sql
-- SQL
SELECT * FROM data LIMIT 5;
```

```nusadata
// NUSADATA
masukin data dari "data.csv"
tampilin data.lima_baris_pertama()
```

**Verdict:** NUSADATA lebih pendek dan natural 🏆

## 24.2 Hitung Rata-rata

```python
# Python
mean_price = df['harga'].mean()
print(f"Rata-rata harga: {mean_price}")
```

```r
# R
mean_price <- mean(data$harga)
cat("Rata-rata harga:", mean_price)
```

```nusadata
// NUSADATA
tampilin "Rata-rata harga: Rp " + teks(data.kolom("harga").rata_rata())
```

**Verdict:** NUSADATA lebih natural 🏆

## 24.3 Filter Data

```python
# Python
filtered = df[df['harga'] > 100000]
```

```r
# R
filtered <- data[data$harga > 100000,]
```

```nusadata
// NUSADATA
punya data_filtered = data.saring("harga", ">", 100000)
```

**Verdict:** NUSADATA lebih mudah dipahami 🏆

## 24.4 Buat Chart

```python
# Python
import matplotlib.pyplot as plt
plt.bar(df['kategori'], df['total'])
plt.title('Penjualan per Kategori')
plt.show()
```

```r
# R
barplot(data$total, names.arg=data$kategori, main="Penjualan per Kategori")
```

```nusadata
// NUSADATA
gambarrin data pakai "batang" dari kolom "kategori" dan "total" dengan:
    judul: "Penjualan per Kategori"
```

**Verdict:** NUSADATA lebih singkat dan jelas 🏆

## 24.5 Machine Learning

```python
# Python
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
model = RandomForestClassifier()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print("Akurasi:", accuracy_score(y_test, y_pred))
```

```r
# R
library(randomForest)
model <- randomForest(lulus ~ ., data=train_data)
predictions <- predict(model, test_data)
print(accuracy)
```

```nusadata
// NUSADATA
punya data_latih, data_uji = data.pisah dengan:
    ratio: 0.8
    seed: 42

punya model = bentuk ModelKlasifikasi dengan "hutan_acak"
model.latih(data_latih, target: "lulus")

punya prediksi = model.tebak(data_uji)
tampilin "Akurasi: " + teks(model.akurasi())
```

**Verdict:** NUSADATA lebih mudah dipahami pemula 🏆

---

# 25. Spesifikasi Teknis Lengkap

## 25.1 Requirement

### Minimum System
- **OS:** Windows 10+, macOS 10.15+, Linux (Ubuntu 20.04+)
- **Python:** 3.12 atau lebih baru
- **RAM:** 4 GB minimum, 8 GB recommended
- **Storage:** 500 MB untuk instalasi
- **Internet:** Diperlukan untuk install pertama kali

### Recommended
- **OS:** Windows 11, macOS 14+, Ubuntu 22.04+
- **Python:** 3.12+
- **RAM:** 16 GB atau lebih
- **Storage:** 2 GB atau lebih
- **Internet:** Untuk update dan package install

## 25.2 File Structure

```
project/
├── src/
│   ├── __init__.py
│   ├── lexer.py          # Tokenizer
│   ├── parser.py         # Parser (AST generator)
│   ├── codegen.py        # Python code generator
│   ├── runtime/
│   │   ├── __init__.py
│   │   ├── dataframe.py  # DataFrame operations
│   │   ├── stats.py      # Statistics engine
│   │   ├── chart.py      # Visualization engine
│   │   ├── ml.py         # Machine Learning engine
│   │   ├── clean.py      # Data cleaning engine
│   │   ├── db.py         # Database connector
│   │   └── realtime.py   # Real-time engine
│   └── cli/
│       ├── __init__.py
│       ├── main.py       # Main CLI entry
│       └── commands/     # CLI commands
├── tests/
│   ├── test_lexer.py
│   ├── test_parser.py
│   ├── test_codegen.py
│   └── test_runtime/
├── docs/
│   ├── tutorial/
│   ├── api/
│   └── examples/
├── packages/             # NUSADATA packages
├── setup.py
├── pyproject.toml
└── README.md
```

## 25.3 Performance Target

| Metrik | Target |
|--------|--------|
| Startup time | < 2 detik |
| Parse speed | > 10,000 baris/detik |
| Memory usage | < 500 MB untuk dataset 1M baris |
| Compilation | < 1 detik untuk file 1000 baris |
| ML Training | Secepat Python (overhead < 10%) |

## 25.4 Compatibility

- **Backward compatible** dengan Python 3.12+
- **Interoperable** dengan library Python (pandas, numpy, scikit-learn, dll)
- **Cross-platform:** Windows, macOS, Linux

---

# 26. CLI Tools & Cara Install

## 26.1 Instalasi

```bash
# Install NUSADATA
pip install nusadata

# Atau dengan installer khusus
curl -sSL https://install.nusadata.dev | bash

# Atau clone dari GitHub
git clone https://github.com/nusadata/nusadata
cd nusadata
pip install -e .
```

## 26.2 CLI Commands

```bash
# Jalankan file .nds
nusADATA jalankan program.nds

# Jalankan dengan interaktif
nusADATA mulai

# Buat project baru
nusADATA buat project_baru

# Install package
nusADATA install package_name

# Update NUSADATA
nusADATA update

# Lihat versi
nusADATA versi

# Jalankan test
nusADATA test

# Compile ke Python
nusADATA kompile program.nds

# Lihat dokumentasi
nusADATA dokumentasi
```

## 26.3 Interactive Mode (REPL)

```bash
$ nusADATA mulai

╔══════════════════════════════════════════════════════╗
║           NUSADATA Interactive Mode                  ║
║           Versi 1.0.0                                ║
║           Ketik "bantuan" untuk bantuan              ║
╚══════════════════════════════════════════════════════╝

nusadata> punya nama = "Budi"
nusadata> tampilin "Halo, " + nama + "!"
Halo, Budi!
nusadata> masukin data dari "contoh.csv"
Data berhasil dimuat: 1000 baris, 5 kolom
nusadata> tampilin data.ringkasan()
┌─────────────┬──────────┬──────────┐
│ Kolom       │ Count    │ Mean     │
├─────────────┼──────────┼──────────┤
│ harga       │ 1000     │ 150000   │
│ stok        │ 1000     │ 50       │
└─────────────┴──────────┴──────────┘
nusadata> gambarrin data pakai "batang" dari kolom "kategori" dan "total"
Grafik berhasil ditampilkan!
nusadata> keluar
Sampai jumpa! 👋
```

---

# 27. Panduan "Level SMP" — Mulai dari Nol

## 27.1 Apa itu NUSADATA?

NUSADATA adalah bahasa pemrograman untuk menganalisis data. Bayangkan kamu punya spreadsheet Excel yang bisa ngomong pakai bahasa Indonesia — itu dia NUSADATA!

## 27.2 Langkah 1: Install NUSADATA

Buka terminal (command prompt) di komputer kamu, lalu ketik:

```bash
pip install nusadata
```

Tunggu sampai selesai. Kalau udah, ketik:

```bash
nusADATA versi
```

Kalau muncul versi NUSADATA, berarti install berhasil! 🎉

## 27.3 Langkah 2: Mulai Nulis Kode

Buka Notepad atau aplikasi teks apapun, lalu tulis:

```nusadata
tampilin "Halo, Dunia!"
```

Simpan dengan nama `halo.nds`. Jalankan:

```bash
nusADATA jalankan halo.nds
```

Muncul tulisan "Halo, Dunia!" — selamat, kamu udah bisa coding! 🎉

## 27.4 Langkah 3: Pahami Syntax Dasar

### Variabel
```nusadata
punya nama = "Rina"
punya umur = 13
tampilin "Nama: " + nama
tampilin "Umur: " + teks(umur) + " tahun"
```

### If-Else
```nusadata
punya nilai = 85
kalo nilai >= 80:
    tampilin "Bagus! 🎉"
kalo_gak:
    tampilin "Ayo belajar lagi! 💪"
```

### Loop
```nusadata
ulang i dari 1 sampai 5:
    tampilin "Hitung ke-" + teks(i)
```

### Fungsi
```nusadata
aksi sapa(nama):
    tampilin "Halo, " + nama + "!"

sapa("Rina")
```

## 27.5 Langkah 4: Analisis Data Pertama

### Baca Data CSV
```nusadata
masukin data dari "data_sekolah.csv"
tampilin data.lima_baris_pertama()
```

### Hitung Statistik
```nusadata
tampilin "Rata-rata: " + teks(data.kolom("nilai").rata_rata())
tampilin "Tertinggi: " + teks(data.kolom("nilai").terbesar())
tampilin "Terendah: " + teks(data.kolom("nilai").terkecil())
```

### Buat Chart
```nusadata
gambarrin data pakai "batang" dari kolom "siswa" dan "nilai"
```

## 27.6 Langkah 5: Tips untuk Pemula

1. **Mulai dari yang simpel** — jangan langsung bikin program kompleks
2. **Baca error message** — NUSADATA selalu kasih tahu apa yang salah
3. **Coba-coba** — pakai mode interaktif (`nusADATA mulai`)
4. **Baca dokumentasi** — ada di `https://docs.nusadata.dev`
5. **Gabung komunitas** — join Discord/Telegram NUSADATA

---

# 28. Roadmap Pengembangan

## Phase 1: Foundation (Q1-Q2 2026)

| Milestone | Status | Deadline |
|-----------|--------|----------|
| Lexer & Parser | 🔄 In Progress | Maret 2026 |
| Code Generator | 🔄 In Progress | April 2026 |
| Core Runtime | 🔄 In Progress | Mei 2026 |
| CLI Tools | 🔄 In Progress | Juni 2026 |
| Unit Tests | 🔄 In Progress | Juni 2026 |

## Phase 2: Data Engine (Q2-Q3 2026)

| Milestone | Status | Deadline |
|-----------|--------|----------|
| DataFrame Engine | ⏳ Planned | Juli 2026 |
| Statistics Engine | ⏳ Planned | Agustus 2026 |
| Visualization Engine | ⏳ Planned | September 2026 |
| Data Cleaning Engine | ⏳ Planned | September 2026 |
| Database Connector | ⏳ Planned | Oktober 2026 |

## Phase 3: ML & Advanced (Q3-Q4 2026)

| Milestone | Status | Deadline |
|-----------|--------|----------|
| ML Engine (Sklearn) | ⏳ Planned | Oktober 2026 |
| Real-time Engine | ⏳ Planned | November 2026 |
| Package Manager | ⏳ Planned | November 2026 |
| Documentation | ⏳ Planned | Desember 2026 |
| Public Release v1.0 | ⏳ Planned | Desember 2026 |

## Phase 4: Ecosystem (2027)

| Milestone | Status | Deadline |
|-----------|--------|----------|
| IDE/VSCode Extension | ⏳ Planned | Q1 2027 |
| Online Playground | ⏳ Planned | Q1 2027 |
| Community Forum | ⏳ Planned | Q1 2027 |
| Certification Program | ⏳ Planned | Q2 2027 |
| Enterprise Features | ⏳ Planned | Q2 2027 |

---

# 29. Metrik Keberhasilan

## 29.1 Metrik Teknis

| Metrik | Target 2026 | Target 2027 |
|--------|-------------|-------------|
| GitHub Stars | 1,000+ | 10,000+ |
| Package Downloads | 10,000+ | 100,000+ |
| Active Contributors | 20+ | 100+ |
| Test Coverage | 80%+ | 90%+ |
| Bug Reports (Closed) | < 50 | < 100 |
| Response Time (Issues) | < 48 jam | < 24 jam |

## 29.2 Metrik Pengguna

| Metrik | Target 2026 | Target 2027 |
|--------|-------------|-------------|
| Registered Users | 5,000+ | 50,000+ |
| Monthly Active Users | 1,000+ | 10,000+ |
| Community Members | 2,000+ | 20,000+ |
| Tutorials Created | 50+ | 200+ |
| Companies Using | 10+ | 50+ |
| Universities Teaching | 5+ | 25+ |

## 29.3 Metrik Kualitas

| Metrik | Target |
|--------|--------|
| User Satisfaction (NPS) | > 50 |
| Documentation Quality | > 4.5/5 |
| Ease of Learning | > 4.5/5 |
| Performance vs Python | < 10% overhead |
| Feature Completeness | > 90% of Python data stack |

---

# 30. Risiko & Mitigasi

## 30.1 Risiko Teknis

| Risiko | Probabilitas | Impact | Mitigasi |
|--------|--------------|--------|----------|
| Performance overhead | Sedang | Tinggi | Optimasi transpiler, gunakan Polars |
| Python version compatibility | Rendah | Sedang | Test multi-version, pin dependencies |
| Library dependency issues | Sedang | Sedang | Vendor critical libs, maintain forks |
| Security vulnerabilities | Rendah | Tinggi | Regular audits, responsible disclosure |

## 30.2 Risiko Pasar

| Risiko | Probabilitas | Impact | Mitigasi |
|--------|--------------|--------|----------|
| Low adoption rate | Sedang | Tinggi | Free education program, partnerships |
| Competition from Python | Tinggi | Sedang | Differentiate on usability & localization |
| Community building slow | Sedang | Sedang | Active engagement, events, workshops |
| Monetization challenges | Sedang | Rendah | Open core model, enterprise features |

## 30.3 Risiko Operasional

| Risiko | Probabilitas | Impact | Mitigasi |
|--------|--------------|--------|----------|
| Core maintainer burnout | Sedang | Tinggi | Build team, distribute ownership |
| Funding issues | Sedang | Tinggi | Grants, sponsorships, enterprise |
| Legal/IP issues | Rendah | Tinggi | MIT license, CLA, legal review |
| Supply chain attacks | Rendah | Tinggi | Pin deps, verify hashes, audits |

---

# 31. Cheat Sheet Lengkap

## 31.1 Syntax Dasar

```nusadata
// Variabel
punya nama = "Budi"
punya umur = 17
punya aktif = bener

// Tampilin
tampilin "Halo, " + nama

// If-Else
kalo umur >= 17:
    tampilin "Dewasa"
atau_kalo umur >= 12:
    tampilin "Remaja"
kalo_gak:
    tampilin "Anak-anak"

// Loop
ulang i dari 1 sampai 5:
    tampilin teks(i)

// Fungsi
aksi tambah(a, b):
    balikin a + b
```

## 31.2 Data Operations

```nusadata
// Import
masukin data dari "file.csv"

// Info
tampilin data.info()
tampilin data.lima_baris_pertama()

// Filter
punya filtered = data.saring("harga", ">", 100000)

// Sort
punya sorted = data.urutin "harga" dengan "menurun"

// Group
punya grouped = data.kelompokin("kategori").jumlah()

// Aggregasi
tampilin data.kolom("harga").rata_rata()
tampilin data.kolom("harga").jumlah()

// Export
keluarin data ke "output.csv"
```

## 31.3 Visualisasi

```nusadata
// Chart
gambarrin data pakai "batang" dari kolom "x" dan "y"
gambarrin data pakai "garis" dari kolom "x" dan "y"
gambarrin data pakai "lingkaran" dari kolom "x" dan "y"
gambarrin data pakai "titik" dari kolom "x" dan "y"
gambarrin data pakai "histogram" dari kolom "x"

// Simpan chart
gambarrin data pakai "batang" simpen sebagai "chart.png"
```

## 31.4 Machine Learning

```nusadata
// Split
punya latih, uji = data.pisah dengan ratio: 0.8

// Model
punya model = bentuk ModelKlasifikasi dengan "random_forest"
model.latih(latih, target: "label")
punya prediksi = model.tebak(uji)

// Evaluasi
tampilin model.akurasi()
tampilin model.confusion_matrix()
```

## 31.5 Database

```nusadata
// Connect
sambung ke database "mysql://user:pass@localhost/db"

// Query
punya data = tanya "SELECT * FROM tabel"

// CRUD
tanya database "tabel" tambah dengan {...}
tanya database "tabel" update dengan {...} saring "id" == 1
tanya database "tabel" hapus saring "id" == 1

// Disconnect
putus
```

---

# 32. Glossary & Istilah

| Istilah | Arti | Bahasa Asing |
|---------|------|--------------|
| `punya` | Deklarasi variabel | `let`/`var`/`const` |
| `tampilin` | Cetak output | `print()` |
| `kalo` | Kondisi if | `if` |
| `kalo_gak` | Kondisi else | `else` |
| `atau_kalo` | Kondisi elif | `elif` |
| `ulang` | Perulangan | `loop`/`for`/`while` |
| `setiap` | For each | `for each`/`foreach` |
| `aksi` | Fungsi | `function`/`def` |
| `balikin` | Return value | `return` |
| `bentuk` | Class/Object | `class` |
| `pake` | Import library | `import` |
| `masukin` | Baca data | `read`/`load` |
| `keluarin` | Simpan data | `save`/`export` |
| `saring` | Filter data | `filter` |
| `urutin` | Sort data | `sort` |
| `kelompokin` | Group by | `groupby` |
| `gambarrin` | Visualisasi | `plot`/`chart` |
| `bersihin` | Data cleaning | `clean` |
| `tebakin` | Prediksi ML | `predict` |
| `latihin` | Training ML | `train` |
| `tanya` | Query database | `query` |
| `sambung` | Koneksi | `connect` |
| `putus` | Putus koneksi | `disconnect` |
| `simpen` | Simpan | `save` |
| `buka` | Buka file | `open`/`load` |
| `bener` | Boolean true | `true` |
| `salah` | Boolean false | `false` |
| `kosong` | Null/None | `null`/`None` |
| `coba` | Try block | `try` |
| `tangkap` | Catch block | `catch` |
| `akhirnya` | Finally block | `finally` |
| `lempar` | Throw error | `throw`/`raise` |
| `stop` | Break | `break` |
| `lanjut` | Continue | `continue` |

---

# 33. Kesimpulan

**NUSADATA** adalah jawaban atas kebutuhan Indonesia akan bahasa pemrograman data yang:

1. ✅ **Mudah dipahami** — syntax bahasa Indonesia Gen Z
2. ✅ **Powerful** — setara Python/R untuk data science
3. ✅ **Lengkap** — import, analisis, visualisasi, ML, database, real-time
4. ✅ **Profesional** — bisa dipakai di dunia kerja
5. ✅ **Nasionalis** 🇮🇩 — dibuat oleh anak bangsa, untuk anak bangsa
6. ✅ **2026 Ready** — dirilis tahun 2026

> **"NUSADATA — Data Kita, Bahasa Kita, Masa Depan Kita"** 🇮🇩

---

**Dokumen ini bersifat open source dan dapat diakses oleh siapapun.**

**Kontak:**
- GitHub: https://github.com/nusadata
- Website: https://nusadata.dev
- Discord: https://discord.gg/nusadata
- Email: hello@nusadata.dev

---

*Dokumen ini dibuat pada tanggal 18 Agustus 2026*
*Versi: 1.0.0*
*Status: Production-Ready Specification*
