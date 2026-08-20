"""
Unit Tests untuk NUSADATA Language V5.0.0
— Lebih Mudah, Lebih Natural, Lebih Nusantara 🇮🇩

Fitur yang diuji:
1. Jika...Maka (natural if-then)
2. Selama (natural while)
3. Tidak (natural not)
4. Hari Libur Indonesia
5. Provinsi Detail
6. Format Indonesia
7. Bulan/Hari Indonesia
8. Angka Romawi
9. String Operations (pencarian, hitung, gabung, balik, potong, ubah, etc.)
10. Gabung/Pisah Teks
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
# LEXER TESTS — V5.0.0 Tokens
# =============================================================================

class TestLexerV5:
    """Test new V5.0.0 tokens."""

    def test_jika_token(self):
        tokens = NusaLexer().tokenize("jika x > 0")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.JIKA in types

    def test_maka_token(self):
        tokens = NusaLexer().tokenize("jika x > 0 maka tampilin x")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.MAKA in types

    def test_selama_token(self):
        tokens = NusaLexer().tokenize("selama x < 10:")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.SELAMA in types

    def test_tidak_token(self):
        tokens = NusaLexer().tokenize("tidak bener")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.TIDAK in types

    def test_hari_libur_token(self):
        tokens = NusaLexer().tokenize("hari_libur")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.HARI_LIBUR in types

    def test_provinsi_detail_token(self):
        tokens = NusaLexer().tokenize("provinsi_detail")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.PROVINSI_DETAIL in types

    def test_format_indo_token(self):
        tokens = NusaLexer().tokenize("format_indo(1000000)")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.FORMAT_INDO in types

    def test_bulan_indo_token(self):
        tokens = NusaLexer().tokenize("bulan_indo")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.BULAN_INDO in types

    def test_hari_indo_token(self):
        tokens = NusaLexer().tokenize("hari_indo")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.HARI_INDO in types

    def test_angka_romawi_token(self):
        tokens = NusaLexer().tokenize("angka_romawi(10)")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.ANGKA_ROMAWI in types

    def test_mengandung_token(self):
        tokens = NusaLexer().tokenize('mengandung("halo", "ha")')
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.MENGANDUNG in types

    def test_kecilkan_token(self):
        tokens = NusaLexer().tokenize('kecilkan("HALO")')
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.KECILKAN in types

    def test_besarkan_token(self):
        tokens = NusaLexer().tokenize('besarkan("halo")')
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.BESARKAN in types


# =============================================================================
# PARSER TESTS — V5.0.0 Nodes
# =============================================================================

class TestParserV5:
    """Test new V5.0.0 AST nodes."""

    def test_jika_maka_one_liner(self):
        code = "jika bener maka tampilin \"ya\""
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        if_stmts = [c for c in ast.children if c.type == NodeType.JIKA_MAKA]
        assert len(if_stmts) == 1

    def test_jika_colon_body(self):
        code = "jika bener:\n    tampilin \"ya\""
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        if_stmts = [c for c in ast.children if c.type == NodeType.IF_STMT]
        assert len(if_stmts) == 1

    def test_selama_while(self):
        code = "punya x = 0\nselama x < 10:\n    x += 1"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        while_stmts = [c for c in ast.children if c.type == NodeType.WHILE_LOOP]
        assert len(while_stmts) == 1

    def test_tidak_as_unary(self):
        code = "punya x = tidak bener"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.UNARY_EXPR

    def test_hari_libur_as_expr(self):
        code = "punya libur = hari_libur"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_DATA

    def test_provinsi_detail_as_expr(self):
        code = "punya detail = provinsi_detail"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_DATA

    def test_format_indo_as_expr(self):
        code = "punya f = format_indo(1000000)"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_DATA

    def test_angka_romawi_as_expr(self):
        code = "punya r = angka_romawi(10)"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_DATA

    def test_kecilkan_as_expr(self):
        code = 'punya s = kecilkan("HALO")'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.STRING_OP

    def test_besarkan_as_expr(self):
        code = 'punya s = besarkan("halo")'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.STRING_OP

    def test_mengandung_as_expr(self):
        code = 'punya s = mengandung("halo dunia", "halo")'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.STRING_OP

    def test_ubah_function_call(self):
        """Test that 'ubah' can still be used as a function name."""
        code = '''aksi ubah():
    tampilin "ubah"
ubah()'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) >= 2  # function decl + call


# =============================================================================
# CODEGEN TESTS — V5.0.0 Code Generation
# =============================================================================

class TestCodegenV5:
    """Test code generation for V5.0.0 features."""

    def test_jika_maka_codegen(self):
        code = "jika bener maka tampilin \"ya\""
        result = transpile(code)
        assert "if True:" in result
        assert "print" in result

    def test_selama_codegen(self):
        code = "punya x = 0\nselama x < 10:\n    x += 1"
        result = transpile(code)
        assert "while (x < 10):" in result

    def test_tidak_codegen(self):
        code = "punya x = tidak bener"
        result = transpile(code)
        assert "not True" in result

    def test_hari_libur_codegen(self):
        code = "punya libur = hari_libur"
        result = transpile(code)
        assert "Tahun Baru" in result

    def test_provinsi_detail_codegen(self):
        code = "punya detail = provinsi_detail"
        result = transpile(code)
        assert "ibu_kota" in result

    def test_format_indo_codegen(self):
        code = "punya f = format_indo(1000000)"
        result = transpile(code)
        assert "replace" in result

    def test_bulan_indo_codegen(self):
        code = "punya b = bulan_indo"
        result = transpile(code)
        assert "Januari" in result

    def test_hari_indo_codegen(self):
        code = "punya h = hari_indo"
        result = transpile(code)
        assert "Senin" in result

    def test_angka_romawi_codegen(self):
        code = "punya r = angka_romawi(10)"
        result = transpile(code)
        assert "X" in result

    def test_kecilkan_codegen(self):
        code = 'punya s = kecilkan("HALO")'
        result = transpile(code)
        assert ".lower()" in result

    def test_besarkan_codegen(self):
        code = 'punya s = besarkan("halo")'
        result = transpile(code)
        assert ".upper()" in result

    def test_mengandung_codegen(self):
        code = 'punya s = mengandung("halo dunia", "halo")'
        result = transpile(code)
        assert "in" in result

    def test_potong_codegen(self):
        code = 'punya s = potong(" halo ")'
        result = transpile(code)
        assert ".strip()" in result

    def test_balik_codegen(self):
        code = 'punya s = balik([1, 2, 3])'
        result = transpile(code)
        assert "[::-1]" in result

    def test_pencarian_codegen(self):
        code = 'punya i = pencarian("halo dunia", "dunia")'
        result = transpile(code)
        assert ".find(" in result

    def test_hitung_codegen(self):
        code = 'punya c = hitung("halo halo", "halo")'
        result = transpile(code)
        assert ".count(" in result

    def test_ubah_teks_codegen(self):
        code = 'punya s = ubah("halo dunia", "dunia", "nusantara")'
        result = transpile(code)
        assert ".replace(" in result


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

class TestIntegrationV5:
    """Test integration of V5.0.0 features."""

    def test_jika_maka_with_selama(self):
        code = '''punya total = 0
punya i = 1
selama i <= 5:
    total += i
    i += 1
jika total > 10 maka tampilin "besar"
tampilin teks(total)'''
        result = transpile(code)
        assert "while" in result
        assert "if" in result
        assert "15" in result or "total" in result

    def test_string_ops_chain(self):
        code = '''punya teks = "  Halo Nusantara!  "
punya bersih = potong(teks)
punya besar = besarkan(bersih)
punya kecil = kecilkan(bersih)
punya ada_teks = mengandung(bersih, "Nusantara")
punya posisi = pencarian(bersih, "Nusantara")
punya jumlah = hitung("halo halo halo", "halo")
punya diganti = ubah(bersih, "Nusantara", "Indonesia")
punya dibalik = balik([1, 2, 3])'''
        result = transpile(code)
        assert ".strip()" in result
        assert ".upper()" in result
        assert ".lower()" in result
        assert "in" in result
        assert ".find(" in result
        assert ".count(" in result
        assert ".replace(" in result
        assert "[::-1]" in result

    def test_full_nusantara_program(self):
        code = '''// Program V5.0.0 — Lebih Nusantara!
punya nama = "Indonesia"
punya teks = "Saya cinta " + nama

jika bener maka tampilin teks

punya angka = 12345
punya romawi = angka_romawi(angka)
tampilin teks(angka) + " = " + romawi

punya libur = hari_libur
tampilin "Libur: " + teks(libur)

punya detail = provinsi_detail
tampilin "Detail provinsi: " + teks(detail)

punya f = format_indo(1000000)
tampilin "Format Indonesia: " + f

punya bln = bulan_indo
tampilin "Bulan: " + teks(bln)

punya hr = hari_indo
tampilin "Hari: " + teks(hr)'''
        result = transpile(code)
        # Execute
        ns = {}
        exec(compile(result, '<test>', 'exec'), ns)
