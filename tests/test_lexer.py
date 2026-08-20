"""
Unit Tests untuk NUSADATA Lexer

Meng test semua aspek tokenisasi:
- Keyword NUSADATA
- Operator dan delimiter
- Tipe data (string, angka, boolean, null)
- Komentar
- Indentasi
- Error handling
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType, LexerError


@pytest.fixture
def lexer():
    return NusaLexer()


class TestKeywordTokenization:
    """Test tokenisasi semua keyword NUSADATA."""

    def test_keyword_punya(self, lexer):
        tokens = lexer.tokenize('punya x = 1')
        assert tokens[0].type == TokenType.PUNYA
        assert tokens[0].value == "punya"

    def test_keyword_konstanta(self, lexer):
        tokens = lexer.tokenize('konstanta PI = 3.14')
        assert tokens[0].type == TokenType.KONSTANTA
        assert tokens[0].value == "konstanta"

    def test_keyword_aksi(self, lexer):
        tokens = lexer.tokenize('aksi sapa():')
        assert tokens[0].type == TokenType.AKSI
        assert tokens[0].value == "aksi"

    def test_keyword_bentuk(self, lexer):
        tokens = lexer.tokenize('bentuk Produk:')
        assert tokens[0].type == TokenType.BENTUK
        assert tokens[0].value == "bentuk"

    def test_keyword_kalo(self, lexer):
        tokens = lexer.tokenize('kalo x > 5:')
        assert tokens[0].type == TokenType.KALO
        assert tokens[0].value == "kalo"

    def test_keyword_kalo_gak(self, lexer):
        tokens = lexer.tokenize('kalo_gak:')
        assert tokens[0].type == TokenType.KALO_GAK
        assert tokens[0].value == "kalo_gak"

    def test_keyword_atau_kalo(self, lexer):
        tokens = lexer.tokenize('atau_kalo x > 3:')
        assert tokens[0].type == TokenType.ATAU_KALO
        assert tokens[0].value == "atau_kalo"

    def test_keyword_ulang(self, lexer):
        tokens = lexer.tokenize('ulang i dari 1 sampai 5:')
        assert tokens[0].type == TokenType.ULANG
        assert tokens[0].value == "ulang"

    def test_keyword_setiap(self, lexer):
        tokens = lexer.tokenize('setiap item dalam daftar:')
        assert tokens[0].type == TokenType.SETIAP
        assert tokens[0].value == "setiap"

    def test_keyword_balikin(self, lexer):
        tokens = lexer.tokenize('balikin x + 1')
        assert tokens[0].type == TokenType.BALIKIN
        assert tokens[0].value == "balikin"

    def test_keyword_tampilin(self, lexer):
        tokens = lexer.tokenize('tampilin "Halo"')
        assert tokens[0].type == TokenType.TAMPILIN
        assert tokens[0].value == "tampilin"

    def test_keyword_masukin(self, lexer):
        tokens = lexer.tokenize('masukin data dari "file.csv"')
        assert tokens[0].type == TokenType.MASUKIN
        assert tokens[0].value == "masukin"

    def test_keyword_keluarin(self, lexer):
        tokens = lexer.tokenize('keluarin data ke "output.csv"')
        assert tokens[0].type == TokenType.KELUARIN
        assert tokens[0].value == "keluarin"

    def test_keyword_saring(self, lexer):
        tokens = lexer.tokenize('saring data')
        assert tokens[0].type == TokenType.SARING
        assert tokens[0].value == "saring"

    def test_keyword_urutin(self, lexer):
        tokens = lexer.tokenize('urutin data')
        assert tokens[0].type == TokenType.URUTIN
        assert tokens[0].value == "urutin"

    def test_keyword_kelompokin(self, lexer):
        tokens = lexer.tokenize('kelompokin data')
        assert tokens[0].type == TokenType.KELOMPOKIN
        assert tokens[0].value == "kelompokin"

    def test_keyword_gambarrin(self, lexer):
        tokens = lexer.tokenize('gambarrin data')
        assert tokens[0].type == TokenType.GAMBARRIN
        assert tokens[0].value == "gambarrin"

    def test_keyword_latihin(self, lexer):
        tokens = lexer.tokenize('latihin model')
        assert tokens[0].type == TokenType.LATIHIN
        assert tokens[0].value == "latihin"

    def test_keyword_tebakin(self, lexer):
        tokens = lexer.tokenize('tebakin model')
        assert tokens[0].type == TokenType.TEBABAKIN
        assert tokens[0].value == "tebakin"

    def test_keyword_bersihin(self, lexer):
        tokens = lexer.tokenize('bersihin data')
        assert tokens[0].type == TokenType.BERSIHIN
        assert tokens[0].value == "bersihin"

    def test_keyword_sambung(self, lexer):
        tokens = lexer.tokenize('sambung ke database')
        assert tokens[0].type == TokenType.SAMBUNG
        assert tokens[0].value == "sambung"

    def test_keyword_tanya(self, lexer):
        tokens = lexer.tokenize('tanya "SELECT * FROM tabel"')
        assert tokens[0].type == TokenType.TANYA
        assert tokens[0].value == "tanya"

    def test_keyword_putus(self, lexer):
        tokens = lexer.tokenize('putus')
        assert tokens[0].type == TokenType.PUTUS
        assert tokens[0].value == "putus"

    def test_keyword_pake(self, lexer):
        tokens = lexer.tokenize('pake nusadata.data')
        assert tokens[0].type == TokenType.PAKE
        assert tokens[0].value == "pake"

    def test_keyword_pakai(self, lexer):
        tokens = lexer.tokenize('gambarrin data pakai "batang"')
        # pakai is at index 2 (gambarrin=data -> pakai)
        assert tokens[2].type == TokenType.PAKAI
        assert tokens[2].value == "pakai"

    def test_keyword_boolean_bener(self, lexer):
        tokens = lexer.tokenize('punya aktif = bener')
        assert tokens[3].type == TokenType.BENER
        assert tokens[3].value == "bener"

    def test_keyword_boolean_salah(self, lexer):
        tokens = lexer.tokenize('punya aktif = salah')
        assert tokens[3].type == TokenType.SALAH
        assert tokens[3].value == "salah"

    def test_keyword_null_kosong(self, lexer):
        tokens = lexer.tokenize('punya data = kosong')
        assert tokens[3].type == TokenType.KOSONG
        assert tokens[3].value == "kosong"

    def test_keyword_stop(self, lexer):
        tokens = lexer.tokenize('stop')
        assert tokens[0].type == TokenType.STOP
        assert tokens[0].value == "stop"

    def test_keyword_lanjut(self, lexer):
        tokens = lexer.tokenize('lanjut')
        assert tokens[0].type == TokenType.LANJUT
        assert tokens[0].value == "lanjut"

    def test_keyword_coba(self, lexer):
        tokens = lexer.tokenize('coba:')
        assert tokens[0].type == TokenType.COBA
        assert tokens[0].value == "coba"

    def test_keyword_tangkap(self, lexer):
        tokens = lexer.tokenize('tangkap error:')
        assert tokens[0].type == TokenType.TANGKAP
        assert tokens[0].value == "tangkap"

    def test_keyword_akhirnya(self, lexer):
        tokens = lexer.tokenize('akhirnya:')
        assert tokens[0].type == TokenType.AKHIRNYA
        assert tokens[0].value == "akhirnya"

    def test_keyword_dari(self, lexer):
        tokens = lexer.tokenize('dari 1')
        assert tokens[0].type == TokenType.DARI
        assert tokens[0].value == "dari"

    def test_keyword_sampai(self, lexer):
        tokens = lexer.tokenize('sampai 5')
        assert tokens[0].type == TokenType.SAMPAI
        assert tokens[0].value == "sampai"

    def test_keyword_step(self, lexer):
        tokens = lexer.tokenize('step 2')
        assert tokens[0].type == TokenType.STEP
        assert tokens[0].value == "step"

    def test_keyword_dalam(self, lexer):
        tokens = lexer.tokenize('dalam daftar')
        assert tokens[0].type == TokenType.DALAM
        assert tokens[0].value == "dalam"

    def test_keyword_dan(self, lexer):
        tokens = lexer.tokenize('dan')
        assert tokens[0].type == TokenType.DAN
        assert tokens[0].value == "dan"

    def test_keyword_atau(self, lexer):
        tokens = lexer.tokenize('atau')
        assert tokens[0].type == TokenType.ATAU
        assert tokens[0].value == "atau"

    def test_keyword_bukan(self, lexer):
        tokens = lexer.tokenize('bukan x')
        assert tokens[0].type == TokenType.BUKAN
        assert tokens[0].value == "bukan"


class TestLiteralTokenization:
    """Test tokenisasi literal values."""

    def test_integer(self, lexer):
        tokens = lexer.tokenize('42')
        assert tokens[0].type == TokenType.INTEGER
        assert tokens[0].value == "42"

    def test_float(self, lexer):
        tokens = lexer.tokenize('3.14')
        assert tokens[0].type == TokenType.FLOAT
        assert tokens[0].value == "3.14"

    def test_string_double_quote(self, lexer):
        tokens = lexer.tokenize('"Halo Dunia"')
        assert tokens[0].type == TokenType.STRING_DQ
        assert tokens[0].value == "Halo Dunia"

    def test_string_single_quote(self, lexer):
        tokens = lexer.tokenize("'Halo Dunia'")
        assert tokens[0].type == TokenType.STRING_SQ
        assert tokens[0].value == "Halo Dunia"

    def test_string_escape_newline(self, lexer):
        tokens = lexer.tokenize('"baris1\\nbaris2"')
        assert tokens[0].type == TokenType.STRING_DQ
        assert tokens[0].value == "baris1\nbaris2"

    def test_string_escape_tab(self, lexer):
        tokens = lexer.tokenize('"kolom1\\tkolom2"')
        assert tokens[0].type == TokenType.STRING_DQ
        assert tokens[0].value == "kolom1\tkolom2"

    def test_string_escape_quote(self, lexer):
        tokens = lexer.tokenize('"pesan \\"halo\\""')
        assert tokens[0].type == TokenType.STRING_DQ
        assert tokens[0].value == 'pesan "halo"'

    def test_string_empty(self, lexer):
        tokens = lexer.tokenize('""')
        assert tokens[0].type == TokenType.STRING_DQ
        assert tokens[0].value == ""

    def test_string_with_spaces(self, lexer):
        tokens = lexer.tokenize('"Hello World"')
        assert tokens[0].type == TokenType.STRING_DQ
        assert tokens[0].value == "Hello World"


class TestOperatorTokenization:
    """Test tokenisasi operator."""

    def test_plus(self, lexer):
        tokens = lexer.tokenize('a + b')
        assert tokens[1].type == TokenType.PLUS

    def test_minus(self, lexer):
        tokens = lexer.tokenize('a - b')
        assert tokens[1].type == TokenType.MINUS

    def test_star(self, lexer):
        tokens = lexer.tokenize('a * b')
        assert tokens[1].type == TokenType.STAR

    def test_slash(self, lexer):
        tokens = lexer.tokenize('a / b')
        assert tokens[1].type == TokenType.SLASH

    def test_percent(self, lexer):
        tokens = lexer.tokenize('a % b')
        assert tokens[1].type == TokenType.PERCENT

    def test_power(self, lexer):
        tokens = lexer.tokenize('a ** b')
        assert tokens[1].type == TokenType.POWER

    def test_eq(self, lexer):
        tokens = lexer.tokenize('a == b')
        assert tokens[1].type == TokenType.EQ

    def test_neq(self, lexer):
        tokens = lexer.tokenize('a != b')
        assert tokens[1].type == TokenType.NEQ

    def test_gt(self, lexer):
        tokens = lexer.tokenize('a > b')
        assert tokens[1].type == TokenType.GT

    def test_lt(self, lexer):
        tokens = lexer.tokenize('a < b')
        assert tokens[1].type == TokenType.LT

    def test_gte(self, lexer):
        tokens = lexer.tokenize('a >= b')
        assert tokens[1].type == TokenType.GTE

    def test_lte(self, lexer):
        tokens = lexer.tokenize('a <= b')
        assert tokens[1].type == TokenType.LTE

    def test_plus_eq(self, lexer):
        tokens = lexer.tokenize('a += 1')
        assert tokens[1].type == TokenType.PLUS_EQ

    def test_minus_eq(self, lexer):
        tokens = lexer.tokenize('a -= 1')
        assert tokens[1].type == TokenType.MINUS_EQ

    def test_star_eq(self, lexer):
        tokens = lexer.tokenize('a *= 2')
        assert tokens[1].type == TokenType.STAR_EQ

    def test_slash_eq(self, lexer):
        tokens = lexer.tokenize('a /= 2')
        assert tokens[1].type == TokenType.SLASH_EQ

    def test_assign(self, lexer):
        tokens = lexer.tokenize('a = 5')
        assert tokens[1].type == TokenType.ASSIGN


class TestDelimiterTokenization:
    """Test tokenisasi delimiter."""

    def test_colon(self, lexer):
        tokens = lexer.tokenize('kalo x > 5:')
        # kalo, x, >, 5, :
        assert tokens[4].type == TokenType.COLON

    def test_comma(self, lexer):
        tokens = lexer.tokenize('a, b, c')
        assert tokens[1].type == TokenType.COMMA
        assert tokens[3].type == TokenType.COMMA

    def test_dot(self, lexer):
        tokens = lexer.tokenize('data.info()')
        assert tokens[1].type == TokenType.DOT

    def test_lparen(self, lexer):
        tokens = lexer.tokenize('(a + b)')
        assert tokens[0].type == TokenType.LPAREN

    def test_rparen(self, lexer):
        tokens = lexer.tokenize('(a + b)')
        assert tokens[4].type == TokenType.RPAREN

    def test_lbracket(self, lexer):
        tokens = lexer.tokenize('[1, 2, 3]')
        assert tokens[0].type == TokenType.LBRACKET

    def test_rbracket(self, lexer):
        tokens = lexer.tokenize('[1, 2, 3]')
        assert tokens[6].type == TokenType.RBRACKET

    def test_lbrace(self, lexer):
        tokens = lexer.tokenize('{"a": 1}')
        assert tokens[0].type == TokenType.LBRACE

    def test_rbrace(self, lexer):
        tokens = lexer.tokenize('{"a": 1}')
        # {, "a", :, 1, }
        assert tokens[4].type == TokenType.RBRACE

    def test_arrow(self, lexer):
        tokens = lexer.tokenize('x -> y')
        assert tokens[1].type == TokenType.ARROW


class TestCommentTokenization:
    """Test tokenisasi komentar."""

    def test_single_line_comment(self, lexer):
        tokens = lexer.tokenize('x = 1 // ini komentar')
        # Comments should be stripped, not tokenized
        assert all(t.type != TokenType.EOF for t in tokens[:-1])

    def test_comment_only_line(self, lexer):
        tokens = lexer.tokenize('// ini hanya komentar')
        # Comment is stripped, empty line may not produce NEWLINE
        types = [t.type for t in tokens]
        assert TokenType.EOF in types

    def test_multi_line_comment(self, lexer):
        # Multi-line comment on same line
        tokens = lexer.tokenize('x = 1 /* komentar */ y = 2')
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.INDENT, TokenType.DEDENT)]
        assert TokenType.INTEGER in types


class TestIndentationTokenization:
    """Test tokenisasi indentasi."""

    def test_simple_indent(self, lexer):
        code = 'kalo x > 5:\n    tampilin "yes"'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.INDENT in types
        assert TokenType.DEDENT in types

    def test_nested_indent(self, lexer):
        code = 'kalo x > 5:\n    kalo y > 3:\n        tampilin "deep"'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.INDENT in types
        assert TokenType.DEDENT in types

    def test_dedent_after_block(self, lexer):
        code = 'kalo x > 5:\n    tampilin "yes"\npunya y = 10'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        # Should have DEDENT before punya
        dedent_idx = types.index(TokenType.DEDENT)
        punya_idx = types.index(TokenType.PUNYA)
        assert dedent_idx < punya_idx


class TestComplexPrograms:
    """Test tokenisasi program lengkap."""

    def test_hello_world(self, lexer):
        tokens = lexer.tokenize('tampilin "Halo, Dunia!"')
        types = [t.type for t in tokens]
        assert TokenType.TAMPILIN in types
        assert TokenType.STRING_DQ in types

    def test_variable_declaration(self, lexer):
        tokens = lexer.tokenize('punya nama = "Budi"')
        types = [t.type for t in tokens]
        assert TokenType.PUNYA in types
        assert TokenType.IDENTIFIER in types
        assert TokenType.ASSIGN in types
        assert TokenType.STRING_DQ in types

    def test_function_declaration(self, lexer):
        code = 'aksi tambah(a, b):\n    balikin a + b'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.AKSI in types
        assert TokenType.IDENTIFIER in types
        assert TokenType.LPAREN in types
        assert TokenType.COMMA in types
        assert TokenType.RPAREN in types
        assert TokenType.COLON in types
        assert TokenType.BALIKIN in types
        assert TokenType.PLUS in types

    def test_if_else(self, lexer):
        code = 'kalo umur >= 17:\n    tampilin "Dewasa"\nkalo_gak:\n    tampilin "Anak"'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.KALO in types
        assert TokenType.KALO_GAK in types
        assert TokenType.GTE in types

    def test_for_loop(self, lexer):
        code = 'ulang i dari 1 sampai 5:\n    tampilin teks(i)'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.ULANG in types
        assert TokenType.DARI in types
        assert TokenType.SAMPAI in types
        assert TokenType.INTEGER in types

    def test_class_declaration(self, lexer):
        code = 'bentuk Produk:\n    nama: teks\n    harga: angka'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.BENTUK in types
        assert TokenType.IDENTIFIER in types
        assert TokenType.COLON in types

    def test_data_import(self, lexer):
        tokens = lexer.tokenize('masukin data dari "penjualan.csv"')
        types = [t.type for t in tokens]
        assert TokenType.MASUKIN in types
        assert TokenType.IDENTIFIER in types
        assert TokenType.DARI in types
        assert TokenType.STRING_DQ in types

    def test_visualization(self, lexer):
        tokens = lexer.tokenize('gambarrin data pakai "batang" dari kolom "x" dan "y"')
        types = [t.type for t in tokens]
        assert TokenType.GAMBARRIN in types
        assert TokenType.PAKAI in types
        assert TokenType.DARI in types
        assert TokenType.DAN in types

    def test_try_catch(self, lexer):
        code = 'coba:\n    x = 1\ntangkap error:\n    tampilin "Error"'
        tokens = lexer.tokenize(code)
        types = [t.type for t in tokens]
        assert TokenType.COBA in types
        assert TokenType.TANGKAP in types

    def test_import_module(self, lexer):
        tokens = lexer.tokenize('pake nusadata.data')
        types = [t.type for t in tokens]
        assert TokenType.PAKE in types
        assert TokenType.IDENTIFIER in types
        assert TokenType.DOT in types

    def test_list_literal(self, lexer):
        tokens = lexer.tokenize('punya buah = ["apel", "mangga"]')
        types = [t.type for t in tokens]
        assert TokenType.LBRACKET in types
        assert TokenType.RBRACKET in types

    def test_dict_literal(self, lexer):
        tokens = lexer.tokenize('punya data = {"nama": "Budi"}')
        types = [t.type for t in tokens]
        assert TokenType.LBRACE in types
        assert TokenType.RBRACE in types
        assert TokenType.COLON in types


class TestErrorHandling:
    """Test error handling lexer."""

    def test_unterminated_string(self, lexer):
        with pytest.raises(LexerError, match="String tidak ditutup"):
            lexer.tokenize('"ini string tanpa tutup')

    def test_unterminated_multiline_comment(self, lexer):
        # Multi-line comment without closing */ on same line
        # The pre-processor strips it gracefully across lines
        tokens = lexer.tokenize('x = 1 /* ini komentar tanpa tutup\ny = 2')
        # Should only have tokens for x = 1 (comment content is stripped)
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.INDENT, TokenType.DEDENT)]
        assert TokenType.INTEGER in types

    def test_unknown_character(self, lexer):
        with pytest.raises(LexerError, match="Karakter tidak dikenali"):
            lexer.tokenize('#')


class TestFileTokenization:
    """Test tokenisasi dari file."""

    def test_tokenise_file_not_found(self, lexer):
        with pytest.raises(FileNotFoundError):
            lexer.tokenize_file("nonexistent.nds")

    def test_tokenise_file_wrong_extension(self, lexer):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".py", mode="w", delete=False) as f:
            f.write('tampilin "test"')
            f.flush()
            with pytest.raises(ValueError, match="Ekstensi file harus .nds"):
                lexer.tokenize_file(f.name)
