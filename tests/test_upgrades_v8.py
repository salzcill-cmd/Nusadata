"""
Tests untuk NUSADATA V8.0.0 — Data Mega Upgrade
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


class TestGunung:
    def test_transpile(self):
        code = "punya g = gunung"
        result = transpile(code)
        assert "Puncak Jaya" in result

    def test_execution(self):
        code = "punya g = gunung\ntampilin(len(g))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["g"]) == 15

    def test_tertinggi(self):
        code = "punya g = gunung\ntampilin(g[0][\"tinggi\"])"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)


class TestSungai:
    def test_execution(self):
        code = "punya s = sungai\ntampilin(len(s))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["s"]) == 10


class TestDanau:
    def test_execution(self):
        code = "punya d = danau\ntampilin(len(d))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["d"]) == 10


class TestPantai:
    def test_execution(self):
        code = "punya p = pantai\ntampilin(len(p))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["p"]) == 15


class TestTamanNasional:
    def test_execution(self):
        code = "punya tn = taman_nasional\ntampilin(len(tn))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["tn"]) == 10


class TestKerajaan:
    def test_execution(self):
        code = "punya k = kerajaan\ntampilin(len(k))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["k"]) == 12


class TestUniversitas:
    def test_execution(self):
        code = "punya u = universitas\ntampilin(len(u))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["u"]) >= 8


class TestLiga:
    def test_execution(self):
        code = "punya l = liga\ntampilin(len(l))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["l"]) == 10


class TestMaskapai:
    def test_execution(self):
        code = "punya m = maskapai\ntampilin(len(m))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["m"]) == 10


class TestEkspor:
    def test_execution(self):
        code = "punya e = ekspor\ntampilin(len(e))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["e"]) == 10


class TestFlora:
    def test_execution(self):
        code = "punya f = flora\ntampilin(len(f))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["f"]) == 15


class TestFauna:
    def test_execution(self):
        code = "punya f = fauna\ntampilin(len(f))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["f"]) == 15


class TestPenemuan:
    def test_execution(self):
        code = "punya p = penemuan\ntampilin(len(p))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["p"]) >= 5


class TestFilterData:
    def test_transpile(self):
        code = 'punya data = [{"nama": "Budi", "umur": 25}, {"nama": "Andi", "umur": 30}]\npunya hasil = filter_data(data, "umur", 25)'
        result = transpile(code)
        assert "for" in result
        assert "get" in result

    def test_execution(self):
        code = 'punya data = [{"nama": "Budi", "umur": 25}, {"nama": "Andi", "umur": 30}, {"nama": "Citra", "umur": 25}]\npunya hasil = filter_data(data, "umur", 25)\ntampilin(hasil)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["hasil"]) == 2


class TestSortData:
    def test_transpile(self):
        code = 'punya data = [{"nama": "Budi", "umur": 25}, {"nama": "Andi", "umur": 30}]\npunya hasil = sort_data(data, "umur")'
        result = transpile(code)
        assert "sorted" in result

    def test_execution(self):
        code = 'punya data = [{"nama": "Budi", "umur": 30}, {"nama": "Andi", "umur": 20}]\npunya hasil = sort_data(data, "umur")\ntampilin(hasil)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"][0]["umur"] == 20


class TestStatistik:
    def test_transpile(self):
        code = "punya s = statistik([1, 2, 3, 4, 5])"
        result = transpile(code)
        assert "min" in result
        assert "max" in result

    def test_execution(self):
        code = "punya s = statistik([1, 2, 3, 4, 5])\ntampilin(s)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["s"]["min"] == 1
        assert ns["s"]["max"] == 5


class TestCariData:
    def test_execution(self):
        code = 'punya data = [{"nama": "Budi"}, {"nama": "Andi"}, {"nama": "Budiman"}]\npunya hasil = cari_data(data, "Bud")\ntampilin(hasil)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["hasil"]) == 2


class TestGabungData:
    def test_execution(self):
        code = "punya a = [1, 2]\npunya b = [3, 4]\npunya c = gabung_data(a, b)\ntampilin(c)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == [1, 2, 3, 4]


class TestFullProgram:
    def test_all_data_load(self):
        code = ('punya g = gunung\n'
                'punya s = sungai\n'
                'punya k = kerajaan\n'
                'punya f = fauna\n'
                'punya fl = flora\n'
                'punya u = universitas\n'
                'punya l = liga\n'
                'punya m = maskapai\n'
                'punya e = ekspor\n'
                'punya p = pantai\n'
                'punya d = danau\n'
                'punya tn = taman_nasional\n'
                'punya pen = penemuan')
        result = transpile(code)
        assert "Puncak Jaya" in result
        assert "Kapuas" in result
        assert "Sriwijaya" in result
        assert "Orangutan" in result

    def test_filter_execution(self):
        code = ('punya data = [{"nama": "Budi", "kota": "Jakarta"}, {"nama": "Andi", "kota": "Bandung"}, {"nama": "Citra", "kota": "Jakarta"}]\n'
                'punya dari_jakarta = filter_data(data, "kota", "Jakarta")\n'
                'tampilin(dari_jakarta)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["dari_jakarta"]) == 2

    def test_for_range_with_data(self):
        code = ('punya g = gunung\n'
                'punya tinggi_max = 0\n'
                'untuk i dari 0 sampai panjang(g):\n'
                '    kalau tidak g[i]["tinggi"] > tinggi_max:\n'
                '        lanjut\n'
                '    tinggi_max = g[i]["tinggi"]\n'
                'tampilin(tinggi_max)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["tinggi_max"] == 4884

    def test_sort_and_filter(self):
        code = ('punya f = fauna\n'
                'punya kritis = filter_data(f, "status", "Kritis")\n'
                'tampilin(kritis)')
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["kritis"]) >= 1
