"""
Integration Tests untuk NUSADATA Pipeline

Meng test pipeline lengkap: Source Code → Lexer → Parser → AST
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType
from nusadata.parser import NusaParser, NodeType


class TestEndToEndPipeline:
    """Test pipeline lengkap dari source code ke AST."""

    def test_hello_world(self):
        """Test program paling sederhana."""
        code = 'tampilin "Halo, Dunia!"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert ast.type == NodeType.PROGRAM
        assert len(ast.children) == 1
        assert ast.children[0].type == NodeType.FUNCTION_CALL
        assert ast.children[0].data["name"] == "print"

    def test_variable_and_print(self):
        """Test deklarasi variabel dan print."""
        code = 'punya nama = "Budi"\ntampilin nama'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 2
        assert ast.children[0].type == NodeType.VARIABLE_DECL
        assert ast.children[1].type == NodeType.FUNCTION_CALL

    def test_complete_analysis_program(self):
        """Test program analisis data lengkap."""
        code = '''// Analisis Penjualan
masukin data dari "penjualan.csv"
tampilin data.lima_baris_pertama()
tampilin data.kolom("harga").rata_rata()
gambarrin data pakai "batang" dari kolom "produk" dan "total"'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 4
        assert ast.children[0].type == NodeType.DATA_IMPORT
        assert ast.children[1].type == NodeType.FUNCTION_CALL
        assert ast.children[2].type == NodeType.FUNCTION_CALL
        assert ast.children[3].type == NodeType.VISUALIZATION

    def test_if_else_program(self):
        """Test program dengan if-else."""
        code = '''punya umur = 15
kalo umur >= 17:
    tampilin "Dewasa"
kalo_gak:
    tampilin "Anak-anak"'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 2
        assert ast.children[0].type == NodeType.VARIABLE_DECL
        assert ast.children[1].type == NodeType.IF_STMT

    def test_for_loop_program(self):
        """Test program dengan for loop."""
        code = '''ulang i dari 1 sampai 5:
    tampilin teks(i)'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 1
        assert ast.children[0].type == NodeType.FOR_LOOP

    def test_function_program(self):
        """Test program dengan fungsi."""
        code = '''aksi tambah(a, b):
    balikin a + b

punya hasil = tambah(5, 3)
tampilin teks(hasil)'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 3
        assert ast.children[0].type == NodeType.FUNCTION_DECL
        assert ast.children[1].type == NodeType.VARIABLE_DECL
        assert ast.children[2].type == NodeType.FUNCTION_CALL

    def test_class_program(self):
        """Test program dengan class."""
        code = '''bentuk Produk:
    nama: teks
    harga: angka

    aksi tampilkan_info():
        tampilin self.nama'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 1
        assert ast.children[0].type == NodeType.CLASS_DECL
        assert ast.children[0].data["name"] == "Produk"

    def test_try_catch_program(self):
        """Test program dengan try-catch."""
        code = '''coba:
    punya data = masukin dari "file.csv"
tangkap error:
    tampilin "Error: " + teks(error)'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 1
        assert ast.children[0].type == NodeType.TRY_STMT

    def test_complex_program(self):
        """Test program kompleks dengan semua fitur."""
        code = '''// Program Analisis Lengkap
pake nusadata.data

masukin data dari "penjualan.csv"
tampilin data.lima_baris_pertama()

// Hitung statistik
punya rata_rata = data.kolom("harga").rata_rata()
tampilin "Rata-rata: " + teks(rata_rata)

// Visualisasi
gambarrin data pakai "batang" dari kolom "produk" dan "total"

// Export
keluarin data dari "hasil.csv"'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) >= 5

    def test_program_with_comments(self):
        """Test program dengan komentar."""
        code = '''// Ini komentar satu baris
punya x = 1
/* komentar multi baris */
punya y = 2'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        # Komentar harus di-skip
        assert len(ast.children) == 2

    def test_program_with_logical_operators(self):
        """Test program dengan operator logika."""
        code = '''punya umur = 20
punya penghasilan = 5000000
kalo umur >= 18 dan penghasilan >= 3000000:
    tampilin "Bisa apply kartu kredit"'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 3
        if_stmt = ast.children[2]
        assert if_stmt.type == NodeType.IF_STMT
        assert if_stmt.children[0].data["operator"] == "dan"

    def test_program_with_string_operations(self):
        """Test program dengan operasi string."""
        code = '''punya depan = "Halo"
punya belakang = "Dunia"
tampilin depan + " " + belakang'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 3

    def test_program_with_compound_assignment(self):
        """Test program dengan compound assignment."""
        code = '''punya x = 10
x += 5
x -= 3
x *= 2'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 4
        for i in range(1, 4):
            assert ast.children[i].type == NodeType.ASSIGNMENT

    def test_program_with_foreach(self):
        """Test program dengan foreach loop."""
        code = '''punya buah = ["apel", "mangga", "jeruk"]
setiap b dalam buah:
    tampilin "Buah: " + b'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 2
        assert ast.children[1].type == NodeType.FOREACH_LOOP

    def test_program_with_while_loop(self):
        """Test program dengan while loop."""
        code = '''punya hitungan = 1
ulang hitungan <= 5:
    tampilin "Hitungan: " + teks(hitungan)
    hitungan = hitungan + 1'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 2
        assert ast.children[1].type == NodeType.WHILE_LOOP

    def test_program_with_database(self):
        """Test program dengan database operations."""
        code = '''sambung ke database "mysql://user:pass@localhost/toko"
tanya "SELECT * FROM produk"
tampilin data.ringkasan()
putus'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)

        assert len(ast.children) == 4
        assert ast.children[0].type == NodeType.DATABASE_CONNECT
        assert ast.children[1].type == NodeType.DATABASE_QUERY
        assert ast.children[2].type == NodeType.FUNCTION_CALL
        assert ast.children[3].type == NodeType.DATABASE_DISCONNECT


class TestASTStructure:
    """Test struktur AST yang dihasilkan."""

    def test_program_node_is_root(self):
        """Test bahwa PROGRAM adalah root node."""
        code = 'tampilin "test"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert ast.type == NodeType.PROGRAM

    def test_children_have_line_numbers(self):
        """Test bahwa semua node punya line number."""
        code = 'punya x = 1'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert ast.children[0].line > 0

    def test_to_dict(self):
        """Test konversi AST ke dictionary."""
        code = 'punya x = 1'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        d = ast.to_dict()
        assert "type" in d
        assert d["type"] == "PROGRAM"
        assert "children" in d


class TestEdgeCases:
    """Test edge cases dan boundary conditions."""

    def test_empty_program(self):
        """Test program kosong."""
        code = ''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert ast.type == NodeType.PROGRAM
        assert len(ast.children) == 0

    def test_comments_only(self):
        """Test program hanya komentar."""
        code = '// komentar saja\n/* multi baris */'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 0

    def test_single_statement(self):
        """Test program satu statement."""
        code = 'punya x = 42'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1

    def test_deeply_nested_if(self):
        """Test if bersarang dalam."""
        code = '''kalo a == 1:
    kalo b == 2:
        kalo c == 3:
            tampilin "deep"'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1
        # Harus bisa parse tanpa error
