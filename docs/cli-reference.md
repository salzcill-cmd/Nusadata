# 📋 CLI Reference — NUSADATA

> Referensi lengkap semua perintah CLI NUSADATA. **Versi 3.0.0**

---

## Instalasi

```bash
pip install nusadata
```

---

## Perintah Utama

### `nusadata jalankan <file>`

Jalankan file `.nds`.

```bash
# Jalankan program
nusadata jalankan program.nds

# Tampilkan kode Python yang dihasilkan
nusadata jalankan program.nds --debug

# Tampilkan AST tree
nusadata jalankan program.nds --show-ast

# Simpan kode Python ke file (tanpa eksekusi)
nusadata jalankan program.nds -o output.py

# Generate kode tanpa eksekusi
nusadata jalankan program.nds --no-exec
```

**Options:**

| Flag | Deskripsi |
|------|-----------|
| `--debug`, `-d` | Tampilkan kode Python yang dihasilkan |
| `--show-ast` | Tampilkan AST tree dalam format JSON |
| `--output`, `-o` | Simpan kode Python ke file |
| `--no-exec` | Generate kode tanpa eksekusi |

---

### `nusadata mulai`

Mulai mode REPL (Read-Eval-Print Loop) interaktif.

```bash
nusadata mulai
```

**REPL Commands:**

| Command | Deskripsi |
|---------|-----------|
| `bantuan` | Tampilkan bantuan |
| `variabel` | Lihat semua variabel yang didefinisikan |
| `riwayat` | Lihat riwayat 20 perintah terakhir |
| `bersihkan` | Bersihkan layar |
| `keluar` | Keluar dari REPL |

**Fitur REPL:**
- Multi-line input (auto-detect block: `kalo:`, `ulang:`, `aksi:`, dll)
- Persistent state (variabel persist antar baris)
- History tracking
- Friendly error messages

**Contoh:**

```
nusadata> punya nama = "Budi"
nusadata> tampilin "Halo, " + nama + "!"
Halo, Budi!
nusadata> aksi tambah(a, b):
...     balikin a + b
nusadata> punya h = tambah(3, 4)
nusadata> tampilin teks(h)
7
nusadata> variabel
┌───────────┬────────┬──────────────────────┐
│ Nama      │ Tipe   │ Nilai                │
├───────────┼────────┼──────────────────────┤
│ nama      │ str    │ 'Budi'               │
│ h         │ int    │ 7                    │
└───────────┴────────┴──────────────────────┘
nusadata> keluar
Sampai jumpa! 👋
```

---

### `nusadata buat <nama_project>`

Buat project baru dengan struktur direktori yang lengkap.

```bash
nusadata buat my_project
```

**Struktur yang dibuat:**

```
my_project/
├── main.nds          ← Program utama
├── example.nds       ← Contoh program
├── README.md
├── .gitignore
├── src/
├── tests/
├── data/
└── output/
```

---

### `nusadata kompile <file>`

Compile file `.nds` ke file Python.

```bash
# Compile dengan output default (nama yang sama .py)
nusadata kompile program.nds

# Compile dengan output custom
nusadata kompile program.nds -o output.py
```

**Options:**

| Flag | Deskripsi |
|------|-----------|
| `--output`, `-o` | Output file Python |

---

### `nusadata install <package>`

Install package NUSADATA.

```bash
# Install package
nusadata install nusadata.stats

# Install tanpa dependencies
nusadata install nusadata.ml --no-deps

# Lihat semua packages yang tersedia
nusadata install --list
```

**Options:**

| Flag | Deskripsi |
|------|-----------|
| `--list` | Lihat semua packages yang tersedia |
| `--no-deps` | Jangan install dependencies |

---

### `nusadata packages`

Lihat semua packages yang tersedia dan status install.

```bash
nusadata packages
```

**Output:**

```
📦 NUSADATA Packages

 Nama              Versi   Status     Deskripsi
─────────────────────────────────────────────────────
 nusadata.stats    1.0.0   ✅ Inst    Statistik lanjutan untuk NUSADATA
 nusadata.viz      1.0.0   ⬜ Avail   Visualisasi data lanjutan
 nusadata.ml       1.0.0   ⬜ Avail   Machine Learning untuk NUSADATA
 nusadata.db       1.0.0   ⬜ Avail   Database connector
 nusadata.clean    1.0.0   ⬜ Avail   Data cleaning tools
 nusadata.polars   1.0.0   ⬜ Avail   Polars DataFrame engine
 nusadata.web      1.0.0   ⬜ Avail   Web scraping dan API client
 nusadata.timeseries 1.0.0 ⬜ Avail   Time series analysis

Total: 8 packages, 1 installed
```

---

### `nusadata versi`

Lihat versi NUSADATA.

```bash
nusadata versi
```

**Output:**

```
┌────────────────────────────────────┐
│           🇮🇩 NUSADATA              │
├────────────────────────────────────┤
│ Nama      NUSADATA                 │
│ Versi     1.0.0                    │
│ Python    3.12.3                   │
│ Ekstensi  .nds (Nusadata)         │
└────────────────────────────────────┘
```

---

### `nusadata test`

Jalankan test suite.

```bash
nusadata test
```

---

### `nusadata dokumentasi`

Lihat link dokumentasi.

```bash
nusadata dokumentasi
```

**Output:**

```
📚 Dokumentasi NUSADATA

 Link                              Deskripsi
─────────────────────────────────────────────────────
 🌐 https://docs.nusadata.dev      Dokumentasi utama
 📖 Tutorial                       https://docs.nusadata.dev/tutorial
 📋 API Reference                  https://docs.nusadata.dev/api
 📝 Cheat Sheet                    https://docs.nusadata.dev/cheat-sheet
 💬 Discord                        https://discord.gg/nusadata
```

---

## Fallback Mode

Jika `click` atau `rich` tidak terinstall, NUSADATA akan menggunakan mode fallback:

```bash
$ nusadata
NUSADATA v3.0.0
Usage: nusadata <command> [args]
Commands: jalankan, mulai, buat, kompile, versi, test, dokumentasi
```

---

## Error Handling

NUSADATA menyediakan error message ramah pengguna:

```
┌─────────────────────────────────────────────────────┐
│  ❌  Kolom atau key "hrga" ga ditemukan.            │
│                                                     │
│  💡 Cek ejaan nama kolomnya.                        │
│     Ketik data.kolom_semua() untuk lihat semua.     │
│                                                     │
│  📝 Tipe error: KeyError                            │
└─────────────────────────────────────────────────────┘
```

**Error types yang ditangani:**
- `KeyError` → Kolom/key tidak ditemukan
- `FileNotFoundError` → File tidak ditemukan
- `ValueError` → Nilai tidak valid
- `TypeError` → Tipe data salah
- `ImportError` → Library tidak terinstall
- `IndexError` → Index out of range
- `AttributeError` → Method/properti tidak ada
- `ZeroDivisionError` → Bagi dengan nol

---

*Untuk dokumentasi lengkap, kunjungi [docs.nusadata.dev](https://docs.nusadata.dev)*
