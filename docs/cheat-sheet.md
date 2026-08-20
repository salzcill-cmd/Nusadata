# 📝 Cheat Sheet NUSADATA

> **Versi 3.0.0** — Terakhir diperbarui: Agustus 2026

---

## 🚀 CLI Commands

```bash
nusadata jalankan program.nds          # Jalankan program
nusadata jalankan program.nds --debug  # Lihat kode Python
nusadata jalankan program.nds --show-ast  # Lihat AST tree
nusadata jalankan program.nds -o out.py   # Simpan ke file
nusadata jalankan program.nds --no-exec   # Hanya generate
nusadata kompile program.nds           # Compile ke .py
nusadata mulai                         # Mode REPL interaktif
nusadata buat project_baru             # Buat project baru
nusadata install nusadata.stats        # Install package
nusadata packages                      # Lihat semua packages
nusadata versi                         # Lihat versi
nusadata dokumentasi                   # Lihat dokumentasi
```

### REPL Commands

```
nusadata> bantuan     # Tampilkan bantuan
nusadata> variabel    # Lihat semua variabel
nusadata> riwayat     # Lihat riwayat perintah
nusadata> bersihkan   # Bersihkan layar
nusadata> keluar      # Keluar dari REPL
```

---

## 📝 Syntax Dasar

### Variabel

```nusadata
punya nama = "Budi"
punya umur = 17
punya aktif = bener
punya alamat = kosong
```

### Konstanta

```nusadata
konstanta PI = 3.14159
konstanta PORT = 8080
```

### Tampilin (Print)

```nusadata
tampilin "Halo, Dunia!"
tampilin "Nama: " + nama
tampilin "Umur: " + teks(umur) + " tahun"
tampilin "A:", "B", "C"          // dengan separator spasi
```

### Kondisi (If-Else)

```nusadata
kalo umur >= 17:
    tampilin "Dewasa"
atau_kalo umur >= 12:
    tampilin "Remaja"
kalo_gak:
    tampilin "Anak-anak"
```

### Loop

```nusadata
// For loop
ulang i dari 1 sampai 5:
    tampilin teks(i)

// For loop dengan step
ulang i dari 0 sampai 10 step 2:
    tampilin "Genap: " + teks(i)

// While loop
punya hitungan = 1
ulang hitungan <= 5:
    tampilin "Hitungan: " + teks(hitungan)
    hitungan = hitungan + 1

// For each loop
punya buah = ["apel", "mangga", "jeruk"]
setiap b dalam buah:
    tampilin "Buah: " + b

// Break & Continue
ulang i dari 1 sampai 100:
    kalo i > 5:
        stop
    tampilin teks(i)

ulang i dari 1 sampai 10:
    kalo i % 2 == 0:
        lanjut
    tampilin "Ganjil: " + teks(i)
```

### Assignment Compound

```nusadata
punya x = 10
x += 5     // x = 15
x -= 3     // x = 12
x *= 2     // x = 24
x /= 4     // x = 6
x %= 5     // x = 1
x **= 3    // x = 216
```

### Fungsi

```nusadata
// Fungsi sederhana
aksi sapa():
    tampilin "Halo, selamat datang!"

// Fungsi dengan parameter
aksi sapa_orang(nama):
    tampilin "Halo, " + nama + "!"

// Fungsi dengan return
aksi tambah(a, b):
    balikin a + b

// Fungsi dengan default parameter
aksi sapa(nama = "Teman", sapaan = "Halo"):
    balikin sapaan + ", " + nama + "!"

// Lambda
punya kali_dua = aksi(x): balikin x * 2

// Rekursif
aksi faktorial(n):
    kalo n <= 1:
        balikin 1
    balikin n * faktorial(n - 1)
```

### Class (Bentuk)

```nusadata
bentuk Produk:
    nama: teks
    harga: angka
    stok: angka = 0

    aksi tampilkan_info():
        tampilin self.nama + " - " + format_rupiah(self.harga)

    aksi tersedia():
        balikin self.stok > 0

// Pewarisan
bentuk Kucing dari Hewan:
    warna: teks

    aksi mengeong():
        tampilin "Meong~"
```

