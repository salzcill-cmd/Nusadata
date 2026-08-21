"""
Tests untuk NUSADATA V7.0.0 — Lebih Ekspresif & Nusantara
"""

import sys
sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser
from nusadata.codegen import CodeGenerator


def transpile(code: str) -> str:
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


class TestForRange:
    """Test untuk loop untuk i dari start sampai end"""

    def test_basic_for_range(self):
        code = 'untuk i dari 0 sampai 5:\n    tampilin(i)'
        result = transpile(code)
        assert "for i in range(0, 5):" in result

    def test_for_range_with_step(self):
        code = 'untuk i dari 0 sampai 10 step 2:\n    tampilin(i)'
        result = transpile(code)
        assert "for i in range(0, 10, 2):" in result

    def test_for_range_keyword_var(self):
        """Variable name that is also a keyword (angka = KONVERT_ANGKA)"""
        code = 'untuk angka dari 1 sampai 100:\n    tampilin(angka)'
        result = transpile(code)
        assert "for angka in range(1, 100):" in result

    def test_for_range_with_expr(self):
        code = 'punya n = 10\nuntuk i dari 0 sampai n:\n    tampilin(i)'
        result = transpile(code)
        assert "for i in range(0, n):" in result

    def test_for_range_execution(self):
        code = 'punya hasil = 0\nuntuk i dari 1 sampai 6:\n    hasil = hasil + i\ntampilin(hasil)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == 15

    def test_for_range_step_execution(self):
        code = 'punya genap = []\nuntuk i dari 0 sampai 10 step 2:\n    genap.append(i)\ntampilin(genap)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["genap"] == [0, 2, 4, 6, 8]


