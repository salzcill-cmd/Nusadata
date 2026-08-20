"""Unit Tests for NUSADATA V6.0.0"""

import sys
sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType
from nusadata.parser import NusaParser, NodeType
from nusadata.codegen import CodeGenerator


def transpile(code: str) -> str:
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


class TestLexerV6:
    def test_selesai_token(self):
        tokens = NusaLexer().tokenize("selesai")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.SELESAI in types

    def test_mulai_token(self):
        tokens = NusaLexer().tokenize("mulai")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.MULAI in types

    def test_pulau_token(self):
        tokens = NusaLexer().tokenize("pulau")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.PULAU in types

    def test_suku_token(self):
        tokens = NusaLexer().tokenize("suku")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.SUKU in types

    def test_pangkat_token(self):
        tokens = NusaLexer().tokenize("pangkat(2, 10)")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.PANGKAT in types

    def test_akar_token(self):
        tokens = NusaLexer().tokenize("akar(16)")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.AKAR in types

    def test_urutkan_token(self):
        tokens = NusaLexer().tokenize("urutkan([3,1,2])")
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.URUTKAN in types

    def test_potongan_token(self):
        tokens = NusaLexer().tokenize('potongan("halo", 0, 3)')
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert TokenType.POTONGAN in types


class TestParserV6:
    def test_selesai_node(self):
        code = "selesai"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert any(c.type == NodeType.END_STMT for c in ast.children)

    def test_mulai_node(self):
        code = "mulai"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert any(c.type == NodeType.BEGIN_STMT for c in ast.children)

    def test_pulau_as_expr(self):
        code = "punya p = pulau"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_DATA

    def test_pangkat_as_expr(self):
        code = "punya p = pangkat(2, 10)"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_MATH

    def test_urutkan_as_expr(self):
        code = "punya s = urutkan([3,1,2])"
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_LIST_OP

    def test_potongan_as_expr(self):
        code = 'punya p = potongan("halo", 0, 3)'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        var_node = [c for c in ast.children if c.type == NodeType.VARIABLE_DECL][0]
        assert var_node.children[0].type == NodeType.NUKE_STR_OP2