### Error Handling

```nusadata
coba:
    punya data = masukin dari "file.csv"
tangkap error:
    tampilin "Error: " + teks(error)
akhirnya:
    tampilin "Selesai"
```

---

## 📊 Data Operations

### Import Data

```nusadata
// CSV
masukin data dari "penjualan.csv"

// Excel
masukin data dari excel dari "laporan.xlsx"

// JSON
masukin data dari json dari "data.json"
```

### Info Data

```nusadata
tampilin data.lima_baris_pertama()    // head()
tampilin data.info()                  // info()
tampilin data.ringkasan()             // describe()
tampilin data.tipe_data()             // dtypes
tampilin "Baris: " + teks(data.jumlah_baris())
tampilin "Kolom: " + teks(data.jumlah_kolom())
tampilin "Missing: " + teks(data.yang_kosong())
tampilin "Duplikat: " + teks(data.yang_duplikat())
tampilin data.kualitas()              // ringkasan kualitas
```

### Kolom Access

```nusadata
tampilin data.kolom("harga")          // data["harga"]
```

### Filter (Saring)

```nusadata
// Filter dengan operator
punya filtered = data.saring("harga", ">", 100000)

// Filter dengan boolean expression
punya filtered = data[data["harga"] > 100000]

// Filter kategori
punya teknologi = data[data["kategori"] == "Teknologi"]
```

### Sort (Urutin)

```nusadata
// Sort ascending (default)
punya sorted = data.urutin("tanggal")

// Sort descending
punya sorted = data.urutin("tanggal", "menurun")
```

### Group By (Kelompokin)

```nusadata
// Group by dengan count
punya grouped = data.kelompokin("kategori").jumlah()

// Group by dengan sum
punya grouped = data.kelompokin("kategori").agg({"total": "sum"})

// Group by dengan multiple aggregasi
punya grouped = data.kelompokin("kategori").agg({
    "harga": "mean",
    "stok": "sum"
})
```

### Merge (Gabungin)

```nusadata
punya merged = data.gabungin(data2)
```

### Clean (Bersihin)

```nusadata
// Hapus missing values
punya bersih = data.bersihin()

// Hapus duplikat
punya unik = data.buang_duplikat()

// Rename kolom
punya baru = data.ganti_nama({"old_name": "new_name"})

// Drop kolom
punya baru = data.buang_kolom(["kolom_gak_perlu"])

// Ambil kolom tertentu
punya baru = data.ambil_kolom(["nama", "harga"])

// Ubah tipe data
punya baru = data.ganti_tipe("int64")

// Tambah kolom baru
punya data = data.tambah_kolom("total", "harga" * "kuantitas")
```

### Aggregate (Rangkum)

```nusadata
punya total = data.rangkum("sum")
```

### Export Data

```nusadata
keluarin data dari "output.csv"
keluarin data dari "laporan.xlsx"
```

---

## 📈 Statistik

```nusadata
// Mean / Rata-rata
tampilin data.kolom("harga").rata_rata()

// Median / Tengah
tampilin data.kolom("harga").tengah()

// Modus / Paling Banyak
tampilin data.kolom("warna").paling_banyak()

// Std Dev / Sebaran
tampilin data.kolom("harga").sebaran()

// Variance / Penyebaran
tampilin data.kolom("harga").penyebaran()

// Min / Terkecil
tampilin data.kolom("harga").terkecil()

// Max / Terbesar
tampilin data.kolom("harga").terbesar()

// Sum / Jumlah
tampilin data.kolom("total").jumlah()

// Count / Banyak
tampilin data.kolom("nama").banyak()

// Percentil / Persentil
tampilin data.kolom("harga").persentil(25)

// Korelasi
tampilin data.korelasi()
tampilin data.hubungan("umur", "pendapatan")

// Frekuensi
tampilin data.frekuensi("kategori")
tampilin data.persentase("kategori")

// Outlier Detection
punya outlier = data.cari_outlier("harga")
punya bersih = data.buang_outlier("harga")
```

