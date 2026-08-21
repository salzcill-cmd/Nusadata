"""
Unit Tests untuk NUSADATA Code Generator

Meng test transpilasi AST → Python code:
- Variable & constant declarations
- Function & class declarations
- Control flow (if/elif/else, for, while, foreach)
- Expressions (binary, unary, literals, identifiers)
- Data import/export
- Visualization
- Try-catch
- Import modules
- Database operations
- Built-in functions & DataFrame methods
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser
from nusadata.codegen import CodeGenerator


def transpile(code: str) -> str:
    """Helper: source code NUSADATA → kode Python."""
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# Variable & Constant Declarations
# =============================================================================

class TestVariableDeclaration:
    """Test transpilasi deklarasi variabel."""

    def test_string(self):
        result = transpile('punya nama = "Budi"')
        assert 'nama = "Budi"' in result

    def test_integer(self):
        result = transpile("punya umur = 17")
        assert "umur = 17" in result

    def test_float(self):
        result = transpile("punya tinggi = 165.5")
        assert "tinggi = 165.5" in result

    def test_boolean_true(self):
        result = transpile("punya aktif = bener")
        assert "aktif = True" in result

    def test_boolean_false(self):
        result = transpile("punya aktif = salah")
        assert "aktif = False" in result

    def test_null(self):
        result = transpile("punya data = kosong")
        assert "data = None" in result

    def test_list_literal(self):
        result = transpile('punya buah = ["apel", "mangga"]')
        assert 'buah = ["apel", "mangga"]' in result

    def test_dict_literal(self):
        result = transpile('punya data = {"nama": "Budi"}')
        assert 'data = {"nama": "Budi"}' in result

    def test_expression_value(self):
        result = transpile("punya hasil = 2 + 3")
        assert "hasil = " in result
        assert "2" in result and "3" in result

    def test_with_type_annotation(self):
        """Type annotation should be ignored in output."""
        result = transpile('punya nama: teks = "Budi"')
        assert 'nama = "Budi"' in result


class TestConstantDeclaration:
    """Test transpilasi deklarasi konstanta."""

    def test_constant_number(self):
        result = transpile("konstanta PI = 3.14")
        assert "PI = 3.14" in result
        assert "Konstanta" in result

    def test_constant_string(self):
        result = transpile('konstanta NAMA_APP = "NUSADATA"')
        assert 'NAMA_APP = "NUSADATA"' in result


# =============================================================================
# Assignment
# =============================================================================

class TestAssignment:
    """Test transpilasi assignment."""

    def test_simple_assignment(self):
        result = transpile("punya x = 1\nx = 5")
        lines = [l.strip() for l in result.strip().split("\n") if l.strip()]
        assert "x = 5" in lines

    def test_plus_equals(self):
        result = transpile("punya x = 1\nx += 5")
        assert "x += 5" in result

    def test_minus_equals(self):
        result = transpile("punya x = 10\nx -= 3")
        assert "x -= 3" in result

    def test_times_equals(self):
        result = transpile("punya x = 5\nx *= 2")
        assert "x *= 2" in result

    def test_divide_equals(self):
        result = transpile("punya x = 10\nx /= 2")
        assert "x /= 2" in result

    def test_mod_equals(self):
        result = transpile("punya x = 10\nx %= 3")
        assert "x %= 3" in result


# =============================================================================
# Function Declaration
# =============================================================================

class TestFunctionDeclaration:
    """Test transpilasi deklarasi fungsi."""

    def test_simple_function(self):
        code = 'aksi sapa():\n    tampilin "Halo"'
        result = transpile(code)
        assert "def sapa():" in result
        assert 'print("Halo")' in result

    def test_function_with_params(self):
        code = 'aksi sapa(nama):\n    tampilin nama'
        result = transpile(code)
        assert "def sapa(nama):" in result
        assert "print(nama)" in result

    def test_function_with_multiple_params(self):
        code = "aksi tambah(a, b):\n    balikin a + b"
        result = transpile(code)
        assert "def tambah(a, b):" in result
        assert "return" in result

    def test_function_with_default_param(self):
        code = 'aksi sapa(nama = "Teman"):\n    tampilin nama'
        result = transpile(code)
        assert "def sapa" in result
        assert '"Teman"' in result

    def test_function_return(self):
        code = "aksi kali_dua(x):\n    balikin x * 2"
        result = transpile(code)
        assert "return" in result
        assert "*" in result


# =============================================================================
# Class Declaration
# =============================================================================

class TestClassDeclaration:
    """Test transpilasi deklarasi class."""

    def test_simple_class(self):
        code = "bentuk Produk:\n    nama: teks"
        result = transpile(code)
        assert "class Produk:" in result

    def test_class_with_parent(self):
        code = "bentuk Kucing dari Hewan:\n    warna: teks"
        result = transpile(code)
        assert "class Kucing(Hewan):" in result

    def test_class_with_methods(self):
        code = 'bentuk Produk:\n    nama: teks\n    aksi tampilkan():\n        tampilin self.nama'
        result = transpile(code)
        assert "class Produk:" in result
        assert "def tampilkan" in result


# =============================================================================
# If / Elif / Else
# =============================================================================

class TestIfStatement:
    """Test transpilasi if/elif/else."""

    def test_simple_if(self):
        code = 'kalo umur >= 17:\n    tampilin "Dewasa"'
        result = transpile(code)
        assert "if" in result
        assert ">=" in result

    def test_if_else(self):
        code = 'kalo umur >= 17:\n    tampilin "Dewasa"\nkalo_gak:\n    tampilin "Anak"'
        result = transpile(code)
        assert "if" in result
        assert "else:" in result

    def test_if_elif_else(self):
        code = (
            'kalo nilai >= 90:\n    tampilin "A"\n'
            'atau_kalo nilai >= 80:\n    tampilin "B"\n'
            'kalo_gak:\n    tampilin "C"'
        )
        result = transpile(code)
        assert "if" in result
        assert "elif" in result
        assert "else:" in result

    def test_nested_if(self):
        code = (
            'kalo umur >= 17:\n'
            '    kalo jenis == "L":\n'
            '        tampilin "Laki-laki dewasa"'
        )
        result = transpile(code)
        assert result.count("if") == 2


# =============================================================================
# Loops
# =============================================================================

class TestForLoop:
    """Test transpilasi for loop."""

    def test_simple_for(self):
        code = "ulang i dari 1 sampai 5:\n    tampilin teks(i)"
        result = transpile(code)
        assert "for i in range(" in result
        assert "+ 1" in result  # inclusive end

    def test_for_with_step(self):
        code = "ulang i dari 0 sampai 10 step 2:\n    tampilin teks(i)"
        result = transpile(code)
        assert "for i in range(" in result
        assert "2" in result

    def test_for_range_inclusive(self):
        """NUSADATA sampai is inclusive, Python range is exclusive."""
        code = "ulang i dari 1 sampai 5:\n    tampilin teks(i)"
        result = transpile(code)
        assert "(5) + 1" in result


class TestWhileLoop:
    """Test transpilasi while loop."""

    def test_simple_while(self):
        code = "ulang hitungan <= 5:\n    hitungan = hitungan + 1"
        result = transpile(code)
        assert "while" in result


class TestForeachLoop:
    """Test transpilasi foreach loop."""

    def test_simple_foreach(self):
        code = 'punya daftar_buah = ["apel", "mangga"]\nsetiap b dalam daftar_buah:\n    tampilin b'
        result = transpile(code)
        assert "for b in daftar_buah:" in result


class TestBreakContinue:
    """Test transpilasi break dan continue."""

    def test_break(self):
        code = "ulang i dari 1 sampai 10:\n    stop"
        result = transpile(code)
        assert "break" in result

    def test_continue(self):
        code = "ulang i dari 1 sampai 10:\n    lanjut"
        result = transpile(code)
        assert "continue" in result


# =============================================================================
# Expressions
# =============================================================================

class TestExpressions:
    """Test transpilasi expressions."""

    def test_integer_literal(self):
        result = transpile("punya x = 42")
        assert "x = 42" in result

    def test_string_literal(self):
        result = transpile('punya x = "halo"')
        assert 'x = "halo"' in result

    def test_boolean_literal_true(self):
        result = transpile("punya x = bener")
        assert "x = True" in result

    def test_boolean_literal_false(self):
        result = transpile("punya x = salah")
        assert "x = False" in result

    def test_null_literal(self):
        result = transpile("punya x = kosong")
        assert "x = None" in result

    def test_binary_addition(self):
        result = transpile("punya x = 2 + 3")
        assert "2" in result and "3" in result

    def test_binary_multiplication(self):
        result = transpile("punya x = 2 * 3")
        assert "2" in result and "3" in result

    def test_comparison(self):
        result = transpile("punya x = 5 > 3")
        assert ">" in result

    def test_logical_and(self):
        result = transpile("punya x = a dan b")
        assert "and" in result

    def test_logical_or(self):
        result = transpile("punya x = a atau b")
        assert "or" in result

    def test_unary_minus(self):
        result = transpile("punya x = -5")
        assert "-" in result

    def test_unary_not(self):
        result = transpile("punya x = bukan aktif")
        assert "not" in result

    def test_power(self):
        result = transpile("punya x = 2 ** 3")
        assert "**" in result

    def test_parenthesized(self):
        result = transpile("punya x = (2 + 3) * 4")
        assert "(" in result
        assert "*" in result

    def test_identifier(self):
        result = transpile("punya y = 1\npunya x = y")
        assert "y" in result
        assert "x" in result

    def test_index_access(self):
        result = transpile('punya x = data["nama"]')
        assert '["nama"]' in result


# =============================================================================
# Print (tampilin)
# =============================================================================

class TestPrint:
    """Test transpilasi tampilin."""

    def test_simple_print(self):
        result = transpile('tampilin "Halo"')
        assert 'print("Halo")' in result

    def test_print_variable(self):
        result = transpile("punya nama = \"Budi\"\ntampilin nama")
        assert "print(nama)" in result

    def test_print_string_concat(self):
        result = transpile('tampilin "Halo" + " Dunia"')
        assert "print(" in result

    def test_print_with_separator(self):
        result = transpile('tampilin "a", "b"')
        assert "print(" in result
        assert "sep=" in result


# =============================================================================
# Built-in Functions
# =============================================================================

class TestBuiltinFunctions:
    """Test transpilasi built-in functions."""

    def test_angka(self):
        result = transpile('punya x = angka("100")')
        assert "int(" in result

    def test_teks(self):
        result = transpile("punya x = teks(100)")
        assert "str(" in result

    def test_desimal(self):
        result = transpile('punya x = desimal("3.14")')
        assert "float(" in result

    def test_bener_dari(self):
        result = transpile("punya x = bener_dari(1)")
        assert "bool(" in result

    def test_panjang(self):
        result = transpile("punya x = panjang(buah)")
        assert "len(" in result

    def test_daftar(self):
        result = transpile('punya x = daftar("a,b,c")')
        assert "list(" in result


# =============================================================================
# Method Calls (DataFrame methods)
# =============================================================================

class TestMethodCalls:
    """Test transpilasi method calls pada DataFrame."""

    def test_lima_baris_pertama(self):
        result = transpile("tampilin data.lima_baris_pertama()")
        assert ".head()" in result

    def test_info(self):
        result = transpile("tampilin data.info()")
        assert ".info()" in result

    def test_ringkasan(self):
        result = transpile("tampilin data.ringkasan()")
        assert ".describe()" in result

    def test_jumlah_baris_method(self):
        result = transpile("tampilin data.jumlah_baris()")
        assert "len(data)" in result

    def test_jumlah_kolom_method(self):
        result = transpile("tampilin data.jumlah_kolom()")
        assert "len(data.columns)" in result

    def test_kolom_access(self):
        result = transpile('tampilin data.kolom("harga")')
        assert '["harga"]' in result

    def test_rata_rata(self):
        result = transpile('tampilin data.kolom("harga").rata_rata()')
        assert ".mean()" in result

    def test_tengah(self):
        result = transpile('tampilin data.kolom("harga").tengah()')
        assert ".median()" in result

    def test_terkecil(self):
        result = transpile('tampilin data.kolom("harga").terkecil()')
        assert ".min()" in result

    def test_terbesar(self):
        result = transpile('tampilin data.kolom("harga").terbesar()')
        assert ".max()" in result

    def test_jumlah(self):
        result = transpile('tampilin data.kolom("total").jumlah()')
        assert ".sum()" in result

    def test_banyak(self):
        result = transpile('tampilin data.kolom("nama").banyak()')
        assert ".count()" in result

    def test_yang_kosong(self):
        result = transpile("tampilin data.yang_kosong()")
        assert ".isnull().sum()" in result

    def test_yang_duplikat(self):
        result = transpile("tampilin data.yang_duplikat()")
        assert ".duplicated().sum()" in result

    def test_tipe_data(self):
        result = transpile("tampilin data.tipe_data()")
        assert ".dtypes" in result

    def test_paling_banyak(self):
        result = transpile('tampilin data.kolom("warna").paling_banyak()')
        assert ".mode()" in result

    def test_chained_methods(self):
        result = transpile('tampilin data.kolom("harga").rata_rata()')
        assert '["harga"]' in result
        assert ".mean()" in result


# =============================================================================
# Data Import / Export
# =============================================================================

class TestDataImport:
    """Test transpilasi data import."""

    def test_import_csv(self):
        result = transpile('masukin data dari "penjualan.csv"')
        assert "pd.read_csv" in result
        assert "penjualan.csv" in result

    def test_import_excel(self):
        result = transpile('masukin data dari excel dari "laporan.xlsx"')
        assert "pd.read_excel" in result

    def test_import_json(self):
        result = transpile('masukin data dari json dari "data.json"')
        assert "pd.read_json" in result

    def test_import_sets_needs_pandas(self):
        result = transpile('masukin data dari "file.csv"')
        assert "import pandas" in result


class TestDataExport:
    """Test transpilasi data export."""

    def test_export_csv(self):
        result = transpile('keluarin data dari "output.csv"')
        assert "to_csv" in result
        assert "output.csv" in result


# =============================================================================
# Visualization
# =============================================================================

class TestVisualization:
    """Test transpilasi visualisasi."""

    def test_bar_chart(self):
        result = transpile('gambarrin data pakai "batang" dari kolom "produk" dan "total"')
        assert "plt.subplots()" in result
        assert ".bar(" in result
        assert "plt.show()" in result

    def test_line_chart(self):
        result = transpile('gambarrin data pakai "garis" dari kolom "tanggal" dan "penjualan"')
        assert ".plot(" in result

    def test_pie_chart(self):
        result = transpile('gambarrin data pakai "lingkaran" dari kolom "kategori" dan "total"')
        assert "ax.pie(" in result

    def test_scatter_chart(self):
        result = transpile('gambarrin data pakai "titik" dari kolom "umur" dan "pendapatan"')
        assert ".scatter(" in result

    def test_histogram(self):
        result = transpile('gambarrin data pakai "histogram" dari kolom "umur"')
        assert ".hist(" in result

    def test_box_plot(self):
        result = transpile('gambarrin data pakai "kotak" dari kolom "harga"')
        assert ".boxplot(" in result

    def test_visualization_sets_needs_matplotlib(self):
        result = transpile('gambarrin data')
        assert "import matplotlib" in result


# =============================================================================
# Try-Catch
# =============================================================================

class TestTryCatch:
    """Test transpilasi try-catch-finally."""

    def test_simple_try(self):
        code = "coba:\n    punya x = 1"
        result = transpile(code)
        assert "try:" in result

    def test_try_catch(self):
        code = 'coba:\n    punya x = 1\ntangkap error:\n    tampilin "Error"'
        result = transpile(code)
        assert "try:" in result
        assert "except" in result

    def test_try_catch_finally(self):
        code = 'coba:\n    punya x = 1\ntangkap error:\n    tampilin "Error"\nakhirnya:\n    tampilin "Selesai"'
        result = transpile(code)
        assert "try:" in result
        assert "except" in result
        assert "finally:" in result


# =============================================================================
# Import Statements
# =============================================================================

class TestImportStatements:
    """Test transpilasi import statements."""

    def test_import_module(self):
        result = transpile("pake nusadata.data")
        assert "import" in result

    def test_import_python(self):
        result = transpile("pake_python pandas sebagai pd")
        assert "import pandas as pd" in result

    def test_import_with_alias(self):
        result = transpile("pake nusadata.data sebagai nd")
        assert "import" in result
        assert "nd" in result

    def test_import_nusadata_data(self):
        result = transpile("pake nusadata.data")
        assert "pandas" in result


# =============================================================================
# Database Operations
# =============================================================================

class TestDatabaseOperations:
    """Test transpilasi database operations."""

    def test_database_connect(self):
        result = transpile('sambung ke database "sqlite:///data.db"')
        assert "create_engine" in result

    def test_database_query(self):
        result = transpile('tanya "SELECT * FROM tabel"')
        assert "pd.read_sql" in result

    def test_database_disconnect(self):
        result = transpile("putus")
        assert "close()" in result or "dispose()" in result


# =============================================================================
# Complete Programs
# =============================================================================

class TestCompletePrograms:
    """Test transpilasi program lengkap."""

    def test_hello_world(self):
        result = transpile('tampilin "Halo, Dunia!"')
        assert 'print("Halo, Dunia!")' in result

    def test_analysis_program(self):
        code = '''masukin data dari "penjualan.csv"
tampilin data.lima_baris_pertama()
tampilin data.kolom("harga").rata_rata()'''
        result = transpile(code)
        assert "pd.read_csv" in result
        assert ".head()" in result
        assert ".mean()" in result

    def test_complete_with_all_features(self):
        code = '''// Analisis Lengkap
pake_python pandas sebagai pd
masukin data dari "penjualan.csv"
tampilin data.lima_baris_pertama()
punya total = data.kolom("total").jumlah()
tampilin "Total: " + teks(total)'''
        result = transpile(code)
        assert "import pandas as pd" in result
        assert "pd.read_csv" in result
        assert ".head()" in result
        assert ".sum()" in result
        assert "str(" in result

    def test_function_with_loop(self):
        code = '''aksi hitung(n):
    punya total = 0
    ulang i dari 1 sampai n:
        total += i
    balikin total'''
        result = transpile(code)
        assert "def hitung(n):" in result
        assert "for i in range(" in result
        assert "return" in result

    def test_class_with_methods(self):
        code = '''bentuk Produk:
    nama: teks
    harga: angka

    aksi tampilkan():
        tampilin self.nama'''
        result = transpile(code)
        assert "class Produk:" in result
        assert "def tampilkan" in result
        assert "print(self.nama)" in result


# =============================================================================
# Import Tracking
# =============================================================================

class TestImportTracking:
    """Test bahwa import yang diperlukan ditambahkan secara otomatis."""

    def test_pandas_import_when_data_used(self):
        result = transpile('masukin data dari "file.csv"')
        assert "import pandas" in result

    def test_matplotlib_import_when_chart_used(self):
        result = transpile('gambarrin data')
        assert "import matplotlib" in result

    def test_no_unused_imports_simple(self):
        """Program sederhana tanpa data/chart tidak perlu import."""
        result = transpile('tampilin "Halo"')
        assert "import pandas" not in result
        assert "import matplotlib" not in result


# =============================================================================
# Edge Cases
# =============================================================================

class TestEdgeCases:
    """Test edge cases dan boundary conditions."""

    def test_empty_program(self):
        result = transpile("")
        assert result.strip() == ""

    def test_comment_only(self):
        result = transpile("// komentar saja")
        assert "komentar" not in result.lower() or result.strip() == ""

    def test_single_expression(self):
        result = transpile("punya x = 1")
        assert "x = 1" in result

    def test_multiple_statements(self):
        code = 'punya x = 1\npunya y = 2\npunya z = 3'
        result = transpile(code)
        assert "x = 1" in result
        assert "y = 2" in result
        assert "z = 3" in result

    def test_lambda_function(self):
        code = "punya kali_dua = aksi(x): balikin x * 2"
        result = transpile(code)
        assert "lambda" in result
        assert "*" in result
