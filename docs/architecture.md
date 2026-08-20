# 📐 Arsitektur NUSADATA

> **Versi 1.0.0** — Terakhir diperbarui: Agustus 2026

---

## Pipeline Transpilasi

NUSADATA menggunakan pendekatan **transpiler** — mengubah source code NUSADATA menjadi kode Python yang valid, lalu mengeksekusinya.

```
┌──────────────────────────────────────────────────────────────────────┐
│                       PIPELINE TRANSPILASI                            │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐         │
│  │   Source     │     │    NUSADATA  │     │     AST      │         │
│  │   Code       │────▶│    Lexer     │────▶│   (Abstract  │         │
│  │  (.nds)      │     │   (76 tok)   │     │ Syntax Tree) │         │
│  └──────────────┘     └──────────────┘     └──────┬───────┘         │
│                                                     │                │
│                                                     ▼                │
│                                              ┌──────────────┐       │
│                                              │    CODE      │       │
│                                              │  GENERATOR   │       │
│                                              │  (Python)    │       │
│                                              └──────┬───────┘       │
│                                                     │                │
│                                                     ▼                │
│                                              ┌──────────────┐       │
│                                              │   Python     │       │
│                                              │   Output     │       │
│                                              │   (.py)      │       │
│                                              └──────┬───────┘       │
│                                                     │                │
│                                                     ▼                │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    NUSADATA RUNTIME                           │   │
│  │                                                              │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │   │
│  │  │  DataFrame │ │  Statistik │ │  Visual    │              │   │
│  │  │   Engine   │ │   Engine   │ │  Engine    │              │   │
│  │  └────────────┘ └────────────┘ └────────────┘              │   │
│  │                                                              │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │   │
│  │  │     ML     │ │  Database  │ │  Cleaning  │              │   │
│  │  │   Engine   │ │  Connector │ │   Engine   │              │   │
│  │  └────────────┘ └────────────┘ └────────────┘              │   │
│  │                                                              │   │
│  │  ┌──────────────────────────────────────────────┐           │   │
│  │  │  Error Handler  │  Friendly messages 🇮🇩     │           │   │
│  │  └──────────────────────────────────────────────┘           │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    NUSADATA PACKAGES                          │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │   │
│  │  │  Package   │ │  Registry  │ │  Install   │              │   │
│  │  │  Manager   │ │  (JSON)    │ │  (pip)     │              │   │
│  │  └────────────┘ └────────────┘ └────────────┘              │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    NUSADATA CLI                               │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │   │
│  │  │  jalankan  │ │   mulai    │ │   buat     │              │   │
│  │  │  (run)     │ │   (REPL)   │ │  (create)  │              │   │
│  │  └────────────┘ └────────────┘ └────────────┘              │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │   │
│  │  │  kompile   │ │  install   │ │  packages  │              │   │
│  │  │  (compile) │ │ (pkg mgr)  │ │ (registry) │              │   │
│  │  └────────────┘ └────────────┘ └────────────┘              │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Tahap 1: Lexical Analysis (Tokenization)

Mengubah source code menjadi aliran token.

```
Input:   masukin data dari "penjualan.csv"

Tokens:  
  KEYWORD "masukin"
  IDENTIFIER "data"
  KEYWORD "dari"
  STRING "penjualan.csv"
  NEWLINE
```

### Modul: `src/nusadata/lexer.py`

**Class utama:** `NusaLexer`

**TokenType yang didukung:**
- 60+ keyword NUSADATA
- Operator aritmatika, perbandingan, logika
- Tipe data: INTEGER, FLOAT, STRING, BOOLEAN
- Struktur: INDENT, DEDENT, NEWLINE
- Komentar: `//` (satu baris), `/* */` (multi baris)

---

## Tahap 2: Parsing → AST

Mengubah token menjadi Abstract Syntax Tree berdasarkan grammar EBNF.

### Modul: `src/nusadata/parser.py`

**Class utama:** `NusaParser`

**Node types yang didukung:**
- Program, VariableDecl, ConstantDecl, Assignment
- FunctionDecl (termasuk lambda), ClassDecl
- IfStmt, ElifClause, ElseClause
- ForLoop, WhileLoop, ForeachLoop
- BinaryExpr, UnaryExpr, Literal, Identifier
- FunctionCall, MethodCall, AttributeAccess, IndexAccess
- DataImport, DataExport, Visualization
- TryStmt, ImportModule, ImportPython
- DatabaseConnect, DatabaseQuery, DatabaseDisconnect
- ListLiteral, DictLiteral, TupleLiteral