---

## 📊 Visualisasi

```nusadata
// Bar Chart
gambarrin data pakai "batang" dari kolom "kategori" dan "total"

// Line Chart
gambarrin data pakai "garis" dari kolom "tanggal" dan "penjualan"

// Pie Chart
gambarrin data pakai "lingkaran" dari kolom "total" dan "kategori"

// Scatter Plot
gambarrin data pakai "titik" dari kolom "umur" dan "pendapatan"

// Histogram
gambarrin data pakai "histogram" dari kolom "umur"

// Box Plot
gambarrin data pakai "kotak" dari kolom "harga"
```

---

## 🤖 Machine Learning

### Train & Predict

```nusadata
// Latih model
model.latih(data_latih, y_latih)

// Prediksi
punya prediksi = model.tebak(data_uji)

// Evaluasi
tampilin model.akurasi()
```

### Model Operations

```nusadata
// Model labels (clustering)
punya label = model.label()

// Model centers (clustering)
tampilin model.pusat()
```

---

## 🗄️ Database

```nusadata
// Connect
sambung ke database "mysql://user:pass@localhost/toko"

// Query
punya data = tanya "SELECT * FROM produk WHERE harga > 100000"

// Disconnect
putus
```

---

## 🔄 Konversi Tipe

```nusadata
punya angka = angka("100")           // 100
punya teks = teks(100)               // "100"
punya des = desimal("3.14")          // 3.14
punya bool1 = bener_dari(1)          // bener
punya daftar = daftar("a,b,c")       // ["a", "b", "c"]
tampilin panjang(buah)               // len(buah)
```

---

## 📦 Packages

```bash
# Install package
nusadata install nusadata.stats

# Lihat semua packages
nusadata packages

# Install tanpa dependencies
nusadata install nusadata.ml --no-deps
```

### Packages Tersedia

| Package | Deskripsi | Dependencies |
|---------|-----------|-------------|
| `nusadata.stats` | Statistik lanjutan | scipy, statsmodels |
| `nusadata.viz` | Visualisasi data | matplotlib, seaborn, plotly |
| `nusadata.ml` | Machine Learning | scikit-learn, xgboost |
| `nusadata.db` | Database connector | sqlalchemy |
| `nusadata.clean` | Data cleaning | pandas |
| `nusadata.polars` | Polars DataFrame | polars |
| `nusadata.web` | Web scraping & API | httpx, beautifulsoup4 |
| `nusadata.timeseries` | Time series analysis | statsmodels, pmdarima |

---

## 💬 Komentar

```nusadata
// Komentar satu baris

/*
   Komentar multi baris
   Bisa panjang sesuka hati
*/

tampilin "Kode ini tetap jalan" // Komentar di akhir baris juga bisa
```

---

## 🆕 Fitur V3.0.0

### Exception Raising

```nusadata
// Raise exception
lempar ValueError("angka harus positif!")

// Raise dengan variabel
punya msg = "data tidak valid"
lempar RuntimeError(msg)
```

### Exception Chaining

```nusadata
// Chain exceptions (raise ... from cause)
coba:
    punya data = ambil_dari_sumber()
tangkap e:
    lempar RuntimeError("gagal memproses") dari e
```

### Dict Comprehension

```nusadata
// Buat dictionary dari operasi
punya harga = {"apel": 5000, "mangga": 8000}
punya diskon = {k: v * 90 / 100 untuk k, v dalam harga.items()}

// Filter dengan kondisi
punya mahal = {k: v untuk k, v dalam harga.items() kalau v > 7000}
```

### Set Comprehension

```nusadata
// Buat set unik
punya nilai = [85, 92, 78, 92, 85]
punya unik = {x untuk x dalam nilai}

// Filter set
punya lolos = {x untuk x dalam nilai kalau x >= 80}
```

### Do-While Loop

