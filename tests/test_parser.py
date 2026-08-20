"""
Unit Tests untuk NUSADATA Parser

Meng test semua grammar rules:
- Variable declaration
- Function declaration
- Class declaration
- If/else/elif
- Loops (for, while, foreach)
- Expressions (operator precedence)
- Data import/export
- Visualization
- Try-catch
- Import modules
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser, NodeType, ParseError


@pytest.fixture
def parser():
    return NusaParser()


@pytest.fixture
def lexer():
    return NusaLexer()


def parse(code: str, lexer_inst=None, parser_inst=None):
    """Helper to parse code string and return AST."""
    l = lexer_inst or NusaLexer()
    p = parser_inst or NusaParser()
    tokens = l.tokenize(code)
    return p.parse(tokens)


class TestVariableDeclaration:
    """Test deklarasi variabel."""

    def test_simple_string(self, parser, lexer):
        ast = parse('punya nama = "Budi"')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL
        assert node.data["name"] == "nama"

    def test_simple_integer(self, parser, lexer):
        ast = parse('punya umur = 17')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL
        assert node.data["name"] == "umur"

    def test_simple_float(self, parser, lexer):
        ast = parse('punya tinggi = 165.5')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL
        assert node.data["name"] == "tinggi"

    def test_boolean_true(self, parser, lexer):
        ast = parse('punya aktif = bener')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL
        assert node.children[0].data["value"] is True

    def test_boolean_false(self, parser, lexer):
        ast = parse('punya aktif = salah')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.children[0].data["value"] is False

    def test_null(self, parser, lexer):
        ast = parse('punya data = kosong')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.children[0].data["value"] is None

    def test_with_type_annotation(self, parser, lexer):
        ast = parse('punya nama: teks = "Budi"')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.data["type_annotation"] == "teks"

    def test_list_literal(self, parser, lexer):
        ast = parse('punya buah = ["apel", "mangga"]')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.children[0].type == NodeType.LIST_LITERAL

    def test_dict_literal(self, parser, lexer):
        ast = parse('punya data = {"nama": "Budi"}')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.children[0].type == NodeType.DICT_LITERAL

    def test_expression_value(self, parser, lexer):
        ast = parse('punya hasil = 2 + 3')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.children[0].type == NodeType.BINARY_EXPR


class TestConstantDeclaration:
    """Test deklarasi konstanta."""

    def test_constant(self, parser, lexer):
        ast = parse('konstanta PI = 3.14')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.CONSTANT_DECL
        assert node.data["name"] == "PI"

    def test_constant_string(self, parser, lexer):
        ast = parse('konstanta NAMA_APP = "NUSADATA"')
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.data["name"] == "NAMA_APP"


class TestFunctionDeclaration:
    """Test deklarasi fungsi."""

    def test_simple_function(self, parser, lexer):
        code = 'aksi sapa():\n    tampilin "Halo"'
        ast = parse(code)
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.FUNCTION_DECL
        assert node.data["name"] == "sapa"
        assert node.data["params"] == []
        assert node.data["is_lambda"] is False

    def test_function_with_params(self, parser, lexer):
        code = 'aksi sapa(nama):\n    tampilin nama'
        ast = parse(code)
        node = ast.children[0]
        assert node.data["name"] == "sapa"
        assert len(node.data["params"]) == 1
        assert node.data["params"][0]["name"] == "nama"

    def test_function_with_multiple_params(self, parser, lexer):
        code = 'aksi tambah(a, b):\n    balikin a + b'
        ast = parse(code)
        node = ast.children[0]
        assert len(node.data["params"]) == 2
        assert node.data["params"][0]["name"] == "a"
        assert node.data["params"][1]["name"] == "b"

    def test_function_with_default_param(self, parser, lexer):
        code = 'aksi sapa(nama = "Teman"):\n    tampilin nama'
        ast = parse(code)
        node = ast.children[0]
        assert node.data["params"][0]["name"] == "nama"
        assert node.data["params"][0]["default"] is not None

    def test_function_with_return(self, parser, lexer):
        code = 'aksi tambah(a, b):\n    balikin a + b'
        ast = parse(code)
        node = ast.children[0]
        assert any(c.type == NodeType.RETURN_STMT for c in node.children)

    def test_lambda_function(self, parser, lexer):
        code = 'punya kali_dua = aksi(x): balikin x * 2'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL
        assert node.children[0].type == NodeType.FUNCTION_DECL
        assert node.children[0].data["is_lambda"] is True


class TestClassDeclaration:
    """Test deklarasi class."""

    def test_simple_class(self, parser, lexer):
        code = 'bentuk Produk:\n    nama: teks\n    harga: angka'
        ast = parse(code)
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.CLASS_DECL
        assert node.data["name"] == "Produk"
        assert node.data["parent"] is None

    def test_class_with_parent(self, parser, lexer):
        code = 'bentuk Kucing dari Hewan:\n    warna: teks'
        ast = parse(code)
        node = ast.children[0]
        assert node.data["name"] == "Kucing"
        assert node.data["parent"] == "Hewan"

    def test_class_with_fields(self, parser, lexer):
        code = 'bentuk Produk:\n    nama: teks\n    harga: angka\n    stok: angka = 0'
        ast = parse(code)
        node = ast.children[0]
        fields = [c for c in node.children if c.type == NodeType.VARIABLE_DECL]
        assert len(fields) == 3

    def test_class_with_methods(self, parser, lexer):
        code = 'bentuk Produk:\n    nama: teks\n    aksi tampilkan_info():\n        tampilin self.nama'
        ast = parse(code)
        node = ast.children[0]
        methods = [c for c in node.children if c.type == NodeType.FUNCTION_DECL]
        assert len(methods) == 1
        assert methods[0].data["name"] == "tampilkan_info"


class TestIfStatement:
    """Test if/else/elif."""

    def test_simple_if(self, parser, lexer):
        code = 'kalo umur >= 17:\n    tampilin "Dewasa"'
        ast = parse(code)
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.IF_STMT
        assert node.children[0].type == NodeType.BINARY_EXPR

    def test_if_else(self, parser, lexer):
        code = 'kalo umur >= 17:\n    tampilin "Dewasa"\nkalo_gak:\n    tampilin "Anak"'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.IF_STMT
        else_clauses = [c for c in node.children if c.type == NodeType.ELSE_CLAUSE]
        assert len(else_clauses) == 1

    def test_if_elif_else(self, parser, lexer):
        code = 'kalo nilai >= 90:\n    tampilin "A"\natau_kalo nilai >= 80:\n    tampilin "B"\nkalo_gak:\n    tampilin "C"'
        ast = parse(code)
        node = ast.children[0]
        elif_clauses = [c for c in node.children if c.type == NodeType.ELIF_CLAUSE]
        else_clauses = [c for c in node.children if c.type == NodeType.ELSE_CLAUSE]
        assert len(elif_clauses) == 1
        assert len(else_clauses) == 1

    def test_nested_if(self, parser, lexer):
        code = 'kalo umur >= 17:\n    kalo jenis == "L":\n        tampilin "Laki-laki dewasa"\n    kalo_gak:\n        tampilin "Laki-laki remaja"'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.IF_STMT


class TestLoopStatements:
    """Test perulangan."""

    def test_for_loop(self, parser, lexer):
        code = 'ulang i dari 1 sampai 5:\n    tampilin teks(i)'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.FOR_LOOP
        assert node.data["var_name"] == "i"

    def test_for_loop_with_step(self, parser, lexer):
        code = 'ulang i dari 0 sampai 10 step 2:\n    tampilin teks(i)'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.FOR_LOOP
        # start, end, step, body_statement = 4 children
        assert len(node.children) == 4

    def test_while_loop(self, parser, lexer):
        code = 'ulang hitungan <= 5:\n    tampilin teks(hitungan)'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.WHILE_LOOP

    def test_foreach_loop(self, parser, lexer):
        code = 'setiap b dalam buah:\n    tampilin b'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.FOREACH_LOOP
        assert node.data["var_name"] == "b"

    def test_break_statement(self, parser, lexer):
        code = 'ulang i dari 1 sampai 10:\n    kalo i > 5:\n        stop'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.FOR_LOOP

    def test_continue_statement(self, parser, lexer):
        code = 'ulang i dari 1 sampai 10:\n    kalo i % 2 == 0:\n        lanjut'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.FOR_LOOP


class TestExpressions:
    """Test expression parsing dan operator precedence."""

    def test_integer_literal(self, parser, lexer):
        ast = parse('punya x = 42')
        node = ast.children[0].children[0]
        assert node.type == NodeType.LITERAL
        assert node.data["value"] == 42

    def test_float_literal(self, parser, lexer):
        ast = parse('punya x = 3.14')
        node = ast.children[0].children[0]
        assert node.type == NodeType.LITERAL
        assert node.data["value"] == 3.14

    def test_string_literal(self, parser, lexer):
        ast = parse('punya x = "halo"')
        node = ast.children[0].children[0]
        assert node.type == NodeType.LITERAL
        assert node.data["value"] == "halo"

    def test_boolean_literal(self, parser, lexer):
        ast = parse('punya x = bener')
        node = ast.children[0].children[0]
        assert node.type == NodeType.LITERAL
        assert node.data["value"] is True

    def test_binary_addition(self, parser, lexer):
        ast = parse('punya x = 2 + 3')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == "+"

    def test_binary_precedence_mul_add(self, parser, lexer):
        ast = parse('punya x = 2 + 3 * 4')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == "+"
        assert node.children[1].type == NodeType.BINARY_EXPR
        assert node.children[1].data["operator"] == "*"

    def test_binary_comparison(self, parser, lexer):
        ast = parse('punya x = 5 > 3')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == ">"

    def test_binary_logical_and(self, parser, lexer):
        ast = parse('punya x = a dan b')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == "dan"

    def test_binary_logical_or(self, parser, lexer):
        ast = parse('punya x = a atau b')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == "atau"

    def test_unary_minus(self, parser, lexer):
        ast = parse('punya x = -5')
        node = ast.children[0].children[0]
        assert node.type == NodeType.UNARY_EXPR
        assert node.data["operator"] == "-"

    def test_unary_not(self, parser, lexer):
        ast = parse('punya x = bukan aktif')
        node = ast.children[0].children[0]
        assert node.type == NodeType.UNARY_EXPR
        assert node.data["operator"] == "bukan"

    def test_parenthesized(self, parser, lexer):
        ast = parse('punya x = (2 + 3) * 4')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == "*"
        assert node.children[0].type == NodeType.BINARY_EXPR

    def test_power_operator(self, parser, lexer):
        ast = parse('punya x = 2 ** 3')
        node = ast.children[0].children[0]
        assert node.type == NodeType.BINARY_EXPR
        assert node.data["operator"] == "**"

    def test_identifier(self, parser, lexer):
        ast = parse('punya x = y')
        node = ast.children[0].children[0]
        assert node.type == NodeType.IDENTIFIER
        assert node.data["name"] == "y"


class TestMethodChaining:
    """Test method chaining dan attribute access."""

    def test_simple_method_call(self, parser, lexer):
        ast = parse('tampilin data.lima_baris_pertama()')
        node = ast.children[0]
        assert node.type == NodeType.FUNCTION_CALL
        assert node.data["name"] == "print"

    def test_method_with_args(self, parser, lexer):
        ast = parse('tampilin data.kolom("harga")')
        node = ast.children[0]
        assert node.type == NodeType.FUNCTION_CALL

    def test_chained_methods(self, parser, lexer):
        ast = parse('tampilin data.kolom("harga").rata_rata()')
        node = ast.children[0]
        assert node.type == NodeType.FUNCTION_CALL

    def test_index_access(self, parser, lexer):
        ast = parse('punya x = data["nama"]')
        node = ast.children[0].children[0]
        assert node.type == NodeType.INDEX_ACCESS


class TestDataStatements:
    """Test data import, export, visualization."""

    def test_data_import_csv(self, parser, lexer):
        ast = parse('masukin data dari "penjualan.csv"')
        node = ast.children[0]
        assert node.type == NodeType.DATA_IMPORT
        assert node.data["name"] == "data"
        assert node.data["source_type"] == "csv"

    def test_data_import_excel(self, parser, lexer):
        # masukin excel dari source -> name="excel", source_type=csv (fallback)
        ast = parse('masukin excel dari "laporan.xlsx"')
        node = ast.children[0]
        assert node.type == NodeType.DATA_IMPORT
        assert node.data["name"] == "excel"

    def test_data_import_json(self, parser, lexer):
        ast = parse('masukin json dari "data.json"')
        node = ast.children[0]
        assert node.type == NodeType.DATA_IMPORT
        assert node.data["name"] == "json"

    def test_data_export(self, parser, lexer):
        # keluarin expr dari dest (uses DARI as separator)
        ast = parse('keluarin data dari "output.csv"')
        node = ast.children[0]
        assert node.type == NodeType.DATA_EXPORT

    def test_visualization(self, parser, lexer):
        ast = parse('gambarrin data pakai "batang" dari kolom "x" dan "y"')
        node = ast.children[0]
        assert node.type == NodeType.VISUALIZATION
        assert node.data["chart_type"] == "batang"

    def test_visualization_default_chart(self, parser, lexer):
        ast = parse('gambarrin data')
        node = ast.children[0]
        assert node.type == NodeType.VISUALIZATION
        assert node.data["chart_type"] == "batang"


class TestTryCatch:
    """Test try-catch-finally."""

    def test_simple_try(self, parser, lexer):
        code = 'coba:\n    punya x = 1'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.TRY_STMT

    def test_try_catch(self, parser, lexer):
        code = 'coba:\n    punya x = 1\ntangkap error:\n    tampilin "Error"'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.TRY_STMT
        catch_clauses = [c for c in node.children if c.type == NodeType.ELIF_CLAUSE]
        assert len(catch_clauses) == 1
        assert catch_clauses[0].data.get("catch_var") == "error"

    def test_try_catch_finally(self, parser, lexer):
        code = 'coba:\n    punya x = 1\ntangkap error:\n    tampilin "Error"\nakhirnya:\n    tampilin "Selesai"'
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.TRY_STMT


class TestImportStatements:
    """Test import statements."""

    def test_import_module(self, parser, lexer):
        ast = parse('pake nusadata.data')
        node = ast.children[0]
        assert node.type == NodeType.IMPORT_MODULE
        assert node.data["name"] == "nusadata.data"

    def test_import_with_alias(self, parser, lexer):
        ast = parse('pake nusadata.data sebagai nd')
        node = ast.children[0]
        assert node.type == NodeType.IMPORT_MODULE
        assert node.data["alias"] == "nd"

    def test_import_python(self, parser, lexer):
        ast = parse('pake_python pandas sebagai pd')
        node = ast.children[0]
        assert node.type == NodeType.IMPORT_PYTHON
        assert node.data["name"] == "pandas"
        assert node.data["alias"] == "pd"


class TestMultiLinePrograms:
    """Test program multi-baris."""

    def test_two_statements(self, parser, lexer):
        code = 'punya x = 1\npunya y = 2'
        ast = parse(code)
        assert len(ast.children) == 2

    def test_mixed_statements(self, parser, lexer):
        code = 'punya nama = "Budi"\ntampilin nama'
        ast = parse(code)
        assert len(ast.children) == 2
        assert ast.children[0].type == NodeType.VARIABLE_DECL
        assert ast.children[1].type == NodeType.FUNCTION_CALL

    def test_complete_program(self, parser, lexer):
        code = '''// Program Analisis
masukin data dari "penjualan.csv"
tampilin data.lima_baris_pertama()
punya total = data.kolom("harga").jumlah()
tampilin "Total: " + teks(total)'''
        ast = parse(code)
        assert len(ast.children) >= 3

    def test_function_with_body(self, parser, lexer):
        code = '''aksi hitung_rata_rata(data):
    punya total = data.kolom("harga").jumlah()
    punya banyak = data.jumlah_baris()
    balikin total / banyak'''
        ast = parse(code)
        node = ast.children[0]
        assert node.type == NodeType.FUNCTION_DECL
        assert len(node.children) >= 2


class TestAssignment:
    """Test assignment statements."""

    def test_simple_assignment(self, parser, lexer):
        code = 'punya x = 1\nx = 5'
        ast = parse(code)
        assert len(ast.children) == 2
        assert ast.children[1].type == NodeType.ASSIGNMENT

    def test_compound_assignment(self, parser, lexer):
        code = 'punya x = 1\nx += 5'
        ast = parse(code)
        assert len(ast.children) == 2
        assert ast.children[1].type == NodeType.ASSIGNMENT
        assert ast.children[1].data["operator"] == "+="


class TestParseError:
    """Test error handling."""

    def test_unexpected_token(self, parser, lexer):
        with pytest.raises(ParseError):
            parse('punya = 5')  # Missing identifier