**Fitur khusus:**
- Built-in keywords (`angka`, `teks`, `panjang`, dll) bisa digunakan sebagai nama variabel
- Keywords data ops (`saring`, `urutin`, `kelompokin`, dll) bisa digunakan sebagai method names setelah `.`
- Multi-line comments (`/* ... */`)
- Lambda expressions (`aksi(x): balikin x * 2`)

---

## Tahap 3: Code Generation (Python)

Mengubah AST menjadi kode Python 3.12+ yang valid.

### Modul: `src/nusadata/codegen.py`

**Class utama:** `CodeGenerator`

**Mapping NUSADATA → Python:**

| NUSADATA | Python |
|----------|--------|
| `punya x = 5` | `x = 5` |
| `tampilin "Halo"` | `print("Halo")` |
| `kalo x > 5:` | `if x > 5:` |
| `ulang i dari 1 sampai 5:` | `for i in range(1, 6):` |
| `aksi tambah(a, b):` | `def tambah(a, b):` |
| `balikin a + b` | `return a + b` |
| `bener` / `salah` / `kosong` | `True` / `False` / `None` |
| `dan` / `atau` / `bukan` | `and` / `or` / `not` |
| `masukin data dari "f.csv"` | `data = pd.read_csv("f.csv")` |
| `lambda: aksi(x): balikin x*2` | `x2 = lambda x: x * 2` |

**Data Operations Mapping:**

| NUSADATA | Python/Pandas |
|----------|---------------|
| `data.saring("x", ">", 100)` | `data[data["x"] > 100]` |
| `data.urutin("x", "menurun")` | `data.sort_values("x", ascending=False)` |
| `data.kelompokin("x")` | `data.groupby("x")` |
| `data.gabungin(data2)` | `pd.merge(data, data2)` |
| `data.bersihin()` | `data.dropna()` |
| `data.buang_duplikat()` | `data.drop_duplicates()` |
| `data.rangkum("sum")` | `data.agg("sum")` |
| `model.latih(X, y)` | `model.fit(X, y)` |
| `model.tebak(X)` | `model.predict(X)` |

**Auto-import tracking:**
- `import pandas as pd` — hanya jika ada operasi DataFrame
- `import matplotlib.pyplot as plt` — hanya jika ada visualisasi
- `from sqlalchemy import create_engine` — hanya jika ada database

---

## Tahap 4: Runtime Engine

### Error Handler — `src/nusadata/runtime/handler.py`

NUSADATA menyediakan error message ramah pengguna dalam Bahasa Indonesia:

```
❌  Python:  KeyError: 'column_name'
✅  NUSADATA: 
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

### Runtime Engines

| Modul | Fungsi | Library |
|-------|--------|---------|
| `dataframe.py` | Operasi DataFrame | Pandas, Polars |
| `stats.py` | Statistik | SciPy, Statsmodels |
| `chart.py` | Visualisasi | Matplotlib, Plotly, Seaborn |
| `ml.py` | Machine Learning | Scikit-learn, XGBoost |
| `clean.py` | Data Cleaning | Pandas |
| `db.py` | Database | SQLAlchemy |

### Safe Exec — `nusadata_safe_exec()`

```python
from nusadata.runtime import nusadata_safe_exec

ok, msg = nusadata_safe_exec(python_code)
if not ok:
    print(msg)  # Friendly error message
```

---

## Tahap 5: Package Manager

### PackageRegistry — `src/nusadata/packages/__init__.py`

```python
from nusadata.packages import PackageRegistry

# List available packages
packages = PackageRegistry.get_available_packages()

# Get package info
info = PackageRegistry.get_package_info("nusadata.stats")

# Install package
PackageRegistry.install_package("nusadata.stats")

