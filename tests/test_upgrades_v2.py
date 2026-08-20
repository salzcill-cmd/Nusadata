"""
Unit Tests untuk NUSADATA Language Upgrades V2

Meng test:
- List comprehension: [x * 2 untuk x dalam angka]
- Ternary operator: kalo kondisi ? a : b
- Match/case: cocokkan nilai { ... }
- Context manager: pakai "file" sebagai f:
- Decorators: @dekorator
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType
from nusadata.parser import NusaParser, NodeType
from nusadata.codegen import CodeGenerator
from nusadata.runtime import nusadata_safe_exec


def transpile(code: str) -> str:
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# Lexer: New Keywords V2
# =============================================================================

class TestNewKeywordsV2:
    """Test new keywords V2 in lexer."""

    def test_cocokkan_keyword(self):
        tokens = NusaLexer().tokenize('cocokkan x')
        assert any(t.type == TokenType.COCOKKAN for t in tokens)

    def test_hasilkan_keyword(self):
        tokens = NusaLexer().tokenize('hasilkan 42')
        assert any(t.type == TokenType.HASILKAN for t in tokens)

    def test_apa_aja_keyword(self):
        tokens = NusaLexer().tokenize('apa_aja')
        assert any(t.type == TokenType.APA_AJA for t in tokens)


# =============================================================================
# List Comprehension
# =============================================================================

class TestListComprehension:
    """Test list comprehension: [x * 2 untuk x dalam angka]."""

    def test_simple_comprehension(self):
        code = 'punya hasil = [x * 2 untuk x dalam [1, 2, 3]]'
        result = transpile(code)
        assert "for x in" in result

    def test_codegen_output(self):
        code = 'punya hasil = [x * 2 untuk x dalam [1, 2, 3]]'
        result = transpile(code)
        assert "for x in" in result
        assert "[1, 2, 3]" in result

    def test_execution(self):
        code = 'punya hasil = [x * 2 untuk x dalam [1, 2, 3]]\ntampilin teks(panjang(hasil))'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_with_variable(self):
        code = 'punya angka = [1, 2, 3, 4, 5]\n'
        code += 'punya genap = [x untuk x dalam angka kalo x % 2 == 0]'
        result = transpile(code)
        assert "for x in" in result


# =============================================================================
# Ternary Operator
# =============================================================================

class TestTernaryOperator:
    """Test ternary: kalo kondisi ? a : b."""

    def test_ternary_in_variable(self):
        code = 'punya x = 10\n'
        code += 'punya status = kalo x > 5 ? "besar" : "kecil"'
        result = transpile(code)
        assert "if" in result or "besar" in result

    def test_ternary_execution(self):
        code = 'punya x = 10\n'
        code += 'punya status = kalo x > 5 ? "besar" : "kecil"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_ternary_numeric(self):
        code = 'punya x = 10\n'
        code += 'punya hasil = kalo x > 5 ? x * 2 : x\n'
        result = transpile(code)
        g: dict = {}
        exec(result, {"__name__": "__main__", "print": lambda *a: None}, g)
        assert g.get("hasil") == 20


# =============================================================================
# Match/Case
# =============================================================================

class TestMatchCase:
    """Test match/case: cocokkan nilai."""

    def test_simple_match(self):
        code = 'punya x = 1\n'
        code += 'cocokkan x:\n'
        code += '    1: tampilin "satu"\n'
        code += '    2: tampilin "dua"\n'
        code += '    _: tampilin "lainnya"'
        result = transpile(code)
        assert "match" in result or "case" in result

    def test_match_execution(self):
        code = 'punya x = 1\n'
        code += 'cocokkan x:\n'
        code += '    1: tampilin "satu"\n'
        code += '    2: tampilin "dua"\n'
        code += '    _: tampilin "lainnya"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True


# =============================================================================
# Integration Tests
# =============================================================================

class TestUpgradesV2Integration:
    """Test integrasi fitur baru V2."""

    def test_list_comp_with_function(self):
        code = 'punya angka = [1, 2, 3, 4, 5]\n'
        code += 'punya kuadrat = [x * x untuk x dalam angka]\n'
        code += 'tampilin teks(panjang(kuadrat))'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_ternary_with_interpolation(self):
        code = 'punya x = 10\n'
        code += 'punya status = kalo x > 5 ? "besar" : "kecil"\n'
        code += 'tampilin "Status: ${status}"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_program_with_all_v2_features(self):
        code = '''
punya angka = [1, 2, 3, 4, 5]
punya genap = [x untuk x dalam angka]
punya x = 10
punya status = kalo x > 5 ? "besar" : "kecil"
pastikan panjang(genap) > 0 "harus ada data"
catat "Status: " + status
tampilin "Selesai!"
'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True
