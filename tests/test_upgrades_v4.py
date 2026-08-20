"""
Unit Tests untuk NUSADATA Language V4.0.0
— Lebih Mudah, Lebih Natural, Lebih Nusantara 🇮🇩

Fitur yang diuji:
1. Sugar Syntax: tunggu, keluar, tukar, ulang N kali
2. Nusantara Builtins: terbilang, rupiah, tanggal/hari/bulan/waktu
3. Keyword Alias: cetak, hapus, simp
4. Gabung & Pisah Teks
5. Cek Tipe
6. Angka Acak
7. Provinsi Indonesia
8. Sapaan (greeting)
"""

import sys
sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType
from nusadata.parser import NusaParser, NodeType
from nusadata.codegen import CodeGenerator


def transpile(code: str) -> str:
    """Helper: transpile NUSADATA code to Python."""
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# LEXER TESTS — V4.0.0 Tokens
# =============================================================================

class TestLexerV4:
    """Test new V4.0.0 tokens in lexer."""

    def test_sleep_token(self):
        tokens = NusaLexer().tokenize("tunggu 2")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.TUNGGU in types

    def test_exit_token(self):
        tokens = NusaLexer().tokenize("keluar")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.KELUAR in types

    def test_swap_token(self):
        tokens = NusaLexer().tokenize("tukar a dan b")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.TUKAR in types

    def test_kali_token(self):
        tokens = NusaLexer().tokenize("ulang 5 kali:")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.KALI in types

    def test_cetak_token(self):
        tokens = NusaLexer().tokenize('cetak "halo"')
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.CETAK in types

    def test_hapus_token(self):
        tokens = NusaLexer().tokenize('hapus "file.txt"')
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.HAPUS in types

    def test_terbilang_token(self):
        tokens = NusaLexer().tokenize("terbilang(123)")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.TERBILANG in types

    def test_rupiah_token(self):
        tokens = NusaLexer().tokenize("rupiah(15000)")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.RUPIAH_FMT in types

    def test_tanggal_sekarang_token(self):
        tokens = NusaLexer().tokenize("tanggal_sekarang")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.TANGGAL_SKR in types

    def test_hari_ini_token(self):
        tokens = NusaLexer().tokenize("hari_ini")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.HARI_INI in types

    def test_sapaan_token(self):
        tokens = NusaLexer().tokenize("sapaan")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.SAPAAN in types

    def test_acak_token(self):
        tokens = NusaLexer().tokenize("acak(100)")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.ACAK in types

    def test_provinsi_token(self):
        tokens = NusaLexer().tokenize("provinsi")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.PROVINSI in types

    def test_cek_token(self):
        tokens = NusaLexer().tokenize("cek tipe x")
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.CEK in types

    def test_gabung_teks_token(self):
        tokens = NusaLexer().tokenize('gabung_teks(["a", "b"], ",")')
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.GABUNG_TEKS in types

    def test_pisah_teks_token(self):
        tokens = NusaLexer().tokenize('pisah_teks("a,b,c", ",")')
        types = [t.type for t in tokens if t.type != TokenType.NEWLINE and t.type != TokenType.EOF]
        assert TokenType.PISAH_TEKS in types


# =============================================================================
# PARSER TESTS — V4.0.0 Nodes
# =============================================================================

class TestParserV4:
    """Test new V4.0.0 AST nodes."""

    def test_sleep_node(self):
        code = "tunggu 2"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert any(c.type == NodeType.SLEEP_STMT for c in ast.children)

    def test_exit_node(self):
        code = "keluar"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert any(c.type == NodeType.EXIT_STMT for c in ast.children)

    def test_exit_with_code(self):
        code = "keluar 1"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        exit_node = [c for c in ast.children if c.type == NodeType.EXIT_STMT][0]
        assert len(exit_node.children) == 1

    def test_swap_node(self):
        code = "tukar a dan b"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        swap_nodes = [c for c in ast.children if c.type == NodeType.SWAP_STMT]
        assert len(swap_nodes) == 1
        assert swap_nodes[0].data["names"] == ["a", "b"]

    def test_repeat_n_node(self):
        code = "ulang 3 kali:\n    tampilin \"halo\""
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        repeat_nodes = [c for c in ast.children if c.type == NodeType.REPEAT_N_LOOP]
        assert len(repeat_nodes) == 1

    def test_check_type_node(self):
        code = "punya x = cek tipe 42"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.CHECK_TYPE

    def test_terbilang_as_expr(self):
        code = "punya t = terbilang(123)"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LITERAL
        assert var_node.children[0].data["func"] == "terbilang"

    def test_rupiah_as_expr(self):
        code = "punya h = rupiah(15000)"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LITERAL
        assert var_node.children[0].data["func"] == "rupiah"

    def test_tanggal_sekarang_as_expr(self):
        code = "punya t = tanggal_sekarang"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LITERAL
        assert var_node.children[0].data["func"] == "tanggal_sekarang"

    def test_hari_ini_as_expr(self):
        code = "punya h = hari_ini"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LITERAL

    def test_acak_as_expr(self):
        code = "punya r = acak(100)"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LITERAL
        assert var_node.children[0].data["func"] == "acak"

    def test_provinsi_as_expr(self):
        code = "punya p = provinsi"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LITERAL
        assert var_node.children[0].data["func"] == "provinsi"

    def test_gabung_teks_as_expr(self):
        code = 'punya s = gabung_teks(["a", "b"], ",")'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.STR_JOIN

    def test_pisah_teks_as_expr(self):
        code = 'punya p = pisah_teks("a,b,c", ",")'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.STR_SPLIT


