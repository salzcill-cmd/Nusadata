# 📚 Contoh Program NUSADATA

> Contoh program bertingkat dari dasar hingga lanjutan.

---

## 🟢 Level 1: Dasar

### Hello World

```nusadata
tampilin "Halo, Dunia! 🇮🇩"
```

### Variabel

```nusadata
punya nama = "Budi"
punya umur = 17
punya aktif = bener

tampilin "Nama: " + nama
tampilin "Umur: " + teks(umur) + " tahun"
tampilin "Aktif: " + teks(aktif)
```

### Kalkulasi

```nusadata
punya a = 10
punya b = 3

tampilin teks(a + b)    // 13
tampilin teks(a - b)    // 7
tampilin teks(a * b)    // 30
tampilin teks(a / b)    // 3.333...
tampilin teks(a ** b)   // 1000
```

### Kondisi

```nusadata
punya nilai = 85

kalo nilai >= 90:
    tampilin "A - Sangat Bagus! 🎉"
atau_kalo nilai >= 80:
    tampilin "B - Bagus! 👍"
atau_kalo nilai >= 70:
    tampilin "C - Lumayan"
kalo_gak:
    tampilin "D - Perlu belajar lagi"
```

### Loop

```nusadata
// Hitung 1 sampai 5
ulang i dari 1 sampai 5:
    tampilin "Hitung ke-" + teks(i)

// Hitung genap
ulang i dari 0 sampai 10 step 2:
    tampilin "Genap: " + teks(i)

// While loop
punya hitungan = 1
ulang hitungan <= 5:
    tampilin "Hitungan: " + teks(hitungan)
    hitungan = hitungan + 1
```

---

## 🟡 Level 2: Menengah

### Fungsi

```nusadata
// Fungsi dengan return
aksi tambah(a, b):
    balikin a + b

// Fungsi dengan default parameter
aksi sapa(nama = "Teman"):
    balikin "Halo, " + nama + "!"

// Lambda
punya kali_dua = aksi(x): balikin x * 2

// Rekursif
aksi faktorial(n):
    kalo n <= 1:
        balikin 1
    balikin n * faktorial(n - 1)

tampilin "3 + 4 = " + teks(tambah(3, 4))
tampilin "5! = " + teks(faktorial(5))
```

### Class

```nusadata
bentuk Produk:
    nama: teks
    harga: angka
    stok: angka = 0

    aksi tampilkan_info():
        tampilin self.nama + " - Rp" + format_rupiah(self.harga)

    aksi tersedia():
        balikin self.stok > 0

// Membuat instance
punya laptop = Produk()
laptop.nama = "Laptop ASUS"
laptop.harga = 12000000
laptop.stok = 5

laptop.tampilkan_info()  // "Laptop ASUS - Rp12.000.000"
kalo laptop.tersedia():
    tampilin "Tersedia!"
```

### List & Dictionary

```nusadata
// List
punya buah = ["apel", "mangga", "jeruk"]
setiap b dalam buah:
    tampilin "Buah: " + b

// Dictionary
punya pengguna = {
    "nama": "Raka",
    "umur": 17,
    "hobi": ["coding", "gaming"]
}

tampilin pengguna["nama"]
```

### For Each

```nusadata
punya angka = [1, 2, 3, 4, 5]
punya total = 0

setiap n dalam angka:
    total += n

tampilin "Total: " + teks(total)  // 15
```

### Error Handling

```nusadata
coba:
    punya angka = angka("abc")
tangkap error:
    tampilin "Error: " + teks(error)
akhirnya:
    tampilin "Selesai"
```

---

## 🟠 Level 3: Data Analysis

### Baca & Info CSV

```nusadata
// Baca data
masukin data dari "penjualan.csv"

// Lihat info
tampilin data.lima_baris_pertama()
tampilin "Total baris: " + teks(data.jumlah_baris())
tampilin "Total kolom: " + teks(data.jumlah_kolom())
```

### Filter & Sort

```nusadata
masukin data dari "penjualan.csv"

// Filter data
punya teknologi = data[data["kategori"] == "Teknologi"]
tampilin "Produk Teknologi: " + teks(teknologi.jumlah_baris())

// Filter harga tinggi
punya mahal = data[data["harga"] > 1000000]
tampilin "Produk mahal: " + teks(mahal.jumlah_baris())

// Sort data
punya terurut = data.urutin("total", "menurun")
tampilin terurut.lima_baris_pertama()
```

### Statistik

