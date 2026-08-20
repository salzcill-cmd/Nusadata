"""
Unit Tests untuk NUSADATA Language V3.0.0

Meng test:
- Exception raising: lempar expr [dari cause]
- Exception chaining: lempar expr dari cause
- Dictionary comprehension: {k: v untuk k, v dalam items}
- Set comprehension: {expr untuk x dalam iterable}
- Do-while loop: ulang: ... kalau condition
- Import from: pake name dari package
- Slice notation: data[1:5], data[::2]
- Global/Nonlocal: global/nonlokal variabel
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
# Lexer: New Tokens V3.0.0
# =============================================================================

class TestNewTokensV3_1:
    """Test new tokens V3.0.0 in lexer."""

    def test_global_keyword(self):
        tokens = NusaLexer().tokenize('global x')
        assert any(t.type == TokenType.GLOBAL for t in tokens)

    def test_nonlokal_keyword(self):
        tokens = NusaLexer().tokenize('nonlokal x')
        assert any(t.type == TokenType.NONLOKAL for t in tokens)


# =============================================================================
# Exception Raising
# =============================================================================

class TestRaiseException:
    """Test exception raising: lempar expr."""

    def test_raise_basic(self):
        code = 'lempar ValueError("salah")'
        result = transpile(code)
        assert 'raise ValueError' in result

    def test_raise_with_variable(self):
        code = 'punya err = "error"\nlempar RuntimeError(err)'
        result = transpile(code)
        assert 'raise RuntimeError' in result

    def test_raise_execution(self):
        code = '''coba:
    lempar ValueError("test error")
tangkap e:
    tampilin teks(e)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_raise_chaining(self):
        code = '''coba:
    coba:
        lempar ValueError("asal")
    tangkap e1:
        lempar RuntimeError(" wrapper") dari e1
tangkap e2:
    tampilin teks(e2)'''
        result = transpile(code)
        assert 'from' in result

    def test_raise_chaining_execution(self):
        code = '''coba:
    coba:
        lempar ValueError("asal")
    tangkap e1:
        lempar RuntimeError("wrapper") dari e1
tangkap e2:
    tampilin "caught"'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Dictionary Comprehension
# =============================================================================

class TestDictComprehension:
    """Test dict comprehension: {k: v untuk k, v dalam items}."""

    def test_basic_dict_comp(self):
        code = 'punya data = {"a": 1, "b": 2, "c": 3}\npunya doubled = {k: v * 2 untuk k, v dalam data.items()}'
        result = transpile(code)
        assert 'for' in result
        assert 'in' in result

    def test_dict_comp_with_filter(self):
        code = 'punya data = {"a": 1, "b": 2, "c": 3}\npunya filtered = {k: v untuk k, v dalam data.items() kalau v > 1}'
        result = transpile(code)
        assert 'if' in result

    def test_dict_comp_execution(self):
        code = '''punya data = {"a": 1, "b": 2, "c": 3}
punya doubled = {k: v * 2 untuk k, v dalam data.items()}
tampilin teks(panjang(doubled))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_dict_comp_values(self):
        code = '''punya data = {"a": 1, "b": 2, "c": 3}
punya doubled = {k: v * 2 untuk k, v dalam data.items()}'''
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("doubled") == {"a": 2, "b": 4, "c": 6}


# =============================================================================
# Set Comprehension
# =============================================================================

class TestSetComprehension:
    """Test set comprehension: {expr untuk x dalam iterable}."""

    def test_basic_set_comp(self):
        code = 'punya angka = [1, 2, 2, 3, 3, 3]\npunya unik = {x untuk x dalam angka}'
        result = transpile(code)
        assert '{' in result
        assert 'for' in result

    def test_set_comp_with_filter(self):
        code = 'punya angka = [1, 2, 3, 4, 5, 6]\npunya genap = {x untuk x dalam angka kalau x % 2 == 0}'
        result = transpile(code)
        assert 'if' in result

    def test_set_comp_execution(self):
        code = '''punya angka = [1, 2, 2, 3, 3, 3]
punya unik = {x untuk x dalam angka}
tampilin teks(panjang(unik))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_set_comp_values(self):
        code = '''punya angka = [1, 2, 2, 3, 3, 3]
punya unik = {x untuk x dalam angka}'''
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("unik") == {1, 2, 3}


# =============================================================================
# Do-While Loop
# =============================================================================

class TestDoWhileLoop:
    """Test do-while loop: ulang: ... kalau condition."""

    def test_basic_do_while(self):
        code = '''punya i = 0
ulang:
    i += 1
kalau i < 5'''
        result = transpile(code)
        assert 'while True:' in result
        assert 'if not' in result
        assert 'break' in result

    def test_do_while_execution(self):
        code = '''punya i = 0
ulang:
    i += 1
kalau i < 5
tampilin teks(i)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_do_while_value(self):
        code = '''punya i = 0
ulang:
    i += 1
kalau i < 5'''
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("i") == 5

    def test_do_while_always_true(self):
        code = '''punya i = 0
ulang:
    i += 1
    kalo i >= 10:
        stop
kalau bener'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Import From
# =============================================================================

class TestImportFrom:
    """Test import from: pake name dari package."""

    def test_basic_from_import(self):
        code = 'pake path dari pathlib'
        result = transpile(code)
        assert 'from pathlib import path' in result

    def test_from_import_multiple(self):
        code = 'pake Path, PurePath dari pathlib'
        result = transpile(code)
        assert 'from pathlib import Path, PurePath' in result

    def test_from_import_execution(self):
        code = '''pake Path dari pathlib
punya p = Path(".")
tampilin teks(p)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_from_import_nested(self):
        code = 'pake datetime dari datetime'
        result = transpile(code)
        assert 'from datetime import datetime' in result


# =============================================================================
# Slice Notation
# =============================================================================

class TestSliceNotation:
    """Test slice notation: data[1:5], data[::2]."""

    def test_basic_slice(self):
        code = 'punya data = [1, 2, 3, 4, 5]\npunya sliced = data[1:4]'
        result = transpile(code)
        assert '[1:4]' in result

    def test_slice_from_start(self):
        code = 'punya data = [1, 2, 3, 4, 5]\npunya sliced = data[:3]'
        result = transpile(code)
        assert '[:3]' in result

    def test_slice_to_end(self):
        code = 'punya data = [1, 2, 3, 4, 5]\npunya sliced = data[2:]'
        result = transpile(code)
        assert '[2:]' in result

    def test_slice_with_step(self):
        code = 'punya data = [1, 2, 3, 4, 5]\npunya sliced = data[::2]'
        result = transpile(code)
        assert '[::2]' in result

    def test_slice_full(self):
        code = 'punya data = [1, 2, 3, 4, 5]\npunya sliced = data[1:4:2]'
        result = transpile(code)
        assert '[1:4:2]' in result

    def test_slice_execution(self):
        code = '''punya data = [1, 2, 3, 4, 5]
punya sliced = data[1:4]
tampilin teks(panjang(sliced))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_slice_values(self):
        code = '''punya data = [1, 2, 3, 4, 5]
punya sliced = data[1:4]'''
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("sliced") == [2, 3, 4]

    def test_slice_step_values(self):
        code = '''punya data = [1, 2, 3, 4, 5]
punya sliced = data[::2]'''
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("sliced") == [1, 3, 5]

    def test_string_slice(self):
        code = '''punya teks = "Hello, World!"
punya sliced = teks[0:5]'''
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("sliced") == "Hello"


# =============================================================================
# Global/Nonlocal
# =============================================================================

class TestGlobalNonlocal:
    """Test global/nonlocal statements."""

    def test_global_basic(self):
        code = '''punya x = 10
aksi ubah():
    global x
    x = 20
ubah()
tampilin teks(x)'''
        result = transpile(code)
        assert 'global x' in result

    def test_global_execution(self):
        code = '''punya x = 10
aksi ubah():
    global x
    x = 20
ubah()
tampilin teks(x)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_global_value(self):
        code = '''punya x = 10
aksi ubah():
    global x
    x = 20
ubah()'''
        result = transpile(code)
        g: dict = {"__name__": "__main__"}
        exec(result, g)
        assert g.get("x") == 20

    def test_nonlocal_basic(self):
        code = '''aksi outer():
    punya x = 10
    aksi inner():
        nonlokal x
        x = 20
    inner()
    balikin x
tampilin teks(outer())'''
        result = transpile(code)
        assert 'nonlocal x' in result

    def test_nonlocal_execution(self):
        code = '''aksi outer():
    punya x = 10
    aksi inner():
        nonlokal x
        x = 20
    inner()
    balikin x
tampilin teks(outer())'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_multiple_global(self):
        code = '''punya a = 1
punya b = 2
aksi ubah():
    global a, b
    a = 10
    b = 20
ubah()'''
        result = transpile(code)
        assert 'global a, b' in result

    def test_multiple_global_execution(self):
        code = '''punya a = 1
punya b = 2
aksi ubah():
    global a, b
    a = 10
    b = 20
ubah()
tampilin teks(a + b)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Integration Tests
# =============================================================================

class TestV3_1Integration:
    """Test integrasi fitur V3.0.0."""

    def test_raise_with_try_catch(self):
        code = '''aksi bagi(a, b):
    kalo b == 0:
        lempar ValueError("bagi dengan nol!")
    balikin a / b

coba:
    punya hasil = bagi(10, 0)
tangkap e:
    tampilin teks(e)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_dict_comp_with_slice(self):
        code = '''punya data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
punya genap = {x untuk x dalam data kalau x % 2 == 0}
punya sliced = data[2:8]
tampilin teks(panjang(genap))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_do_while_with_slice(self):
        code = '''punya data = [1, 2, 3, 4, 5]
punya i = 0
ulang:
    tampilin teks(data[i])
    i += 1
kalau i < panjang(data)'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_program_with_all_v3_1_features(self):
        code = '''// Program dengan semua fitur V3.0.0

// Import from
pake Path dari pathlib

// Slice notation
punya data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
punya first_five = data[:5]
punya every_other = data[::2]

// Dict comprehension
punya squared = {x: x * x untuk x dalam range(1, 6)}

// Set comprehension
punya unik = {x untuk x dalam data kalau x > 5}

// Do-while loop
punya counter = 0
ulang:
    counter += 1
kalau counter < 5

// Raise exception
coba:
    lempar ValueError("test error")
tangkap e:
    tampilin "Error caught"

// Global
punya global_var = 100
aksi ubah_global():
    global global_var
    global_var = 200
ubah_global()

tampilin "Semua fitur V3.0.0 berhasil!"'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_lambda_with_slice(self):
        code = '''punya ambil_slice = aksi(data, start, end): balikin data[start:end]
punya hasil = ambil_slice([1, 2, 3, 4, 5], 1, 4)
tampilin teks(panjang(hasil))'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_match_with_comprehension(self):
        code = '''punya angka = [1, 2, 3, 4, 5]
punya genap = [x untuk x dalam angka kalo x % 2 == 0]
cocokkan panjang(genap):
    2: tampilin "dua genap"
    _: tampilin "lainnya"'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True
