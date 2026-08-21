"""
Tests untuk NUSADATA V8.5.0 — Expanded Data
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


class TestKotaBesar:
    def test_execution(self):
        code = "punya kb = kota_besar\ntampilin(len(kb))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["kb"]) == 20


class TestAlatMusik:
    def test_execution(self):
        code = "punya am = alat_musik\ntampilin(len(am))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["am"]) == 15


class TestKainTradisional:
    def test_execution(self):
        code = "punya kt = kain_tradisional\ntampilin(len(kt))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["kt"]) == 15


class TestUpacaraAdat:
    def test_execution(self):
        code = "punya ua = upacara_adat\ntampilin(len(ua))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["ua"]) == 12


class TestTokohPewayangan:
    def test_execution(self):
        code = "punya tp = tokoh_pewayangan\ntampilin(len(tp))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["tp"]) == 20


class TestCandi:
    def test_execution(self):
        code = "punya c = candi\ntampilin(len(c))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["c"]) == 12


class TestArsitektur:
    def test_execution(self):
        code = "punya a = arsitektur\ntampilin(len(a))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["a"]) == 12


class TestTumbuhanObat:
    def test_execution(self):
        code = "punya to = tumbuhan_obat\ntampilin(len(to))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["to"]) == 15


class TestBunga:
    def test_execution(self):
        code = "punya b = bunga\ntampilin(len(b))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["b"]) == 15


class TestBuah:
    def test_execution(self):
        code = "punya bf = buah\ntampilin(len(bf))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["bf"]) == 15


class TestSayur:
    def test_execution(self):
        code = "punya sy = sayur\ntampilin(len(sy))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["sy"]) == 15


class TestIkan:
    def test_execution(self):
        code = "punya ik = ikan\ntampilin(len(ik))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["ik"]) == 15


class TestBurung:
    def test_execution(self):
        code = "punya br = burung\ntampilin(len(br))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["br"]) == 15


class TestReptil:
    def test_execution(self):
        code = "punya rp = reptil\ntampilin(len(rp))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["rp"]) == 12


class TestSerangga:
    def test_execution(self):
        code = "punya sg = serangga\ntampilin(len(sg))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["sg"]) == 12


class TestStartup:
    def test_execution(self):
        code = "punya st = startup\ntampilin(len(st))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["st"]) == 12


class TestBUMN:
    def test_execution(self):
        code = "punya bn = bumn\ntampilin(len(bn))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["bn"]) == 12


class TestMerek:
    def test_execution(self):
        code = "punya mk = merek\ntampilin(len(mk))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["mk"]) == 15


class TestFilm:
    def test_execution(self):
        code = "punya fm = film\ntampilin(len(fm))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["fm"]) == 15


class TestLaguNasional:
    def test_execution(self):
        code = "punya ln = lagu_nasional\ntampilin(len(ln))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["ln"]) == 15


class TestPuisi:
    def test_execution(self):
        code = "punya p = puisi\ntampilin(len(p))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["p"]) == 10


class TestSastra:
    def test_execution(self):
        code = "punya s = sastra\ntampilin(len(s))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["s"]) == 12


class TestSeniRupa:
    def test_execution(self):
        code = "punya sr = seni_rupa\ntampilin(len(sr))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["sr"]) == 12


class TestMusikIndo:
    def test_execution(self):
        code = "punya mi = musik_indo\ntampilin(len(mi))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["mi"]) == 12


class TestAtlet:
    def test_execution(self):
        code = "punya at = atlet\ntampilin(len(at))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["at"]) == 15


class TestMedali:
    def test_execution(self):
        code = "punya md = medali\ntampilin(len(md))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["md"]) == 10


class TestResep:
    def test_execution(self):
        code = "punya r = resep\ntampilin(len(r))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["r"]) == 10


class TestBumbu:
    def test_execution(self):
        code = "punya bb = bumbu\ntampilin(len(bb))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["bb"]) == 15


class TestMinuman:
    def test_execution(self):
        code = "punya mn = minuman\ntampilin(len(mn))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["mn"]) == 12


class TestJajanan:
    def test_execution(self):
        code = "punya jj = jajanan\ntampilin(len(jj))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["jj"]) == 15


class TestDataProcessingAdvanced:
    def test_head_data(self):
        code = "punya h = head_data([1,2,3,4,5], 3)\ntampilin(h)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["h"] == [1, 2, 3]

    def test_tail_data(self):
        code = "punya t = tail_data([1,2,3,4,5], 3)\ntampilin(t)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["t"] == [3, 4, 5]

    def test_unique_data(self):
        code = 'punya data = [{"k": "a"}, {"k": "b"}, {"k": "a"}]\npunya u = unique_data(data, "k")\ntampilin(u)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["u"]) == 2

    def test_count_data(self):
        code = 'punya data = [{"k": "a"}, {"k": "b"}, {"k": "a"}]\npunya c = count_data(data, "k")\ntampilin(c)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == 3

    def test_sum_data(self):
        code = 'punya data = [{"v": 10}, {"v": 20}, {"v": 30}]\npunya s = sum_data(data, "v")\ntampilin(s)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["s"] == 60

    def test_avg_data(self):
        code = 'punya data = [{"v": 10}, {"v": 20}, {"v": 30}]\npunya a = avg_data(data, "v")\ntampilin(a)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["a"] == 20.0

    def test_flatten_data(self):
        code = "punya f = flatten_data([[1,2],[3,4],[5]])\ntampilin(f)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["f"] == [1, 2, 3, 4, 5]

    def test_zip_data(self):
        code = "punya z = zip_data([1,2,3], [4,5,6])\ntampilin(z)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["z"] == [(1, 4), (2, 5), (3, 6)]

    def test_enumerate_data(self):
        code = "punya e = enumerate_data([10, 20, 30])\ntampilin(e)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["e"] == [(0, 10), (1, 20), (2, 30)]

    def test_chunk_data(self):
        code = "punya c = chunk_data([1,2,3,4,5,6], 2)\ntampilin(c)"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == [[1, 2], [3, 4], [5, 6]]

    def test_search_data(self):
        code = 'punya data = [{"nama": "Budi"}, {"nama": "Andi"}]\npunya r = search_data(data, "budi")\ntampilin(r)'
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert len(ns["r"]) == 1

    def test_sample_data(self):
        code = "punya s = sample_data([1,2,3,4,5], 3)\ntampilin(panjang(s))"
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["s"] is not None


class TestFullProgram:
    def test_all_data_load(self):
        code = (
            'punya kota = kota_besar\n'
            'punya musik = alat_musik\n'
            'punya kain = kain_tradisional\n'
            'punya upacara = upacara_adat\n'
            'punya wayang = tokoh_pewayangan\n'
            'punya candi_list = candi\n'
            'punya ars = arsitektur\n'
            'punya obat = tumbuhan_obat\n'
            'punya bng = bunga\n'
            'punya buah_list = buah\n'
            'punya syr = sayur\n'
            'punya ikn = ikan\n'
            'punya brg = burung\n'
            'punya rpl = reptil\n'
            'punya srg = serangga\n'
            'punya stp = startup\n'
            'punya bmn = bumn\n'
            'punya mrk = merek\n'
            'punya flm = film\n'
            'punya lagu = lagu_nasional\n'
            'punya pui = puisi\n'
            'punya sas = sastra\n'
            'punya snr = seni_rupa\n'
            'punya mik = musik_indo\n'
            'punya atl = atlet\n'
            'punya mdl = medali\n'
            'punya rsp = resep\n'
            'punya bmb = bumbu\n'
            'punya min = minuman\n'
            'punya jjn = jajanan'
        )
        result = transpile(code)
        assert "Jakarta" in result
        assert "Gamelan" in result
        assert "Batik" in result
        assert "Rendang" in result