```nusadata
// Loop yang minimal sekali dijalankan
punya i = 0
ulang:
    i += 1
    tampilin teks(i)
kalo i < 5
```

### Import From

```nusadata
// Import specific name from module
pake Path dari pathlib
pake datetime dari datetime
pake sqrt, pi dari math

// Gunakan langsung
punya p = Path(".")
punya waktu = datetime.now()
```

### Slice Notation

```nusadata
punya data = [10, 20, 30, 40, 50]

// Basic slice
tampilin data[1:3]      // [20, 30]
tampilin data[:3]       // [10, 20, 30]
tampilin data[2:]       // [30, 40, 50]

// Step slice
tampilin data[::2]      // [10, 30, 50]
tampilin data[1:4:2]    // [20, 40]

// String slice
punya teks = "NUSADATA"
tampilin teks[0:4]      // "NUSA"
```

### Global & Nonlocal

```nusadata
// Global variable
punya counter = 0
aksi tambah():
    global counter
    counter += 1

// Nonlocal variable
aksi buat_penghitung():
    punya hitung = 0
    aksi increment():
        nonlokal hitung
        hitung += 1
    increment()
    balikin hitung
```

### Keyword "kalau"

```nusadata
// "kalau" bisa digunakan sebagai alternatif "kalo"
punya skor = 85

kalau skor >= 90:
    tampilin "A"
atau_kalo skor >= 80:
    tampilin "B"
kalo_gak:
    tampilin "C"
```

---

## 🔤 Keyword Lengkap

### Keyword Inti

| Konsep | Keyword |
|--------|---------|
| Variabel | `punya` |
| Konstanta | `konstanta` |
| Fungsi | `aksi` |
| Class | `bentuk` |
| Return | `balikin` |
| Tampil | `tampilin` |
| Import Module | `pake` |
| Import Python | `pake_python` |
| Alias | `sebagai` |
| True | `bener` |
| False | `salah` |
| Null | `kosong` |
| Break | `stop` |
| Continue | `lanjut` |

### Keyword Kondisi

| Konsep | Keyword |
|--------|---------|
| If | `kalo` |
| Else | `kalo_gak` |
| Elif | `atau_kalo` |
| And | `dan` |
| Or | `atau` |
| Not | `bukan` |

### Keyword Loop

| Konsep | Keyword |
|--------|---------|
| Loop | `ulang` |
| For Each | `setiap` |
| In | `dalam` |
| From | `dari` |
| To | `sampai` |
| Step | `step` |

### Keyword Data

| Konsep | Keyword |
|--------|---------|
| Import Data | `masukin` |
| Export Data | `keluarin` |
| Filter | `saring` |
| Sort | `urutin` |
| Group | `kelompokin` |
| Merge | `gabungin` |
| Clean | `bersihin` |
| Aggregate | `rangkum` |
| Visualize | `gambarrin` |

### Keyword Database

| Konsep | Keyword |
|--------|---------|
| Connect | `sambung` |
| Query | `tanya` |
| Disconnect | `putus` |

### Keyword Error Handling

| Konsep | Keyword |
|--------|---------|
| Try | `coba` |
| Catch | `tangkap` |
| Finally | `akhirnya` |
| Raise | `lempar` |

### Keyword V3.0.0

| Konsep | Keyword |
|--------|---------|
| Raise | `lempar` |
| Chaining | `lempar ... dari` |
| Global | `global` |
| Nonlocal | `nonlokal` |
| Import From | `pake ... dari` |
| Yield | `hasilkan` |
| Context Manager | `pakai_ctx` |
| Assert | `pastikan` |
| Log | `catat` |
| Decorator | `@dekorator` |
| Match | `cocokkan` |
| Enum | `jenis` |
| Walrus | `:=` |

### Keyword Alternatif

| Konsep | Keyword Utama | Alternatif |
|--------|---------------|------------|
| If | `kalo` | `kalau` |

---

*Untuk dokumentasi lengkap, kunjungi [docs.nusadata.dev](https://docs.nusadata.dev)*