# =============================================================================
# CODEGEN TESTS — V4.0.0 Code Generation
# =============================================================================

class TestCodegenV4:
    """Test code generation for V4.0.0 features."""

    def test_sleep_codegen(self):
        code = "tunggu 2"
        result = transpile(code)
        assert "import time" in result
        assert "time.sleep(2)" in result

    def test_sleep_with_variable(self):
        code = "punya detik = 5\ntunggu detik"
        result = transpile(code)
        assert "time.sleep(detik)" in result

    def test_exit_codegen(self):
        code = "keluar"
        result = transpile(code)
        assert "import sys" in result
        assert "sys.exit()" in result

    def test_exit_with_code(self):
        code = "keluar 1"
        result = transpile(code)
        assert "sys.exit(1)" in result

    def test_swap_codegen(self):
        code = "punya a = 1\npunya b = 2\ntukar a dan b"
        result = transpile(code)
        assert "a, b = b, a" in result

    def test_repeat_n_codegen(self):
        code = "ulang 3 kali:\n    tampilin \"halo\""
        result = transpile(code)
        assert "for _ in range(3):" in result
        assert "print(\"halo\")" in result

    def test_repeat_n_with_variable(self):
        code = "punya n = 5\nulang n kali:\n    tampilin \"x\""
        result = transpile(code)
        assert "for _ in range(n):" in result

    def test_check_type_codegen(self):
        code = "punya t = cek tipe 42"
        result = transpile(code)
        assert "type(42).__name__" in result

    def test_terbilang_codegen(self):
        code = "punya t = terbilang(123)"
        result = transpile(code)
        assert "__terbilang(123)" in result
        assert "def __terbilang" in result

    def test_rupiah_codegen(self):
        code = "punya h = rupiah(15000)"
        result = transpile(code)
        assert "__format_rupiah(15000)" in result

    def test_tanggal_sekarang_codegen(self):
        code = "punya t = tanggal_sekarang"
        result = transpile(code)
        assert "import datetime" in result
        assert "strftime" in result
        assert "%d %B %Y" in result

    def test_hari_ini_codegen(self):
        code = "punya h = hari_ini"
        result = transpile(code)
        assert "import datetime" in result
        assert "Senin" in result
        assert "Minggu" in result

    def test_bulan_ini_codegen(self):
        code = "punya b = bulan_ini"
        result = transpile(code)
        assert "Januari" in result
        assert "Desember" in result

    def test_waktu_sekarang_codegen(self):
        code = "punya w = waktu_sekarang"
        result = transpile(code)
        assert "%H:%M:%S" in result

    def test_sapaan_codegen(self):
        code = "punya s = sapaan"
        result = transpile(code)
        assert "Selamat pagi" in result
        assert "Selamat malam" in result

    def test_acak_default_codegen(self):
        code = "punya r = acak"
        result = transpile(code)
        assert "import random" in result
        assert "random.random()" in result

    def test_acak_with_max_codegen(self):
        code = "punya r = acak(100)"
        result = transpile(code)
        assert "random.randint(1, 100)" in result

    def test_acak_range_codegen(self):
        code = "punya r = acak(1, 50)"
        result = transpile(code)
        assert "random.randint(1, 50)" in result

    def test_provinsi_codegen(self):
        code = "punya p = provinsi"
        result = transpile(code)
        assert "Aceh" in result
        assert "Papua" in result
        assert "DKI Jakarta" in result

    def test_gabung_teks_codegen(self):
        code = 'punya s = gabung_teks(["a", "b"], ",")'
        result = transpile(code)
        assert "\",\".join" in result

    def test_gabung_teks_no_sep_codegen(self):
        code = 'punya s = gabung_teks(["a", "b"])'
        result = transpile(code)
        assert ".join(" in result

    def test_pisah_teks_codegen(self):
        code = 'punya p = pisah_teks("a,b,c", ",")'
        result = transpile(code)
        assert ".split(\",\")" in result

    def test_pisah_teks_no_sep_codegen(self):
        code = 'punya p = pisah_teks("hello world")'
        result = transpile(code)
        assert ".split()" in result

    def test_cetak_as_alias_codegen(self):
        code = 'cetak "halo"'
        result = transpile(code)
        assert "print" in result
        assert "\"halo\"" in result

    def test_hapus_as_statement_codegen(self):
        code = 'hapus "file.txt"'
        result = transpile(code)
        assert "__hapus" in result
        assert "def __hapus" in result

    def test_simp_as_statement_codegen(self):
        code = 'simp data ke "output.json"'
        result = transpile(code)
        assert "__simpan" in result