class TestCodegenV6:
    def test_selesai_codegen(self):
        code = "selesai"
        result = transpile(code)
        assert "import sys" in result
        assert "sys.exit()" in result

    def test_mulai_codegen(self):
        code = "mulai"
        result = transpile(code)
        assert "pass" in result

    def test_pulau_codegen(self):
        code = "punya p = pulau"
        result = transpile(code)
        assert "Sumatera" in result
        assert "Jawa" in result

    def test_suku_codegen(self):
        code = "punya s = suku"
        result = transpile(code)
        assert "Jawa" in result
        assert "Sunda" in result

    def test_bahasa_daerah_codegen(self):
        code = "punya b = bahasa_daerah"
        result = transpile(code)
        assert "Jawa" in result

    def test_makanan_khas_codegen(self):
        code = "punya m = makanan_khas"
        result = transpile(code)
        assert "Rendang" in result

    def test_senjata_codegen(self):
        code = "punya s = senjata"
        result = transpile(code)
        assert "Keris" in result

    def test_tarian_codegen(self):
        code = "punya t = tarian"
        result = transpile(code)
        assert "Kecak" in result

    def test_budaya_codegen(self):
        code = "punya b = budaya"
        result = transpile(code)
        assert "Batik" in result

    def test_lagu_daerah_codegen(self):
        code = "punya l = lagu_daerah"
        result = transpile(code)
        assert "Gambang" in result

    def test_pangkat_codegen(self):
        code = "punya p = pangkat(2, 10)"
        result = transpile(code)
        assert "2 ** 10" in result

    def test_akar_codegen(self):
        code = "punya a = akar(16)"
        result = transpile(code)
        assert "math.sqrt(16)" in result
        assert "import math" in result

    def test_modulo_codegen(self):
        code = "punya m = modulo(10, 3)"
        result = transpile(code)
        assert "10 % 3" in result

    def test_mutlak_codegen(self):
        code = "punya m = mutlak(-5)"
        result = transpile(code)
        assert "abs(" in result

    def test_bulatkan_codegen(self):
        code = "punya b = bulatkan(3.14)"
        result = transpile(code)
        assert "round(3.14)" in result

    def test_bulatkan_with_decimal_codegen(self):
        code = "punya b = bulatkan(3.14159, 2)"
        result = transpile(code)
        assert "round(3.14159, 2)" in result

    def test_maksimum_codegen(self):
        code = "punya m = maksimum(1, 5, 3)"
        result = transpile(code)
        assert "max(1, 5, 3)" in result

    def test_minimum_codegen(self):
        code = "punya m = minimum(1, 5, 3)"
        result = transpile(code)
        assert "min(1, 5, 3)" in result

    def test_urutkan_codegen(self):
        code = "punya s = urutkan([3,1,2])"
        result = transpile(code)
        assert "sorted([3, 1, 2])" in result

    def test_acak_acakan_codegen(self):
        code = "punya s = acak_acakan([1,2,3])"
        result = transpile(code)
        assert "__acak_acakan([1, 2, 3])" in result
        assert "def __acak_acakan" in result

    def test_hapus_duplikat_codegen(self):
        code = "punya d = hapus_duplikat([1,2,2,3])"
        result = transpile(code)
        assert "dict.fromkeys" in result

    def test_potongan_codegen(self):
        code = 'punya p = potongan("halo", 0, 3)'
        result = transpile(code)
        assert '"halo"[0:3]' in result

    def test_ganti_semua_codegen(self):
        code = 'punya g = ganti_semua("halo", "a", "o")'
        result = transpile(code)
        assert ".replace(" in result

    def test_mulai_dengan_codegen(self):
        code = 'punya m = mulai_dengan("halo", "ha")'
        result = transpile(code)
        assert ".startswith(" in result

    def test_akhiri_dengan_codegen(self):
        code = 'punya a = akhiri_dengan("halo", "lo")'
        result = transpile(code)
        assert ".endswith(" in result

    def test_hitung_elemen_codegen(self):
        code = "punya h = hitung_elemen([1,2,3])"
        result = transpile(code)
        assert "len([1, 2, 3])" in result


class TestIntegrationV6:
    def test_full_program(self):
        code = '''punya p = pulau
punya s = suku
punya m = makanan_khas
punya b = bahasa_daerah
punya t = tarian
punya sd = senjata
punya bd = budaya
punya ld = lagu_daerah

punya power = pangkat(2, 10)
punya root = akar(16)
punya mod = modulo(10, 3)
punya abs_val = mutlak(-5)
punya rounded = bulatkan(3.14)
punya mx = maksimum(1, 5, 3)
punya mn = minimum(1, 5, 3)

punya sorted_list = urutkan([3, 1, 2])
punya no_dup = hapus_duplikat([1, 2, 2, 3])
punya sub = potongan("halo dunia", 0, 4)
punya replaced = ganti_semua("halo", "a", "o")
punya starts = mulai_dengan("halo", "ha")
punya ends = akhiri_dengan("halo", "lo")
punya count = hitung_elemen([1, 2, 3])

tampilin "Pulau: " + teks(p)
tampilin "Suku: " + teks(s)
tampilin "Makanan: " + teks(m)
tampilin "2^10 = " + teks(power)
tampilin "sqrt(16) = " + teks(root)
tampilin "10%3 = " + teks(mod)
tampilin "|-5| = " + teks(abs_val)
tampilin "round(3.14) = " + teks(rounded)
tampilin "max(1,5,3) = " + teks(mx)
tampilin "min(1,5,3) = " + teks(mn)
tampilin "sorted = " + teks(sorted_list)
tampilin "no dup = " + teks(no_dup)
tampilin "sub = " + sub
tampilin "replaced = " + replaced
tampilin "starts = " + teks(starts)
tampilin "ends = " + teks(ends)
tampilin "count = " + teks(count)'''
        result = transpile(code)
        ns = {}
        exec(compile(result, '<test>', 'exec'), ns)
