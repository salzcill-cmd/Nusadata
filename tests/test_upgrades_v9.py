"""
Tests untuk NUSADATA V9.0.0 — Setara (Parity with other languages)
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


class TestOptionalChaining:
    """Test untuk optional chaining operator ?."""

    def test_optional_chaining_transpile(self):
        code = 'punya x = data?.nama'
        result = transpile(code)
        assert "getattr" in result

    def test_optional_chaining_execution(self):
        code = (
            'punya data = {"nama": "Budi"}\n'
            'punya x = data?.nama\n'
            'tampilin(x)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["x"] == "Budi"

    def test_optional_chaining_none(self):
        code = (
            'punya data = kosong\n'
            'punya x = data?.nama\n'
            'tampilin(x)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["x"] is None


class TestNullCoalescing:
    """Test untuk null coalescing operator ??"""

    def test_null_coalescing_transpile(self):
        code = 'punya x = data ?? "default"'
        result = transpile(code)
        assert "is not None" in result

    def test_null_coalescing_execution(self):
        code = (
            'punya data = kosong\n'
            'punya x = data ?? "default"\n'
            'tampilin(x)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["x"] == "default"

    def test_null_coalescing_with_value(self):
        code = (
            'punya data = "hello"\n'
            'punya x = data ?? "default"\n'
            'tampilin(x)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["x"] == "hello"


class TestListComprehension:
    """Test untuk list comprehension [expr untuk x dalam data]"""

    def test_basic_comprehension(self):
        code = 'punya hasil = [x * 2 untuk x dalam [1, 2, 3]]'
        result = transpile(code)
        assert "for" in result
        assert "*" in result

    def test_comprehension_execution(self):
        code = (
            'punya hasil = [x * 2 untuk x dalam [1, 2, 3]]\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == [2, 4, 6]

    def test_comprehension_with_filter(self):
        code = (
            'punya hasil = [x untuk x dalam [1, 2, 3, 4, 5] kalo x > 2]\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == [3, 4, 5]


class TestDictComprehension:
    """Test untuk dict comprehension {k: v untuk x dalam data}"""

    def test_basic_dict_comp(self):
        code = 'punya peta = {x: x * 2 untuk x dalam [1, 2, 3]}'
        result = transpile(code)
        assert "for" in result

    def test_dict_comp_execution(self):
        code = (
            'punya peta = {x: x * 2 untuk x dalam [1, 2, 3]}\n'
            'tampilin(peta)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["peta"] == {1: 2, 2: 4, 3: 6}

    def test_dict_comp_with_filter(self):
        code = (
            'punya peta = {x: x * x untuk x dalam [1, 2, 3, 4] kalo x > 2}\n'
            'tampilin(peta)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["peta"] == {3: 9, 4: 16}


class TestSetOperations:
    """Test untuk set operations"""

    def test_gabung_set(self):
        code = (
            'punya a = {1, 2, 3}\n'
            'punya b = {3, 4, 5}\n'
            'punya c = gabung_set(a, b)\n'
            'tampilin(c)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == {1, 2, 3, 4, 5}

    def test_iris_set(self):
        code = (
            'punya a = {1, 2, 3, 4}\n'
            'punya b = {3, 4, 5, 6}\n'
            'punya c = iris_set(a, b)\n'
            'tampilin(c)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == {3, 4}

    def test_selisih_set(self):
        code = (
            'punya a = {1, 2, 3, 4}\n'
            'punya b = {3, 4, 5, 6}\n'
            'punya c = selisih_set(a, b)\n'
            'tampilin(c)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == {1, 2}

    def test_buat_set(self):
        code = (
            'punya s = buat_set([1, 2, 2, 3, 3, 3])\n'
            'tampilin(s)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["s"] == {1, 2, 3}


class TestNewBuiltins:
    """Test untuk new V9.0.0 built-in functions"""

    def test_pilih(self):
        code = (
            'punya angka = [1, 2, 3]\n'
            'punya kuadrat = pilih(angka, aksi(x): balikin x * x)\n'
            'tampilin(kuadrat)'
        )
        result = transpile(code)
        assert "map" in result or "lambda" in result

    def test_kurangi(self):
        code = (
            'punya angka = [1, 2, 3, 4]\n'
            'punya jumlah = kurangi(angka, aksi(a, b): balikin a + b, 0)\n'
            'tampilin(jumlah)'
        )
        result = transpile(code)
        assert "reduce" in result or "functools" in result

    def test_gabung_set_exec(self):
        code = (
            'punya a = {1, 2, 3}\n'
            'punya b = {2, 3, 4}\n'
            'punya c = gabung_set(a, b)\n'
            'tampilin(c)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == {1, 2, 3, 4}

    def test_iris_set_exec(self):
        code = (
            'punya a = {1, 2, 3, 4}\n'
            'punya b = {3, 4, 5, 6}\n'
            'punya c = iris_set(a, b)\n'
            'tampilin(c)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == {3, 4}

    def test_selisih_set_exec(self):
        code = (
            'punya a = {1, 2, 3, 4}\n'
            'punya b = {3, 4, 5, 6}\n'
            'punya c = selisih_set(a, b)\n'
            'tampilin(c)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["c"] == {1, 2}


class TestTernaryOperator:
    """Test untuk ternary operator kalo kondisi ? true : false"""

    def test_basic_ternary(self):
        code = 'punya x = kalo 10 > 5 ? "besar" : "kecil"'
        result = transpile(code)
        assert "besar" in result

    def test_ternary_execution(self):
        code = (
            'punya x = 10\n'
            'punya hasil = kalo x > 5 ? "besar" : "kecil"\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == "besar"

    def test_ternary_false(self):
        code = (
            'punya x = 3\n'
            'punya hasil = kalo x > 5 ? "besar" : "kecil"\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == "kecil"


class TestFullProgramV9:
    """Test program lengkap dengan semua fitur V9"""

    def test_comprehensive_v9(self):
        code = (
            '// List comprehension\n'
            'punya kuadrat = [x * x untuk x dalam [1, 2, 3, 4, 5]]\n'
            'punya ganjil = [x untuk x dalam [1, 2, 3, 4, 5, 6] kalo x % 2 != 0]\n'
            '\n'
            '// Dict comprehension\n'
            'punya peta = {x: x * 10 untuk x dalam [1, 2, 3]}\n'
            '\n'
            '// Null coalescing\n'
            'punya data = kosong\n'
            'punya nama = data ?? "Anonim"\n'
            '\n'
            '// Ternary\n'
            'punya status = kalo 10 > 5 ? "OK" : "FAIL"\n'
            '\n'
            '// Set operations\n'
            'punya set_a = {1, 2, 3}\n'
            'punya set_b = {2, 3, 4}\n'
            'punya gabungan = gabung_set(set_a, set_b)\n'
            'punya irisan = iris_set(set_a, set_b)\n'
            'punya selisih = selisih_set(set_a, set_b)\n'
        )
        result = transpile(code)
        assert "for" in result  # list comprehension
        assert "if" in result  # comprehension filter
        assert "is not None" in result  # null coalescing
        assert "OK" in result  # ternary
        assert "|" in result  # set union
        assert "&" in result  # set intersection
        assert "-" in result  # set difference


# =============================================================================
# Advanced V9.0.0 Features
# =============================================================================

class TestAsyncAwait:
    """Test untuk async/await support"""

    def test_async_function_transpile(self):
        code = (
            'async aksi ambil_data(url):\n'
            '    balikin url'
        )
        result = transpile(code)
        assert "async def" in result
        assert "ambil_data" in result

    def test_await_transpile(self):
        code = (
            'async aksi proses():\n'
            '    punya hasil = tunggu_async ambil_data("url")\n'
            '    balikin hasil'
        )
        result = transpile(code)
        assert "async def" in result
        assert "await" in result

    def test_async_function_execution(self):
        code = (
            'async aksi sapa(nama):\n'
            '    balikin "Halo, " + nama\n'
            'punya loop = __import__("asyncio").new_event_loop()\n'
            'punya hasil = loop.run_until_complete(sapa("Budi"))\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == "Halo, Budi"


class TestYieldFrom:
    """Test untuk yield from support"""

    def test_yield_from_transpile(self):
        code = (
            'aksi gabung_semua(daftar1, daftar2):\n'
            '    hasilkan_dari daftar1\n'
            '    hasilkan_dari daftar2'
        )
        result = transpile(code)
        assert "yield from" in result

    def test_yield_from_execution(self):
        code = (
            'aksi gabung_semua(daftar1, daftar2):\n'
            '    hasilkan_dari daftar1\n'
            '    hasilkan_dari daftar2\n'
            'punya hasil = list(gabung_semua([1, 2], [3, 4]))\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)
        assert ns["hasil"] == [1, 2, 3, 4]


class TestImprovedMatchCase:
    """Test untuk improved match/case with guards"""

    def test_match_with_guard(self):
        code = (
            'cocokkan x:\n'
            '    n kalo n > 0: tampilin "positif"\n'
            '    n kalo n < 0: tampilin "negatif"\n'
            '    _: tampilin "nol"'
        )
        result = transpile(code)
        assert "match" in result
        assert "case" in result
        assert "if" in result  # guard

    def test_match_execution(self):
        code = (
            'punya x = 5\n'
            'cocokkan x:\n'
            '    1: tampilin "satu"\n'
            '    5: tampilin "lima"\n'
            '    _: tampilin "lainnya"'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)


class TestMultipleCatch:
    """Test untuk multiple catch clauses"""

    def test_multiple_catch_transpile(self):
        code = (
            'coba:\n'
            '    proses_data()\n'
            'tangkap error_type:\n'
            '    tampilin("Error tipe")\n'
            'tangkap_semua:\n'
            '    tampilin("Error lainnya")\n'
            'akhirnya:\n'
            '    tampilin("Selesai")'
        )
        result = transpile(code)
        assert "try" in result
        assert "except" in result
        assert "finally" in result

    def test_multiple_catch_execution(self):
        code = (
            'coba:\n'
            '    lempar ValueError("test")\n'
            'tangkap error:\n'
            '    tampilin("Error: " + teks(error))\n'
            'tangkap_semua:\n'
            '    tampilin("Lainnya")\n'
            'akhirnya:\n'
            '    tampilin("Selesai")'
        )
        result = transpile(code)
        ns = {}
        exec(compile(result, "<test>", "exec"), ns)


class TestParameterizedDecorators:
    """Test untuk parameterized decorators @dekorator(args)"""

    def test_simple_decorator(self):
        code = (
            '@dekorator\n'
            'aksi sapa():\n'
            '    tampilin "Halo"'
        )
        result = transpile(code)
        assert "@dekorator" in result
        assert "def sapa" in result

    def test_parameterized_decorator(self):
        code = (
            '@cache(ttl=3600, max_size=1000)\n'
            'aksi hitung(n):\n'
            '    balikin n * n'
        )
        result = transpile(code)
        assert "@cache(ttl=3600, max_size=1000)" in result
        assert "def hitung" in result

    def test_chained_decorators(self):
        code = (
            '@app.route("/api")\n'
            '@require_auth\n'
            '@cache(ttl=60)\n'
            'aksi endpoint():\n'
            '    balikin "OK"'
        )
        result = transpile(code)
        assert '@app.route("/api")' in result
        assert "@require_auth" in result
        assert "@cache(ttl=60)" in result
        assert "def endpoint" in result

    def test_class_decorator(self):
        code = (
            '@dataclass\n'
            'bentuk User:\n'
            '    nama: teks\n'
            '    umur: angka'
        )
        result = transpile(code)
        assert "@dataclass" in result
        assert "class User" in result

    def test_decorator_with_string_args(self):
        code = (
            '@app.route("/users", methods=["GET", "POST"])\n'
            'aksi users():\n'
            '    balikin "users"'
        )
        result = transpile(code)
        assert '@app.route' in result
        assert 'methods' in result
        assert 'def users' in result

    def test_decorator_execution(self):
        # Simple decorator that just calls the function
        code = (
            '@dekorator\n'
            'aksi sapa():\n'
            '    balikin "Halo"\n'
            'punya hasil = sapa()\n'
            'tampilin(hasil)'
        )
        result = transpile(code)
        assert "@dekorator" in result
        assert "def sapa" in result
        assert "return \"Halo\"" in result