class TestGuardClause:
    """Test untuk kalau tidak kondisi\n        lanjut"""

    def test_basic_guard_block(self):
        code = ('untuk i dari 0 sampai 10:\n'
                '    kalau tidak i > 5:\n'
                '        lanjut\n'
                '    tampilin(i)')
        result = transpile(code)
        assert "not i > 5" in result
        assert "continue" in result

    def test_guard_with_jika_block(self):
        code = ('untuk i dari 0 sampai 10:\n'
                '    jika tidak i % 2 == 0:\n'
                '        lanjut\n'
                '    tampilin(i)')
        result = transpile(code)
        assert "not" in result
        assert "continue" in result

    def test_guard_execution(self):
        code = ('punya genap = []\n'
                'untuk i dari 0 sampai 10:\n'
                '    kalau tidak i % 2 == 0:\n'
                '        lanjut\n'
                '    genap.append(i)\n'
                'tampilin(genap)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["genap"] == [0, 2, 4, 6, 8]

    def test_guard_with_break(self):
        code = ('punya angka = []\n'
                'untuk i dari 0 sampai 100:\n'
                '    kalau tidak i < 10:\n'
                '        stop\n'
                '    angka.append(i)\n'
                'tampilin(panjang(angka))')
        result = transpile(code)
        assert "not i < 10" in result
        assert "break" in result

    def test_guard_execution_break(self):
        code = ('punya angka = []\n'
                'untuk i dari 0 sampai 100:\n'
                '    kalau tidak i < 5:\n'
                '        stop\n'
                '    angka.append(i)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["angka"] == [0, 1, 2, 3, 4]


class TestPipeOperator:
    """Test untuk pipe operator |>"""

    def test_basic_pipe(self):
        code = 'punya data = [3, 1, 4, 1, 5]\npunya hasil = data |> urutkan()'
        result = transpile(code)
        assert "sorted(data)" in result

    def test_pipe_with_args(self):
        code = 'punya angka = [1, 2, 3, 4, 5]\npunya hasil = angka |> hapus_duplikat()'
        result = transpile(code)
        assert "list(dict.fromkeys(angka))" in result


class TestNusantaraV7:
    """Test untuk data Nusantara V7"""

    def test_mata_uang(self):
        code = 'punya mu = mata_uang'
        result = transpile(code)
        assert "IDR" in result
        assert "Rupiah" in result

    def test_pahlawan(self):
        code = 'punya p = pahlawan'
        result = transpile(code)
        assert "Soekarno" in result

    def test_tokoh_bangsa(self):
        code = 'punya t = tokoh_bangsa'
        result = transpile(code)
        assert "BJ Habibie" in result

    def test_bahasa_pemrograman(self):
        code = 'punya bp = bahasa_pemrograman'
        result = transpile(code)
        assert "NUSADATA" in result

    def test_pulau_nusantara(self):
        code = 'punya pn = pulau_nusantara'
        result = transpile(code)
        assert "Sumatera" in result
        assert "Jawa" in result

    def test_provinsi_lengkap(self):
        code = 'punya pl = provinsi_lengkap'
        result = transpile(code)
        assert "Aceh" in result
        assert "Banda Aceh" in result

    def test_suku_bangsa(self):
        code = 'punya sb = suku_bangsa'
        result = transpile(code)
        assert "Jawa" in result

    def test_tarian_tradisional(self):
        code = 'punya tt = tarian_tradisional'
        result = transpile(code)
        assert "Tari Kecak" in result

    def test_makanan_nusantara(self):
        code = 'punya mn = makanan_nusantara'
        result = transpile(code)
        assert "Rendang" in result

    def test_pahlawan_execution(self):
        code = 'punya p = pahlawan\ntampilin(len(p))'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["p"]) > 0


class TestMathV7:
    """Test untuk math lanjutan V7"""

    def test_logaritma(self):
        code = 'punya x = logaritma(100, 10)'
        result = transpile(code)
        assert "math.log(100, 10)" in result

    def test_logaritma_natural(self):
        code = 'punya x = logaritma(2.71828)'
        result = transpile(code)
        assert "math.log(2.71828)" in result

    def test_sin(self):
        code = 'punya x = sin(3.14)'
        result = transpile(code)
        assert "math.sin(3.14)" in result

    def test_cos(self):
        code = 'punya x = cos(0)'
        result = transpile(code)
        assert "math.cos(0)" in result

    def test_tak_hingga(self):
        code = 'punya x = tak_hingga'
        result = transpile(code)
        assert "float('inf')" in result

    def test_math_execution(self):
        code = 'punya x = sin(0)\ntampilin(x)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert abs(ns["x"]) < 1e-10


class TestFileOps:
    """Test untuk file operations"""

    def test_baca_file_paren(self):
        code = 'punya isi = baca_file("data.txt")'
        result = transpile(code)
        assert 'open("data.txt").read()' in result

    def test_tulis_file_paren(self):
        code = 'tulis_file("out.txt", "halo")'
        result = transpile(code)
        assert "open" in result
        assert "write" in result

    def test_tulis_file_expr(self):
        code = 'punya hasil = tulis_file("out.txt", "halo")'
        result = transpile(code)
        assert "open" in result
        assert "write" in result

    def test_baca_file_statement(self):
        code = 'punya isi = baca_file("data.txt")'
        result = transpile(code)
        assert 'open("data.txt").read()' in result


class TestRegexOps:
    """Test untuk regex operations"""

    def test_cocok_reguler(self):
        code = 'punya hasil = cocok_reguler("halo 123 dunia", "[0-9]+")'
        result = transpile(code)
        assert "re.search" in result

    def test_cari_reguler(self):
        code = 'punya angka_list = cari_reguler("halo 123 dunia 456", "[0-9]+")'
        result = transpile(code)
        assert "re.findall" in result

    def test_regex_execution(self):
        code = 'punya hasil = cocok_reguler("halo 123 dunia", "[0-9]+")\ntampilin(hasil)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] is True


class TestFullProgram:
    """Test program lengkap dengan semua fitur V7"""

    def test_full_program_transpile(self):
        code = (
            'punya angka = []\n'
            'untuk i dari 1 sampai 20 step 2:\n'
            '    angka.append(i)\n'
            'punya mu = mata_uang\n'
            'punya p = pahlawan\n'
            'punya x = sin(3.14159 / 2)\n'
            'punya tak_terhingga = tak_hingga\n'
        )
        result = transpile(code)
        assert "for i in range(1, 20, 2):" in result
        assert "math.sin" in result
        assert "float('inf')" in result

    def test_full_program_execution(self):
        code = ('punya hasil = 0\n'
                'untuk i dari 1 sampai 11:\n'
                '    kalau tidak i % 2 == 0:\n'
                '        lanjut\n'
                '    hasil = hasil + i\n'
                'tampilin(hasil)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == 30

    def test_for_range_with_step_execution(self):
        code = ('punya kelipatan3 = []\n'
                'untuk i dari 0 sampai 20 step 3:\n'
                '    kelipatan3.append(i)\n'
                'tampilin(kelipatan3)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["kelipatan3"] == [0, 3, 6, 9, 12, 15, 18]

    def test_nested_for_range(self):
        code = ('punya matriks = []\n'
                'untuk i dari 0 sampai 3:\n'
                '    punya baris = []\n'
                '    untuk j dari 0 sampai 3:\n'
                '        baris.append(i * 3 + j)\n'
                '    matriks.append(baris)\n'
                'tampilin(matriks)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["matriks"] == [[0, 1, 2], [3, 4, 5], [6, 7, 8]]

    def test_mixed_nusantara_and_loop(self):
        code = ('punya p = pahlawan\n'
                'punya jumlah = 0\n'
                'untuk i dari 0 sampai panjang(p):\n'
                '    jumlah = jumlah + 1\n'
                'tampilin(jumlah)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["jumlah"] == len(ns.get("p", []))
