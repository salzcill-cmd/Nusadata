"""
Unit Tests untuk NUSADATA Runtime

Meng test:
- Data operations (saring, urutin, kelompokin, gabungin, dll)
- Friendly error handler
- Safe exec
- Runtime engine integrations
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser
from nusadata.codegen import CodeGenerator
from nusadata.runtime import get_friendly_error, nusadata_safe_exec


def transpile(code: str) -> str:
    """Helper: source code NUSADATA → kode Python."""
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# Friendly Error Handler
# =============================================================================

class TestFriendlyError:
    """Test error handler ramah pengguna."""

    def test_key_error(self):
        msg = get_friendly_error(KeyError("harga"))
        assert "harga" in msg
        assert "ga ditemukan" in msg
        assert "💡" in msg

    def test_file_not_found_error(self):
        msg = get_friendly_error(FileNotFoundError("data.csv"))
        assert "data.csv" in msg
        assert "ga ditemukan" in msg

    def test_value_error(self):
        msg = get_friendly_error(ValueError("invalid literal"))
        assert "tidak valid" in msg.lower()

    def test_type_error(self):
        msg = get_friendly_error(TypeError("unsupported operand"))
        assert "Tipe data salah" in msg

    def test_zero_division_error(self):
        msg = get_friendly_error(ZeroDivisionError("division by zero"))
        assert "nol" in msg

    def test_index_error(self):
        msg = get_friendly_error(IndexError("index out of range"))
        assert "Index out of range" in msg

    def test_unknown_error(self):
        msg = get_friendly_error(RuntimeError("something went wrong"))
        assert "something went wrong" in msg
        assert "Tipe error: RuntimeError" in msg


# =============================================================================
# Safe Exec
# =============================================================================

class TestSafeExec:
    """Test nusadata_safe_exec."""

    def test_success(self):
        ok, msg = nusadata_safe_exec('x = 1\nassert x == 1')
        assert ok is True
        assert msg == ""

    def test_error(self):
        ok, msg = nusadata_safe_exec('x = int("abc")')
        assert ok is False
        assert "❌" in msg

    def test_key_error(self):
        ok, msg = nusadata_safe_exec('d = {}\n_ = d["missing"]')
        assert ok is False
        assert "missing" in msg

    def test_shared_globals(self):
        g: dict = {}
        ok, _ = nusadata_safe_exec("x = 42", g)
        assert ok is True
        assert g["x"] == 42

    def test_empty_code(self):
        ok, msg = nusadata_safe_exec("")
        assert ok is True


# =============================================================================
# Data Operations Codegen
# =============================================================================

class TestDataOperations:
    """Test codegen untuk data operations."""

    def test_kolom_access(self):
        result = transpile('tampilin data.kolom("harga")')
        assert '["harga"]' in result

    def test_lima_baris_pertama(self):
        result = transpile("tampilin data.lima_baris_pertama()")
        assert ".head()" in result

    def test_ringkasan(self):
        result = transpile("tampilin data.ringkasan()")
        assert ".describe()" in result

    def test_info(self):
        result = transpile("tampilin data.info()")
        assert ".info()" in result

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

    def test_jumlah_baris_attr(self):
        result = transpile("tampilin data.jumlah_baris()")
        assert "len(data)" in result

    def test_jumlah_kolom_attr(self):
        result = transpile("tampilin data.jumlah_kolom()")
        assert "len(data.columns)" in result

    def test_korelasi(self):
        result = transpile("tampilin data.korelasi()")
        assert ".corr()" in result

    def test_frekuensi(self):
        result = transpile('tampilin data.frekuensi("kategori")')
        assert ".value_counts()" in result

    def test_persentase(self):
        result = transpile('tampilin data.persentase("kategori")')
        assert "value_counts(normalize=True)" in result

    def test_peta_korelasi(self):
        result = transpile("tampilin data.peta_korelasi()")
        assert ".corr()" in result


class TestFilterSortGroup:
    """Test codegen untuk saring, urutin, kelompokin."""

    def test_saring_dengan_operator(self):
        result = transpile('punya filtered = data.saring("harga", ">", 100000)')
        assert "data[data" in result
        assert ">" in result

    def test_saring_boolean(self):
        result = transpile('punya filtered = data.saring(data["harga"] > 100000)')
        assert 'data[' in result

    def test_urutin_naik(self):
        result = transpile('punya sorted = data.urutin("tanggal")')
        assert ".sort_values(" in result
        assert "ascending=True" in result

    def test_urutin_menurun(self):
        result = transpile('punya sorted = data.urutin("tanggal", "menurun")')
        assert ".sort_values(" in result
        assert "ascending=False" in result

    def test_kelompokin(self):
        result = transpile('punya grouped = data.kelompokin("kategori")')
        assert ".groupby(" in result

    def test_gabungin(self):
        result = transpile('punya merged = data.gabungin(data2)')
        assert "pd.merge(" in result

    def test_bersihin(self):
        result = transpile("punya bersih = data.bersihin()")
        assert ".dropna()" in result

    def test_buang_duplikat(self):
        result = transpile("punya bersih = data.buang_duplikat()")
        assert ".drop_duplicates()" in result

    def test_ganti_nama(self):
        result = transpile('punya baru = data.ganti_nama({"old": "new"})')
        assert ".rename(" in result

    def test_buang_kolom(self):
        result = transpile('punya baru = data.buang_kolom([" kolom_a"])')
        assert ".drop(" in result

    def test_ambil_kolom(self):
        result = transpile('punya baru = data.ambil_kolom(["nama", "harga"])')
        assert "[" in result

    def test_rangkum(self):
        result = transpile('punya total = data.rangkum("sum")')
        assert ".agg(" in result

    def test_ganti_tipe(self):
        result = transpile('punya baru = data.ganti_tipe("int64")')
        assert ".astype(" in result

    def test_kualitas(self):
        result = transpile("tampilin data.kualitas()")
        assert "'jumlah_baris'" in result or "jumlah_baris" in result


class TestMLOperations:
    """Test codegen untuk ML operations."""

    def test_latih(self):
        result = transpile("model.latih(X_train, y_train)")
        assert ".fit(" in result

    def test_tebak(self):
        result = transpile("punya prediksi = model.tebak(X_test)")
        assert ".predict(" in result

    def test_akurasi(self):
        result = transpile("tampilin model.akurasi()")
        assert ".score(" in result

    def test_label(self):
        result = transpile("punya label = model.label()")
        assert ".labels_" in result

    def test_pusat(self):
        result = transpile("tampilin model.pusat()")
        assert ".cluster_centers_" in result


class TestDataImportExport:
    """Test codegen untuk data import/export."""

    def test_import_csv(self):
        result = transpile('masukin data dari "file.csv"')
        assert "pd.read_csv" in result

    def test_import_excel(self):
        result = transpile('masukin data dari excel dari "file.xlsx"')
        assert "pd.read_excel" in result

    def test_import_json(self):
        result = transpile('masukin data dari json dari "file.json"')
        assert "pd.read_json" in result

    def test_export_csv(self):
        result = transpile('keluarin data dari "output.csv"')
        assert "to_csv" in result


class TestVisualization:
    """Test codegen untuk visualisasi."""

    def test_bar_chart(self):
        result = transpile('gambarrin data pakai "batang" dari kolom "x" dan "y"')
        assert ".bar(" in result

    def test_line_chart(self):
        result = transpile('gambarrin data pakai "garis" dari kolom "x" dan "y"')
        assert ".plot(" in result

    def test_pie_chart(self):
        result = transpile('gambarrin data pakai "lingkaran" dari kolom "x" dan "y"')
        assert "ax.pie(" in result

    def test_scatter_chart(self):
        result = transpile('gambarrin data pakai "titik" dari kolom "x" dan "y"')
        assert ".scatter(" in result

    def test_histogram(self):
        result = transpile('gambarrin data pakai "histogram" dari kolom "x"')
        assert ".hist(" in result

    def test_box_plot(self):
        result = transpile('gambarrin data pakai "kotak" dari kolom "x"')
        assert ".boxplot(" in result


class TestCompleteProgramExecution:
    """Test eksekusi program lengkap NUSADATA."""

    def test_hello_world_exec(self):
        code = 'tampilin "Hello, NUSADATA!"'
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_variable_exec(self):
        code = 'punya x = 42\ntampilin teks(x)'
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_function_exec(self):
        code = 'aksi tambah(a, b):\n    balikin a + b\npunya h = tambah(3, 4)\ntampilin teks(h)'
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_if_else_exec(self):
        code = (
            'punya umur = 20\n'
            'kalo umur >= 17:\n'
            '    tampilin "Dewasa"\n'
            'kalo_gak:\n'
            '    tampilin "Anak"'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_for_loop_exec(self):
        code = 'punya total = 0\nulang i dari 1 sampai 5:\n    total += i\ntampilin teks(total)'
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_foreach_exec(self):
        code = (
            'punya buah = ["apel", "mangga"]\n'
            'setiap b dalam buah:\n'
            '    tampilin b'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_try_catch_exec(self):
        code = (
            'coba:\n'
            '    tampilin "OK"\n'
            'tangkap error:\n'
            '    tampilin "Gagal"'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_class_exec(self):
        code = (
            'bentuk Produk:\n'
            '    nama: teks\n'
            '    harga: angka\n'
            'tampilin "Kelas dibuat"'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_lambda_exec(self):
        code = 'punya kali_dua = aksi(x): balikin x * 2\ntampilin teks(kali_dua(5))'
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_compound_assignment_exec(self):
        code = 'punya x = 10\nx += 5\nx -= 2\ntampilin teks(x)'
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_string_operations_exec(self):
        code = (
            'punya depan = "Halo"\n'
            'punya belakang = "Dunia"\n'
            'tampilin depan + " " + belakang'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_list_operations_exec(self):
        code = (
            'punya angka = [1, 2, 3, 4, 5]\n'
            'tampilin teks(panjang(angka))'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_dict_operations_exec(self):
        code = (
            'punya data = {"nama": "Budi", "umur": 17}\n'
            'tampilin data["nama"]'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_boolean_operators_exec(self):
        code = (
            'punya a = bener\n'
            'punya b = salah\n'
            'kalo a dan b == salah:\n'
            '    tampilin "OK"'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True

    def test_nested_loop_exec(self):
        code = (
            'punya total = 0\n'
            'ulang i dari 1 sampai 3:\n'
            '    ulang j dari 1 sampai 3:\n'
            '        total += 1\n'
            'tampilin teks(total)'
        )
        result = transpile(code)
        success, _ = nusadata_safe_exec(result)
        assert success is True