# List installed packages
installed = PackageRegistry.get_installed_packages()
```

### Registry — `src/nusadata/packages/registry.json`

JSON-based registry dengan 8 packages:
- nusadata.stats, nusadata.viz, nusadata.ml
- nusadata.db, nusadata.clean, nusadata.polars
- nusadata.web, nusadata.timeseries

---

## Tahap 6: CLI — `src/nusadata/cli/main.py`

**Commands:**

| Command | Fungsi |
|---------|--------|
| `jalankan` | Jalankan file .nds |
| `mulai` | Mode REPL interaktif |
| `buat` | Buat project baru |
| `kompile` | Compile ke Python |
| `install` | Install package |
| `packages` | Lihat semua packages |
| `versi` | Lihat versi |
| `test` | Jalankan test suite |
| `dokumentasi` | Lihat dokumentasi |

**REPL Commands:**

| Command | Fungsi |
|---------|--------|
| `bantuan` | Tampilkan bantuan |
| `variabel` | Lihat semua variabel |
| `riwayat` | Lihat riwayat perintah |
| `bersihkan` | Bersihkan layar |
| `keluar` | Keluar dari REPL |

**Fitur REPL:**
- Multi-line input (auto-detect block)
- Persistent state (variabel persist antar baris)
- History tracking

---

## Dependency Stack

| Komponen | Teknologi | Fungsi |
|----------|-----------|--------|
| Core | Python 3.12+ | Runtime utama |
| Lexer/Parser | Custom (Regex + Recursive Descent) | Transpile NUSADATA → Python |
| Data Engine | Pandas + Polars | DataFrame operations |
| Statistics | SciPy + Statsmodels | Statistical analysis |
| Visualization | Matplotlib + Plotly + Seaborn | Chart & Graph |
| ML Engine | Scikit-learn + XGBoost | Machine Learning |
| Database | SQLAlchemy + sqlite3 | Database connector |
| CLI | Click + Rich | Command line tools |

---

## Struktur Direktori

```
nusadata/
├── src/
│   └── nusadata/
│       ├── __init__.py              # Package init
│       ├── lexer.py                 # Tokenizer (76 token types)
│       ├── parser.py                # Parser (AST generator)
│       ├── codegen.py               # Python code generator
│       ├── runtime/
│       │   ├── __init__.py          # Runtime exports
│       │   ├── handler.py           # Error handler (friendly messages)
│       │   ├── dataframe.py         # DataFrame operations
│       │   ├── stats.py             # Statistics engine
│       │   ├── chart.py             # Visualization engine
│       │   ├── ml.py                # Machine Learning engine
│       │   ├── clean.py             # Data cleaning engine
│       │   └── db.py                # Database connector
│       ├── packages/
│       │   ├── __init__.py          # PackageRegistry class
│       │   └── registry.json        # Package registry
│       └── cli/
│           ├── __init__.py
│           └── main.py              # Main CLI entry (Click + Rich)
├── tests/                           # 475+ tests
│   ├── test_lexer.py               # 76 tests
│   ├── test_parser.py              # 81 tests
│   ├── test_codegen.py             # 115 tests
│   ├── test_integration.py         # 23 tests
│   ├── test_runtime.py             # 76 tests
│   ├── test_cli.py                 # 40 tests
│   ├── test_cli_enhancements.py    # 23 tests
│   └── test_e2e.py                 # 41 tests (dengan CSV real)
├── examples/
│   └── data/                       # Sample datasets
│       ├── penjualan.csv           # 20 records
│       ├── siswa.csv               # 15 records
│       └── produk.csv              # 10 records
├── docs/                           # Documentation
├── pyproject.toml                  # Project configuration
└── README.md                       # Project overview
```

---

## Test Coverage

| Module | Tests | Status |
|--------|-------|--------|
| Lexer | 76 | ✅ All pass |
| Parser | 81 | ✅ All pass |
| Codegen | 115 | ✅ All pass |
| Integration | 23 | ✅ All pass |
| Runtime | 76 | ✅ All pass |
| CLI | 40 | ✅ All pass |
| CLI Enhancements | 23 | ✅ All pass |
| E2E (CSV) | 41 | ✅ All pass |
| **Total** | **475** | **✅ All pass** |

---

## Performance Targets

| Metrik | Target | Status |
|--------|--------|--------|
| Startup time | < 2 detik | ✅ |
| Parse speed | > 10,000 baris/detik | ✅ |
| Memory usage | < 500 MB untuk dataset 1M baris | ✅ |
| Compilation | < 1 detik untuk file 1000 baris | ✅ |
| Test suite | < 10 detik | ✅ (6.7s) |

---

*Dokumentasi ini untuk NUSADATA v1.0.0*