```nusadata
masukin data dari "penjualan.csv"

// Statistik deskriptif
tampilin "Rata-rata harga: " + teks(data.kolom("harga").rata_rata())
tampilin "Median harga: " + teks(data.kolom("harga").tengah())
tampilin "Min harga: " + teks(data.kolom("harga").terkecil())
tampilin "Max harga: " + teks(data.kolom("harga").terbesar())
tampilin "Total penjualan: " + teks(data.kolom("total").jumlah())

// Ringkasan lengkap
tampilin data.ringkasan()
```

### Group By

```nusadata
masukin data dari "penjualan.csv"

// Group by kategori
punya grouped = data.kelompokin("kategori").agg({"total": "sum"})
tampilin grouped
```

### Data Cleaning

```nusadata
masukin data dari "penjualan.csv"

// Cek kualitas
tampilin "Missing: " + teks(data.yang_kosong())
tampilin "Duplikat: " + teks(data.yang_duplikat())

// Bersihkan data
punya bersih = data.bersihin()
punya unik = bersih.buang_duplikat()
tampilin "Data bersih: " + teks(unik.jumlah_baris()) + " baris"
```

### Visualisasi

```nusadata
masukin data dari "penjualan.csv"

// Bar chart
gambarrin data pakai "batang" dari kolom "kategori" dan "total"

// Pie chart
gambarrin data pakai "lingkaran" dari kolom "total" dan "kategori"
```

---

## 🔴 Level 4: Program Lengkap

### Analisis Penjualan

```nusadata
// === ANALISIS PENJUALAN LENGKAP ===

// 1. Baca data
masukin data dari "penjualan.csv"

// 2. Info dasar
tampilin "=== INFO DATA ==="
tampilin "Total transaksi: " + teks(data.jumlah_baris())
tampilin "Total kolom: " + teks(data.jumlah_kolom())

// 3. Statistik
tampilin "\n=== STATISTIK ==="
punya rata_rata = data.kolom("harga").rata_rata()
punya total_penjualan = data.kolom("total").jumlah()
tampilin "Rata-rata harga: " + teks(rata_rata)
tampilin "Total penjualan: " + teks(total_penjualan)

// 4. Filter
tampilin "\n=== FILTER ==="
punya teknologi = data[data["kategori"] == "Teknologi"]
punya makanan = data[data["kategori"] == "Makanan"]
tampilin "Produk Teknologi: " + teks(teknologi.jumlah_baris())
tampilin "Produk Makanan: " + teks(makanan.jumlah_baris())

// 5. Sort
tampilin "\n=== TOP 5 PENJUALAN ==="
punya top5 = data.urutin("total", "menurun")
tampilin top5.lima_baris_pertama()

// 6. Group By
tampilin "\n=== TOTAL PER KATEGORI ==="
punya per_kategori = data.kelompokin("kategori").agg({"total": "sum"})
tampilin per_kategori

// 7. Export
keluarin data dari "hasil_analisis.csv"
```

### Analisis Siswa

```nusadata
// === ANALISIS DATA SISWA ===

masukin data dari "siswa.csv"

// Info
tampilin "Jumlah siswa: " + teks(data.jumlah_baris())

// Statistik per mata pelajaran
tampilin "\n=== RATA-RATA NILAI ==="
tampilin "Bahasa: " + teks(data.kolom("nilai_bahasa").rata_rata())
tampilin "Matematika: " + teks(data.kolom("nilai_matematika").rata_rata())
tampilin "IPA: " + teks(data.kolom("nilai_ipa").rata_rata())

// Filter lulus/tidak lulus
punya lulus = data[data["status"] == "Lulus"]
punya tidak_lulus = data[data["status"] == "Tidak Lulus"]
tampilin "\n=== STATUS ==="
tampilin "Lulus: " + teks(lulus.jumlah_baris())
tampilin "Tidak Lulus: " + teks(tidak_lulus.jumlah_baris())

// Sort by rata-rata
punya terbaik = data.urutin("rata_rata", "menurun")
tampilin "\n=== TOP 5 SISWA ==="
tampilin terbaik.lima_baris_pertama()
```

### Program Multi-File

