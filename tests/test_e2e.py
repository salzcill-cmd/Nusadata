"""
End-to-End Tests untuk NUSADATA

Menguji pipeline lengkap dengan dataset CSV nyata:
    Source (.nds) → Lexer → Parser → AST → Codegen → Python → Eksekusi → Output

Test Cases:
    1. Baca CSV → Info Data
    2. Baca CSV → Filter → Sort
    3. Baca CSV → GroupBy → Aggregasi
    4. Baca CSV → Statistik Deskriptif
    5. Baca CSV → Kondisi & Perulangan
    6. Baca CSV → Fungsi & Return
    7. Baca CSV → Program Lengkap
    8. Baca CSV → Error Handling
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser
from nusadata.codegen import CodeGenerator
from nusadata.runtime import nusadata_safe_exec


DATA_DIR = Path(__file__).parent.parent / "examples" / "data"


# =============================================================================
# Helper
# =============================================================================

def run_nds(code: str) -> tuple[bool, dict]:
    """
    Transpile dan eksekusi kode NUSADATA.

    Returns:
        (success, exec_globals)
    """
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    python_code = CodeGenerator().generate(ast)
    globals_dict: dict = {"__name__": "__main__"}
    ok, msg = nusadata_safe_exec(python_code, globals_dict)
    return ok, globals_dict


# =============================================================================
# Test 1: Baca CSV → Info Data
# =============================================================================

class TestCSVInfo:
    """Test baca CSV dan dapat info dasar."""

    def test_read_csv_and_head(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
tampilin data.lima_baris_pertama()
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_read_csv_row_count(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya jumlah = data.jumlah_baris()
tampilin teks(jumlah)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_read_csv_column_count(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya kolom = data.jumlah_kolom()
tampilin teks(kolom)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_read_csv_column_names(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
tampilin data.tipe_data()
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 2: Baca CSV → Filter → Sort
# =============================================================================

class TestCSVFilterSort:
    """Test filter dan sort data."""

    def test_filter_by_value(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya filtered = data[data["kategori"] == "Teknologi"]
tampilin teks(filtered.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_filter_by_numeric(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya filtered = data[data["harga"] > 1000000]
tampilin teks(filtered.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_sort_ascending(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya sorted_data = data.urutin("harga")
tampilin teks(sorted_data.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_sort_descending(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya sorted_data = data.urutin("harga", "menurun")
tampilin teks(sorted_data.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 3: Baca CSV → GroupBy → Aggregasi
# =============================================================================

class TestCSVGroupBy:
    """Test group by dan agregasi."""

    def test_groupby_count(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya grouped = data.kelompokin("kategori").jumlah()
tampilin teks(grouped.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_groupby_sum(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya grouped = data.kelompokin("kategori").agg({{"total": "sum"}})
tampilin teks(grouped.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 4: Baca CSV → Statistik Deskriptif
# =============================================================================

class TestCSVStats:
    """Test statistik deskriptif."""

    def test_mean(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya rata_rata = data.kolom("harga").rata_rata()
tampilin teks(rata_rata)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_median(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya median = data.kolom("harga").tengah()
tampilin teks(median)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_min(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya min_val = data.kolom("harga").terkecil()
tampilin teks(min_val)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_max(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya max_val = data.kolom("harga").terbesar()
tampilin teks(max_val)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_sum(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya total = data.kolom("total").jumlah()
tampilin teks(total)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_std(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya std = data.kolom("harga").sebaran()
tampilin teks(std)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_describe(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
tampilin data.ringkasan()
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 5: Baca CSV → Kondisi & Perulangan
# =============================================================================

class TestCSVConditionLoop:
    """Test kondisi dan perulangan dengan data CSV."""

    def test_if_with_csv_data(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya total = data.jumlah_baris()
kalo total > 10:
    tampilin "Data cukup banyak"
kalo_gak:
    tampilin "Data sedikit"
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_for_loop_with_data(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya jumlah = data.jumlah_baris()
ulang i dari 0 sampai 4:
    tampilin teks(i)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_foreach_with_data(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
punya kategori = ["Teknologi", "Makanan"]
setiap k dalam kategori:
    tampilin "Kategori: " + k
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 6: Baca CSV → Fungsi & Return
# =============================================================================

class TestCSVFunctions:
    """Test fungsi dengan data CSV."""

    def test_function_with_csv_data(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
aksi hitung_total(data, kolom):
    balikin data.kolom(kolom).jumlah()

masukin data dari "{csv_path}"
punya total = hitung_total(data, "total")
tampilin teks(total)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_function_with_return_value(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
aksi rata_rata_harga(data):
    balikin data.kolom("harga").rata_rata()

masukin data dari "{csv_path}"
punya avg = rata_rata_harga(data)
tampilin teks(avg)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_multiple_functions(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
aksi dapat_min(data, kolom):
    balikin data.kolom(kolom).terkecil()

aksi dapat_max(data, kolom):
    balikin data.kolom(kolom).terbesar()

masukin data dari "{csv_path}"
punya min_harga = dapat_min(data, "harga")
punya max_harga = dapat_max(data, "harga")
tampilin "Min: " + teks(min_harga)
tampilin "Max: " + teks(max_harga)
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 7: Baca CSV → Program Lengkap
# =============================================================================

class TestCSVCompleteProgram:
    """Test program lengkap multi-fitur dengan CSV."""

    def test_analisis_penjualan(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
// Analisis Penjualan Lengkap
masukin data dari "{csv_path}"

// Info dasar
punya jumlah_baris = data.jumlah_baris()
tampilin "Total transaksi: " + teks(jumlah_baris)

// Statistik
punya rata_rata = data.kolom("harga").rata_rata()
punya total_penjualan = data.kolom("total").jumlah()
tampilin "Rata-rata harga: " + teks(rata_rata)
tampilin "Total penjualan: " + teks(total_penjualan)

// Filter
punya teknologi = data[data["kategori"] == "Teknologi"]
tampilin "Produk Teknologi: " + teks(teknologi.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_analisis_siswa(self):
        csv_path = str(DATA_DIR / "siswa.csv")
        code = f'''
// Analisis Siswa
masukin data dari "{csv_path}"

// Info
tampilin "Jumlah siswa: " + teks(data.jumlah_baris())

// Statistik
punya rata_rata_bahasa = data.kolom("nilai_bahasa").rata_rata()
punya rata_rata_matematika = data.kolom("nilai_matematika").rata_rata()
tampilin "Rata-rata Bahasa: " + teks(rata_rata_bahasa)
tampilin "Rata-rata Matematika: " + teks(rata_rata_matematika)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_produk_analysis(self):
        csv_path = str(DATA_DIR / "produk.csv")
        code = f'''
// Analisis Produk
masukin data dari "{csv_path}"

// Info
tampilin "Jumlah produk: " + teks(data.jumlah_baris())

// Statistik harga
punya min_harga = data.kolom("harga").terkecil()
punya max_harga = data.kolom("harga").terbesar()
punya rata_rata = data.kolom("harga").rata_rata()
tampilin "Harga termurah: " + teks(min_harga)
tampilin "Harga termahal: " + teks(max_harga)
tampilin "Harga rata-rata: " + teks(rata_rata)
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 8: Baca CSV → Error Handling
# =============================================================================

class TestCSVErrorHandling:
    """Test error handling dengan data CSV."""

    def test_try_catch_with_csv(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
coba:
    masukin data dari "{csv_path}"
    tampilin "Data berhasil dimuat"
tangkap error:
    tampilin "Gagal memuat data"
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_file_not_found_handling(self):
        code = '''
coba:
    masukin data dari "file_tidak_ada.csv"
tangkap error:
    tampilin "File tidak ditemukan"
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_column_not_found_handling(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
coba:
    masukin data dari "{csv_path}"
    punya val = data.kolom("kolom_tidak_ada").rata_rata()
tangkap error:
    tampilin "Kolom tidak ditemukan"
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 9: Multi-Dataset Program
# =============================================================================

class TestMultiDataset:
    """Test program dengan multiple datasets."""

    def test_two_datasets(self):
        csv1 = str(DATA_DIR / "penjualan.csv")
        csv2 = str(DATA_DIR / "produk.csv")
        code = f'''
masukin data_penjualan dari "{csv1}"
masukin data_produk dari "{csv2}"

punya jml_penjualan = data_penjualan.jumlah_baris()
punya jml_produk = data_produk.jumlah_baris()

tampilin "Penjualan: " + teks(jml_penjualan)
tampilin "Produk: " + teks(jml_produk)
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 10: Data Operations Pipeline
# =============================================================================

class TestDataOperationsPipeline:
    """Test pipeline operasi data lengkap."""

    def test_read_filter_sort_export(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya filtered = data[data["harga"] > 100000]
punya sorted_data = filtered.urutin("total", "menurun")
tampilin teks(sorted_data.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_read_groupby_agg(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya grouped = data.kelompokin("kategori").agg({{"total": "sum"}})
tampilin teks(grouped.jumlah_baris())
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_clean_and_analyze(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya bersih = data.bersihin()
punya rata_rata = bersih.kolom("harga").rata_rata()
tampilin teks(rata_rata)
'''
        ok, g = run_nds(code)
        assert ok is True

    def test_drop_duplicates_and_analyze(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya unik = data.buang_duplikat()
punya jumlah_unik = unik.jumlah_baris()
tampilin teks(jumlah_unik)
'''
        ok, g = run_nds(code)
        assert ok is True


# =============================================================================
# Test 11: Transpile-only (tanpa eksekusi)
# =============================================================================

class TestTranspileOnly:
    """Test transpilasi tanpa eksekusi."""

    def test_hello_world_transpile(self):
        code = 'tampilin "Hello, NUSADATA!"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        assert 'print("Hello, NUSADATA!")' in python_code

    def test_csv_transpile(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
tampilin data.lima_baris_pertama()
'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        assert "pd.read_csv" in python_code
        assert ".head()" in python_code

    def test_complex_transpile(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
// Analisis
masukin data dari "{csv_path}"
punya filtered = data[data["kategori"] == "Teknologi"]
punya sorted_data = filtered.urutin("total", "menurun")
punya rata_rata = sorted_data.kolom("total").rata_rata()
tampilin teks(rata_rata)
'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        assert "pd.read_csv" in python_code
        assert ".sort_values(" in python_code
        assert ".mean()" in python_code


# =============================================================================
# Test 12: Python Code Quality
# =============================================================================

class TestPythonCodeQuality:
    """Test kualitas kode Python yang dihasilkan."""

    def test_import_pandas_when_needed(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'masukin data dari "{csv_path}"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        assert "import pandas as pd" in python_code

    def test_no_import_when_not_needed(self):
        code = 'tampilin "Hello"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        assert "import pandas" not in python_code

    def test_matplotlib_import_for_chart(self):
        code = 'gambarrin data pakai "batang" dari kolom "x" dan "y"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        assert "import matplotlib" in python_code

    def test_code_is_valid_python(self):
        csv_path = str(DATA_DIR / "penjualan.csv")
        code = f'''
masukin data dari "{csv_path}"
punya filtered = data[data["kategori"] == "Teknologi"]
tampilin teks(filtered.jumlah_baris())
'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
        # Should compile without syntax errors
        compile(python_code, "<nusadata>", "exec")
