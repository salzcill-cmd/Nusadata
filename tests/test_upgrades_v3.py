"""
Unit Tests untuk NUSADATA Language Upgrades V3

Meng test:
- Decorators: @dekorator aksi nama():
- Context managers: pakai expr sebagai f:
- Generators: hasilkan expr
- Walrus operator: (name := expr)
- Tuple unpacking: punya (a, b) = (1, 2)
- Multiple assignment: punya a, b = 1, 2
- Enum support: jenis MyEnum:
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType
from nusadata.parser import NusaParser, NodeType
from nusadata.codegen import CodeGenerator
from nusadata.runtime import nusadata_safe_exec


def transpile(code: str) -> str:
    """Helper: source code NUSADATA → kode Python."""
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# Lexer: New Token V3
# =============================================================================

class TestNewTokensV3:
    """Test new tokens V3 in lexer."""

    def test_at_token(self):
        tokens = NusaLexer().tokenize('@staticmethod')
        at_tokens = [t for t in tokens if t.type == TokenType.AT]
        assert len(at_tokens) == 1

    def test_yield_keyword(self):
        tokens = NusaLexer().tokenize('hasilkan 42')
        assert any(t.type == TokenType.HASILKAN for t in tokens)

    def test_context_manager_token(self):
        tokens = NusaLexer().tokenize('pakai_ctx "file.txt"')
        # The pakai_ctx token should be recognized
        assert any(t.type == TokenType.PAKAI_CTX for t in tokens)


# =============================================================================
# Decorators
# =============================================================================

class TestDecorators:
    """Test decorators: @dekorator."""

    def test_single_decorator_function(self):
        code = '@staticmethod\naksi sapa():\n    tampilin "Halo"'
        result = transpile(code)
        assert '@staticmethod' in result
        assert 'def sapa' in result

    def test_multiple_decorators(self):
        code = '@staticmethod\n@property\naksi nama():\n    balikin "Budi"'
        result = transpile(code)
        assert '@staticmethod' in result
        assert '@property' in result
        assert 'def nama' in result

    def test_decorator_execution(self):
        code = '@staticmethod\naksi hitung():\n    balikin 42'
        result = transpile(code)
        assert '@staticmethod' in result
        assert 'def hitung' in result

    def test_decorator_class(self):
        code = '@dataclass\nbentuk DataClass:\n    nama: teks'
        result = transpile(code)
        assert '@dataclass' in result
        assert 'class DataClass' in result


# =============================================================================
# Context Managers
# =============================================================================

class TestContextManagers:
    """Test context managers: pakai_ctx expr sebagai f:."""

    def test_context_manager_basic(self):
        code = 'pakai_ctx "file.txt" sebagai f:\n    tampilin "OK"'
        result = transpile(code)
        assert 'with' in result
        assert 'as f' in result

    def test_context_manager_without_var(self):
        code = 'pakai_ctx "file.txt":\n    tampilin "OK"'
        result = transpile(code)
        assert 'with' in result
        assert 'as' not in result

    def test_context_manager_execution(self):
        code = 'pakai_ctx open("/dev/null", "w") sebagai f:\n    f.write("test")'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_context_manager_with_expression(self):
        code = 'punya mode = "w"\npakai_ctx open("/dev/null", mode) sebagai f:\n    f.write("test")'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_context_manager_nested(self):
        code = 'pakai_ctx open("/dev/null", "w") sebagai f1:\n    pakai_ctx open("/dev/null", "r") sebagai f2:\n        tampilin "nested"'
        result = transpile(code)
        assert result.count('with') == 2


# =============================================================================
# Generators (yield)
# =============================================================================

class TestGenerators:
    """Test generators: hasilkan expr."""

    def test_yield_basic(self):
        code = 'aksi genap():\n    hasilkan 1\n    hasilkan 2\n    hasilkan 3'
        result = transpile(code)
        assert 'yield' in result
        assert 'def genap' in result

    def test_yield_with_expression(self):
        code = 'aksi kuadrat(n):\n    hasilkan n * n'
        result = transpile(code)
        assert 'yield' in result

    def test_yield_empty(self):
        code = 'aksi buat_kosong():\n    hasilkan'
        result = transpile(code)
        assert 'yield' in result

    def test_yield_execution(self):
        code = '''aksi bilangan():
    hasilkan 1
    hasilkan 2
    hasilkan 3

punya hasil = list(bilangan())
tampilin teks(panjang(hasil))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_yield_with_loop(self):
        code = '''aksi counter(dari_val, sampai_val):
    ulang i dari dari_val sampai sampai_val:
        hasilkan i

punya hasil = list(counter(1, 5))
tampilin teks(panjang(hasil))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Walrus Operator
# =============================================================================

class TestWalrusOperator:
    """Test walrus operator: (name := expr)."""

    def test_walrus_in_assignment(self):
        code = 'punya x = (n := 5)'
        result = transpile(code)
        assert ':=' in result

    def test_walrus_execution(self):
        code = 'punya x = (n := 42)\ntampilin teks(x)'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_walrus_value(self):
        code = 'punya x = (n := 5 + 3)'
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("x") == 8
        assert g.get("n") == 8

    def test_walrus_complex_expression(self):
        code = 'punya data = [1, 2, 3, 4, 5]\npunya hasil = (total := panjang(data))'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Tuple Unpacking
# =============================================================================

class TestTupleUnpacking:
    """Test tuple unpacking: punya (a, b) = (1, 2)."""

    def test_basic_unpacking(self):
        code = 'punya (a, b) = (1, 2)'
        result = transpile(code)
        assert 'a, b' in result
        assert '= (1, 2)' in result

    def test_unpacking_three_vars(self):
        code = 'punya (x, y, z) = (1, 2, 3)'
        result = transpile(code)
        assert 'x, y, z' in result

    def test_unpacking_execution(self):
        code = 'punya (a, b) = (10, 20)\ntampilin teks(a + b)'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_unpacking_values(self):
        code = 'punya (a, b) = (10, 20)'
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("a") == 10
        assert g.get("b") == 20

    def test_unpacking_from_function(self):
        code = '''aksi bagi():
    balikin (100, 200)

punya (x, y) = bagi()
tampilin teks(x + y)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Multiple Assignment
# =============================================================================

class TestMultipleAssignment:
    """Test multiple assignment: punya a, b = 1, 2."""

    def test_basic_multiple(self):
        code = 'punya a, b = 1, 2'
        result = transpile(code)
        assert 'a, b' in result
        assert '= 1, 2' in result or 'a, b = (1, 2)' in result

    def test_multiple_three_vars(self):
        code = 'punya x, y, z = 1, 2, 3'
        result = transpile(code)
        assert 'x, y, z' in result

    def test_multiple_execution(self):
        code = 'punya a, b, c = 1, 2, 3\ntampilin teks(a + b + c)'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_multiple_values(self):
        code = 'punya a, b = 10, 20'
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("a") == 10
        assert g.get("b") == 20


# =============================================================================
# Enum Support
# =============================================================================

class TestEnumSupport:
    """Test enum support: jenis MyEnum."""

    def test_basic_enum(self):
        code = '''jenis Status:
    AKTIF = "aktif"
    NONAKTIF = "nonaktif"'''
        result = transpile(code)
        assert 'class Status(Enum)' in result
        assert 'AKTIF' in result
        assert 'from enum import Enum' in result

    def test_enum_auto(self):
        code = '''jenis Warna:
    MERAH
    BIRU
    HIJAU'''
        result = transpile(code)
        assert 'class Warna(Enum)' in result
        assert 'auto()' in result
        assert 'from enum import auto' in result

    def test_enum_execution(self):
        code = '''jenis Status:
    AKTIF = "aktif"
    NONAKTIF = "nonaktif"

tampilin teks(Status.AKTIF.value)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_enum_with_decorator(self):
        code = '''@unique
jenis Warna:
    MERAH = 1
    BIRU = 2'''
        result = transpile(code)
        assert '@unique' in result
        assert 'class Warna(Enum)' in result


# =============================================================================
# Integration Tests
# =============================================================================

class TestV3Integration:
    """Test integrasi fitur V3."""

    def test_program_with_decorators_and_generators(self):
        code = '''@staticmethod
aksi gen():
    hasilkan 1
    hasilkan 2

punya hasil = list(gen())
tampilin teks(panjang(hasil))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_program_with_tuple_unpacking_and_walrus(self):
        code = '''punya (a, b) = (10, 20)
punya total = (hasil := a + b)
tampilin teks(hasil)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_program_with_context_manager_and_enum(self):
        code = '''jenis Mode:
    BACA = "r"
    TULIS = "w"

pakai_ctx open("/dev/null", Mode.TULIS.value) sebagai f:
    f.write("test data")
tampilin "Selesai"'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_program_with_all_v3_features(self):
        code = '''// Program dengan semua fitur V3

// Enum
jenis Status:
    AKTIF = "aktif"
    INAKTIF = "inaktif"

// Tuple unpacking
punya (nama, umur) = ("Budi", 17)

// Walrus operator
punya data = [1, 2, 3, 4, 5]
punya banyak = (n := panjang(data))

// Generator
@staticmethod
aksi genap():
    hasilkan 2
    hasilkan 4
    hasilkan 6

punya hasil_genap = list(genap())

// Context manager
pakai_ctx open("/dev/null", "w") sebagai f:
    f.write(teks(nama))

// Multiple assignment
punya x, y = 10, 20

tampilin "Semua fitur V3 berhasil!"'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_decorator_with_default_args(self):
        code = '''aksi sapa(nama = "Dunia"):
    tampilin "Halo " + nama'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_yield_with_list_comp(self):
        code = '''aksi buat_list():
    hasilkan 1
    hasilkan 2
    hasilkan 3

punya angka = list(buat_list())
punya genap = [x untuk x dalam angka kalo x % 2 == 0]
tampilin teks(panjang(genap))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True