```nusadata
// === PROGRAM MULTI-DATASET ===

// Baca multiple dataset
masukin data_penjualan dari "penjualan.csv"
masukin data_produk dari "produk.csv"

// Analisis penjualan
tampilin "=== PENJUALAN ==="
tampilin "Total transaksi: " + teks(data_penjualan.jumlah_baris())
tampilin "Total omzet: " + teks(data_penjualan.kolom("total").jumlah())

// Analisis produk
tampilin "\n=== PRODUK ==="
tampilin "Jumlah produk: " + teks(data_produk.jumlah_baris())
tampilin "Harga rata-rata: " + teks(data_produk.kolom("harga").rata_rata())

// Funnel analysis
punya produk_teknologi = data_produk[data_produk["kategori"] == "Teknologi"]
tampilin "Produk Teknologi: " + teks(produk_teknologi.jumlah_baris())
```

---

## 💡 Tips & Tricks

### Komentar

```nusadata
// Komentar satu baris

/*
   Komentar multi baris
   Bisa panjang sesuka hati
*/

tampilin "Kode ini tetap jalan" // Komentar di akhir baris
```

### Operator Compound

```nusadata
punya x = 10
x += 5     // x = 15
x -= 3     // x = 12
x *= 2     // x = 24
x /= 4     // x = 6
x %= 5     // x = 1
x **= 3    // x = 216
```

### Konversi Tipe

```nusadata
punya angka = angka("100")           // 100
punya teks = teks(100)               // "100"
punya des = desimal("3.14")          // 3.14
punya bool1 = bener_dari(1)          // bener
punya daftar = daftar("a,b,c")       // ["a", "b", "c"]
```

### Break & Continue

```nusadata
// Stop loop
ulang i dari 1 sampai 100:
    kalo i > 5:
        stop
    tampilin teks(i)

// Skip iterasi
ulang i dari 1 sampai 10:
    kalo i % 2 == 0:
        lanjut
    tampilin "Ganjil: " + teks(i)
```

---

---

## 🟣 Level 5: V3.0.0 Features

### Exception Raising & Chaining

```nusadata
// Fungsi validasi dengan raise
aksi validasi_email(email):
    kalo panjang(email) < 5:
        lempar ValueError("Email terlalu pendek!")
    kalo "@" bukan email:
        lempar ValueError("Email tidak valid!")
    balikin bener

// Exception chaining
aksi proses_user(data):
    coba:
        punya email = data["email"]
        validasi_email(email)
    tangkap e:
        lempar RuntimeError("Gagal proses user") dari e

coba:
    proses_user({"email": "ab"})
tangkap e:
    tampilin "Error: " + teks(e)
```

### Dict & Set Comprehension

```nusadata
punya harga = {"apel": 5000, "mangga": 8000, "jeruk": 6000}

// Dict comprehension: diskon 10%
punya diskon = {k: v * 9 / 10 untuk k, v dalam harga.items()}

// Dict comprehension: filter
punya mahal = {k: v untuk k, v dalam harga.items() kalau v > 7000}

// Set comprehension: ambil nilai unik
punya angka = [1, 2, 2, 3, 3, 3]
punya unik = {x untuk x dalam angka}
tampilin teks(panjang(unik))  // 3
```

### Do-While Loop

```nusadata
// Loop minimal sekali dijalankan
punya input_user = ""
ulang:
    input_user = baca_input("Masukkan nama: ")
kalo panjang(input_user) < 2
```

### Import From

```nusadata
// Import langsung dari module
pake Path dari pathlib
pake datetime dari datetime

punya p = Path("data")
punya waktu = datetime.now()
tampilin "Waktu: " + teks(waktu)
```

### Slice Notation

```nusadata
punya data = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

// Ambil 5 data pertama
punya top5 = data[:5]

// Ambil 5 data terakhir
punya bottom5 = data[5:]

// Ambil data ganjil (index 1, 3, 5, ...)
punya genap = data[::2]

// String slicing
punya nama = "NUSADATA"
tampilin nama[0:4]  // "NUSA"
```

### Global & Nonlocal

```nusadata
punya counter = 0

aksi tambah_counter():
    global counter
    counter += 1

// Nonlocal untuk closure
aksi buat_penghitung():
    punya hitung = 0
    aksi increment():
        nonlokal hitung
        hitung += 1
    balikin increment

punya hitung = buat_penghitung()
hitung()  // hitung = 1
hitung()  // hitung = 2
```

### Decorators & Generators

```nusadata
// Decorator
@staticmethod
aksi sapa():
    tampilin "Halo!"

// Generator dengan yield
aksi fibonacci(n):
    punya a, b = 0, 1
    ulang i dari 0 sampai n:
        hasilkan a
        a, b = b, a + b

punya fib = list(fibonacci(10))
tampilin teks(fib)
```

---

*Untuk cheat sheet lengkap, lihat [Cheat Sheet](cheat-sheet.md)*