# =============================================================================
# INTEGRATION TESTS — Combined V4.0.0 Features
# =============================================================================

class TestIntegrationV4:
    """Test integration of multiple V4.0.0 features."""

    def test_sugar_syntax_full(self):
        code = '''punya a = 10
punya b = 20
tukar a dan b
tampilin "a=" + teks(a) + " b=" + teks(b)'''
        result = transpile(code)
        assert "a, b = b, a" in result

    def test_repeat_n_with_body(self):
        code = '''punya total = 0
ulang 5 kali:
    total += 1
tampilin total'''
        result = transpile(code)
        assert "for _ in range(5):" in result
        assert "total += 1" in result

    def test_nusantara_in_function(self):
        code = '''aksi sapa_orang(nama):
    punya waktu = waktu_sekarang
    balikin sapaan + ", " + nama + "!"'''
        result = transpile(code)
        assert "def sapa_orang" in result
        assert "strftime" in result
        assert "Selamat" in result

    def test_terbilang_with_rupiah(self):
        code = '''punya harga = 150000
punya teks_harga = rupiah(harga)
punya teks_bilangan = terbilang(harga)'''
        result = transpile(code)
        assert "__format_rupiah(harga)" in result
        assert "__terbilang(harga)" in result

    def test_provinsi_iteration(self):
        code = '''setiap p dalam provinsi:
    tampilin p'''
        result = transpile(code)
        assert "Aceh" in result
        assert "for p in" in result

    def test_full_program(self):
        code = '''// Program demo V4.0.0
punya angka = 123
punya t = terbilang(123)
punya h = rupiah(15000)
punya tgl = tanggal_sekarang
punya hr = hari_ini
punya bln = bulan_ini
punya jm = waktu_sekarang
punya s = sapaan
punya r = acak(100)
punya daftar_prov = provinsi

tukar angka dan r

ulang 3 kali:
    tampilin t

tampilin "Harga: " + h
tampilin "Tanggal: " + tgl
tampilin "Hari: " + hr
tampilin "Bulan: " + bln
tampilin "Waktu: " + jm
tampilin "Sapaan: " + s
tampilin "Tipe angka: " + cek tipe angka'''
        result = transpile(code)
        assert "__terbilang" in result
        assert "__format_rupiah" in result
        assert "import datetime" in result
        assert "import random" in result
        assert "for _ in range(3):" in result
        assert "angka, r = r, angka" in result

    def test_full_program_executes(self):
        """Full V4.0.0 program that can actually be executed."""
        code = '''punya t = terbilang(123)
tampilin "123 = " + t

punya h = rupiah(150000)
tampilin "Harga: " + h

punya hr = hari_ini
tampilin "Hari ini: " + hr

punya bln = bulan_ini
tampilin "Bulan ini: " + bln

punya s = sapaan
tampilin s

punya p = provinsi
tampilin "Jumlah provinsi: " + teks(panjang(p))

ulang 3 kali:
    tampilin "Halo Nusantara!"

punya a = 10
punya b = 20
tukar a dan b
tampilin "a=" + teks(a) + " b=" + teks(b)

tampilin "Tipe a: " + cek tipe a'''
        result = transpile(code)
        # Execute the generated Python code with proper namespace for recursion
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
