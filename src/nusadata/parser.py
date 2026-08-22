"""
NUSADATA Parser — AST Generator

Modul ini bertanggung jawab untuk mengubah aliran token menjadi
Abstract Syntax Tree (AST) berdasarkan grammar formal EBNF.

Grammar Formal (EBNF) dari PRD #6:
    program         = { statement }
    statement       = variable_declaration | function_declaration | class_declaration
                    | condition_statement | loop_statement | function_call
                    | return_statement | assignment | data_import
                    | data_operation | visualization | try_statement
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any

from nusadata.lexer import Token, TokenType


# =============================================================================
# AST Node Types
# =============================================================================

class NodeType(Enum):
    """Tipe node dalam AST."""

    PROGRAM = auto()
    # Statements
    VARIABLE_DECL = auto()
    CONSTANT_DECL = auto()
    ASSIGNMENT = auto()
    FUNCTION_DECL = auto()
    CLASS_DECL = auto()
    RETURN_STMT = auto()
    EXPRESSION_STMT = auto()
    # Control Flow
    IF_STMT = auto()
    ELIF_CLAUSE = auto()
    ELSE_CLAUSE = auto()
    FOR_LOOP = auto()
    WHILE_LOOP = auto()
    FOREACH_LOOP = auto()
    BREAK_STMT = auto()
    CONTINUE_STMT = auto()
    # Expressions
    BINARY_EXPR = auto()
    UNARY_EXPR = auto()
    LITERAL = auto()
    IDENTIFIER = auto()
    FUNCTION_CALL = auto()
    METHOD_CALL = auto()
    ATTRIBUTE_ACCESS = auto()
    INDEX_ACCESS = auto()
    # Data
    DATA_IMPORT = auto()
    DATA_EXPORT = auto()
    VISUALIZATION = auto()
    DATABASE_CONNECT = auto()
    DATABASE_QUERY = auto()
    DATABASE_DISCONNECT = auto()
    # API / Web
    API_FETCH = auto()
    API_SEND = auto()
    WEB_SCRAPE = auto()
    # Error Handling
    TRY_STMT = auto()
    # Literals
    LIST_LITERAL = auto()
    DICT_LITERAL = auto()
    TUPLE_LITERAL = auto()
    LIST_COMP = auto()
    TERNARY = auto()
    MATCH_CASE = auto()
    # Module
    IMPORT_MODULE = auto()
    IMPORT_PYTHON = auto()
    # Misc
    BLOCK = auto()
    DECORATOR = auto()
    CONTEXT_MANAGER = auto()
    YIELD_STMT = auto()
    ENUM_DECL = auto()
    TUPLE_UNPACK = auto()
    RAISE_STMT = auto()
    DICT_COMP = auto()
    SET_COMP = auto()
    DO_WHILE_LOOP = auto()
    GLOBAL_STMT = auto()
    NONLOCAL_STMT = auto()
    SLICE = auto()
    # V4.0.0
    SLEEP_STMT = auto()       # tunggu N
    EXIT_STMT = auto()        # keluar
    SWAP_STMT = auto()        # tukar a dan b
    REPEAT_N_LOOP = auto()    # ulang N kali:
    ALIAS_STMT = auto()       # cetak/hapus/simp alias
    CHECK_TYPE = auto()       # cek tipe expr
    NUKE_LITERAL = auto()     # terbilang/rupiah/tanggal/hari/bulan/waktu/sapaan/acak/provinsi
    STR_JOIN = auto()         # gabung_teks
    STR_SPLIT = auto()        # pisah_teks

    # V5.0.0
    JIKA_MAKA = auto()        # jika expr maka stmt
    TIDAK_EXPR = auto()       # tidak expr (natural not)
    STRING_OP = auto()        # string operations
    NUKE_DATA = auto()        # hari_libur/provinsi_detail/format_indo/etc
    # V6.0.0
    END_STMT = auto()         # selesai — end program
    BEGIN_STMT = auto()       # mulai — begin section
    INPUT_STMT = auto()       # masukan — user input
    ASSERT_STMT = auto()      # apa_benar — assert/validate
    NUKE_MATH = auto()        # pangkat/akar/modulo/etc
    NUKE_LIST_OP = auto()     # urutkan/acak_acakan/hapus_duplikat/etc
    NUKE_STR_OP2 = auto()     # potongan/ganti_semua/mulai_dengan/akhiri_dengan
    # V7.0.0
    PIPE_EXPR = auto()        # expr |> func(args) — pipe operator
    FOR_RANGE = auto()        # untuk i dari start sampai end: — for range
    GUARD_STMT = auto()       # kalau tidak kondisi lanjutkan — guard clause
    COMPACT_IF = auto()       # kalau x > 0: tampilin x — compact if
    NUKE_DATA_V7 = auto()     # mata_uang/pahlawan/tokoh_bangsa/etc
    NUKE_MATH_V7 = auto()     # logaritma/sin/cos/tan/tak_hingga
    FILE_OP = auto()          # baca_file/tulis_file
    REGEX_OP = auto()         # cocok_reguler/cari_reguler
    TIDAK_KEYWORD = auto()    # tidak as keyword (not)
    # V9.0.0
    SET_LITERAL = auto()      # {a, b, c}
    OPTIONAL_CHAIN = auto()   # obj?.attr
    NULL_COALESCE = auto()    # x ?? default
    ARROW_FUNC_EXPR = auto()  # (x) => x * 2
    SPREAD_EXPR = auto()      # ...args
    TERNARY_EXPR = auto()     # x ? a : b (improved ternary)
    YIELD_FROM_STMT = auto()  # hasilkan_dari iterable
    GUARD_PATTERN = auto()    # jika_pola condition : body (in match)
    CATCH_ALL = auto()        # tangkap_semua : body
    NAMED_CATCH = auto()      # tangkap error_name jika kondisi : body


@dataclass
class ASTNode:
    """Base class untuk semua node dalam AST."""

    type: NodeType
    line: int = 0
    column: int = 0
    children: list[ASTNode] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)

    def add_child(self, node: ASTNode) -> ASTNode:
        self.children.append(node)
        return self

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {"type": self.type.name, "line": self.line}
        if self.data:
            result["data"] = {k: v for k, v in self.data.items()}
        if self.children:
            result["children"] = [c.to_dict() for c in self.children]
        return result


# =============================================================================
# Parse Error
# =============================================================================

class ParseError(Exception):
    """Error yang terjadi saat parsing."""

    def __init__(self, message: str, token: Token | None = None) -> None:
        self.token = token
        if token:
            super().__init__(message)
        else:
            super().__init__(message)

    def friendly_message(self) -> str:
        if self.token:
            return (
                f"┌─────────────────────────────────────────────────────┐\n"
                f"│  ❌  Parse Error di baris {self.token.line}, kolom {self.token.column}\n"
                f"│                                                     │\n"
                f"│  {self.args[0]}\n"
                f"│                                                     │\n"
                f"│  Token: {self.token.type.name} = {self.token.value!r}\n"
                f"│  💡 Cek syntax kamu ya! 😊                           │\n"
                f"└─────────────────────────────────────────────────────┘"
            )
        return f"Parse error: {self.args[0]}"


# =============================================================================
# Parser
# =============================================================================

class NusaParser:
    """
    Parser untuk bahasa NUSADATA.

    Mengubah aliran token menjadi AST berdasarkan grammar EBNF.
    Menggunakan recursive descent parsing.

    Contoh penggunaan:
        from nusadata.lexer import NusaLexer
        from nusadata.parser import NusaParser

        lexer = NusaLexer()
        tokens = lexer.tokenize('punya nama = "Budi"')

        parser = NusaParser()
        ast = parser.parse(tokens)
    """

    def __init__(self) -> None:
        self.tokens: list[Token] = []
        self.pos: int = 0
        self.current: Token | None = None
        self._declared_vars: set[str] = set()  # Track declared variable names

    def _declare_var(self, name: str) -> None:
        """Register a variable as declared in the current scope."""
        self._declared_vars.add(name)

    def parse(self, tokens: list[Token]) -> ASTNode:
        """
        Parse list token menjadi AST root node.

        Args:
            tokens: List token dari lexer

        Returns:
            Root ASTNode (PROGRAM node)

        Raises:
            ParseError: Jika ada error syntax
        """
        self.tokens = list(tokens)
        self.pos = 0
        self.current = self.tokens[0] if self.tokens else None

        return self._program()

    # =========================================================================
    # Token Navigation
    # =========================================================================

    def _advance(self) -> Token:
        """Advance to next token and return the previous one."""
        token = self.current
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current = self.tokens[self.pos]
        else:
            self.current = None
        return token  # type: ignore

    def _peek(self, offset: int = 1) -> Token | None:
        """Look ahead by offset tokens."""
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return None

    def _expect(self, token_type: TokenType) -> Token:
        """Expect a specific token type, raise error if not found."""
        if self.current is None or self.current.type != token_type:
            expected = token_type.name
            got = self.current.type.name if self.current else "EOF"
            raise ParseError(
                f"Diharapkan {expected}, tetapi dapat {got}",
                self.current,
            )
        return self._advance()

    # Built-in keywords that can also be used as variable/function names
    _USABLE_AS_IDENT = frozenset({
        TokenType.KONVERT_ANGKA, TokenType.KONVERT_TEKS, TokenType.KONVERT_DESIMAL,
        TokenType.KONVERT_BENER_DARI, TokenType.KONVERT_DAFTAR,
        TokenType.PANJANG, TokenType.SEKARANG, TokenType.FORMAT_RUPIAH,
        TokenType.UNTUK, TokenType.PASTIKAN, TokenType.CATAT,
        TokenType.JENIS, TokenType.SECARA,
    })

    # V5 keywords that can also be used as function/variable names
    _KEYWORDS_AS_IDENT = frozenset({
        TokenType.UBAH, TokenType.GABUNG, TokenType.BALIK,
        TokenType.POTONG, TokenType.HITUNG, TokenType.PENCARIAN,
        TokenType.MENGANDUNG, TokenType.DIMULAI, TokenType.DIAKHIRI,
        TokenType.KECILKAN, TokenType.BESARKAN,
        TokenType.HARI_LIBUR, TokenType.PROVINSI_DETAIL,
        TokenType.FORMAT_INDO, TokenType.BULAN_INDO, TokenType.HARI_INDO,
        TokenType.ANGKA_ROMAWI, TokenType.TIDAK, TokenType.SELAMA,
        TokenType.JIKA, TokenType.MAKA,
        TokenType.PULAU, TokenType.SUKU, TokenType.BAHASA_DAERAH,
        TokenType.MAKANAN_KHAS, TokenType.SENJATA, TokenType.TARIAN,
        TokenType.BUDAYA, TokenType.LAGU_DAERAH,
        TokenType.PANGKAT, TokenType.AKAR, TokenType.MODULO_KW,
        TokenType.MUTLAK, TokenType.BULATKAN, TokenType.MAKSIMUM, TokenType.MINIMUM,
        TokenType.URUTKAN, TokenType.ACAK_ACAKAN, TokenType.HAPUS_DUPLIKAT,
        TokenType.GABUNGKAN, TokenType.SISIPKAN, TokenType.HITUNG_ELEMEN,
        TokenType.POTONGAN, TokenType.GANTI_SEMUA, TokenType.MULAI_DENGAN, TokenType.AKHIRI_DENGAN,
        # V8/V8.5 keywords usable as identifiers
        TokenType.GUNUNG, TokenType.SUNGAI, TokenType.DANAU, TokenType.PANTAI,
        TokenType.TAMAN_NASIONAL, TokenType.KERAJAAN, TokenType.PENEMUAN,
        TokenType.UNIVERSITAS, TokenType.LIGA, TokenType.MASKAPAI, TokenType.EKSPOR,
        TokenType.FLORA, TokenType.FAUNA,
        TokenType.KOTA_BESAR, TokenType.ALAT_MUSIK, TokenType.KAIN_TRADISIONAL,
        TokenType.UPACARA_ADAT, TokenType.TOKOH_PEWAYANGAN, TokenType.CANDI, TokenType.ARSITEKTUR,
        TokenType.TUMBUHAN_OBAT, TokenType.BUNGA, TokenType.BUAH, TokenType.SAYUR,
        TokenType.IKAN, TokenType.BURUNG, TokenType.REPTIL, TokenType.SERANGGA,
        TokenType.STARTUP, TokenType.BUMN, TokenType.MEREK,
        TokenType.FILM, TokenType.LAGU_NASIONAL, TokenType.PUISI, TokenType.SASTRA,
        TokenType.SENI_RUPA, TokenType.MUSIK_INDO,
        TokenType.ATLET, TokenType.MEDALI,
        TokenType.RESEP, TokenType.BUMBU, TokenType.MINUMAN, TokenType.JAJANAN,
        # V9 keywords usable as identifiers
        TokenType.GABUNG_SET, TokenType.IRIS_SET, TokenType.SELISIH_SET,
        TokenType.BUAT_SET, TokenType.PILIH, TokenType.KURANGI,
        TokenType.ISI_ULANG, TokenType.SALIN, TokenType.MUAT_ULANG,
        TokenType.BERSIHKAN, TokenType.TAMBAH_KE, TokenType.HAPUS_DARI,
        TokenType.CARI_INDEKS, TokenType.BALIKKAN, TokenType.GANDAKAN,
        TokenType.ISI_DAERAH, TokenType.JUMLAH_KAN, TokenType.RATA_KAN,
        TokenType.MAKS_KAN, TokenType.MIN_KAN, TokenType.ADA_SEMUA,
        TokenType.ADA_SALAH, TokenType.PETA_DARI, TokenType.KUNCIDARI,
        TokenType.NILAI_DARI, TokenType.PASANGAN,
        TokenType.GANTI_TEKS, TokenType.POTONG_TEKS, TokenType.PANJANG_TEKS,
        TokenType.HURUF_BESAR, TokenType.HURUF_KECIL, TokenType.TRIM_TEKS,
        # V9 advanced keywords usable as identifiers
        TokenType.DEKORATOR, TokenType.SETELAH_DEKO, TokenType.HASILKAN_DARI,
        TokenType.TANGKAP_KETIKA, TokenType.TANGKAP_SEMUANYA,
        TokenType.SEBAGAI_KUNCI, TokenType.SEBAGAI_NILAI,
        TokenType.JIKA_POLA, TokenType.COCOK_DENGAN, TokenType.HAPUS_POLA,
        TokenType.ASYNC, TokenType.TUNGGU_ASYNC,
    })

    def _expect_name(self) -> Token:
        """Expect an identifier OR a built-in keyword that can double as a name."""
        if self.current and (
            self.current.type == TokenType.IDENTIFIER
            or self.current.type in self._USABLE_AS_IDENT
            or self.current.type in self._KEYWORDS_AS_IDENT
        ):
            return self._advance()
        expected = "IDENTIFIER"
        got = self.current.type.name if self.current else "EOF"
        raise ParseError(
            f"Diharapkan nama, tetapi dapat {got}",
            self.current,
        )

    def _match(self, *types: TokenType) -> Token | None:
        """Match token type, advance if found, return None otherwise."""
        if self.current and self.current.type in types:
            return self._advance()
        return None

    def _skip_newlines(self) -> None:
        """Skip all NEWLINE tokens."""
        while self.current and self.current.type == TokenType.NEWLINE:
            self._advance()

    def _at_end(self) -> bool:
        """Check if at end of token stream."""
        return self.current is None or self.current.type == TokenType.EOF

    def _is_keyword(self, *types: TokenType) -> bool:
        """Check if current token is one of the given types."""
        return self.current is not None and self.current.type in types

    # =========================================================================
    # Grammar Rules — Top Level
    # =========================================================================

    def _program(self) -> ASTNode:
        """program = { statement }"""
        stmts: list[ASTNode] = []
        self._skip_newlines()
        while not self._at_end():
            stmt = self._statement()
            if stmt is not None:
                stmts.append(stmt)
            self._skip_newlines()

        return ASTNode(type=NodeType.PROGRAM, children=stmts)

    def _decorators(self) -> list[ASTNode]:
        """Parse one or more @decorators."""
        decorators: list[ASTNode] = []
        while self.current and self.current.type == TokenType.AT:
            self._advance()  # consume '@'
            expr = self._expression()
            decorators.append(expr)
            self._skip_newlines()  # skip newlines between decorators
        return decorators

    def _statement(self) -> ASTNode | None:
        """Dispatch to specific statement parser."""
        if self.current is None:
            return None

        tt = self.current.type

        # Decorators: @dekorator before function/class
        if tt == TokenType.AT:
            decorators = self._decorators()
            self._skip_newlines()
            # Next must be aksi or bentuk or jenis
            if self.current and self.current.type == TokenType.AKSI:
                node = self._function_declaration()
                node.data["decorators"] = decorators
                return node
            if self.current and self.current.type == TokenType.BENTUK:
                node = self._class_declaration()
                node.data["decorators"] = decorators
                return node
            if self.current and self.current.type == TokenType.JENIS:
                node = self._enum_declaration()
                node.data["decorators"] = decorators
                return node
            raise ParseError("Diharapkan aksi, bentuk, atau jenis setelah dekorator", self.current)

        # Variable declaration: punya name = expr
        if tt == TokenType.PUNYA:
            return self._variable_declaration()

        # Constant: konstanta NAME = expr
        if tt == TokenType.KONSTANTA:
            return self._constant_declaration()

        # Function: aksi name(params): body
        if tt == TokenType.AKSI:
            return self._function_declaration()
        # Async function: async aksi name(params): body
        if tt == TokenType.ASYNC:
            peek1 = self._peek()
            if peek1 and peek1.type == TokenType.AKSI:
                return self._async_function_declaration()

        # Class: bentuk Name [dari Parent]: body
        if tt == TokenType.BENTUK:
            return self._class_declaration()

        # Match/case: cocokkan expr: cases
        if tt == TokenType.COCOKKAN:
            return self._match_statement()

        # If: kalo expr: body
        # But first check for V7 guard: kalo tidak expr lanjutkan
        if tt == TokenType.KALO:
            peek1 = self._peek()
            if peek1 and peek1.type == TokenType.TIDAK:
                peek2 = self._peek(2)
                if peek2 and peek2.type == TokenType.LANJUT:
                    return self._guard_statement()
            return self._if_statement()

        # Loop: ulang ... | setiap ...
        if tt == TokenType.ULANG:
            # V4: Check for 'ulang N kali:' pattern first
            peek1 = self._peek()
            if peek1 and peek1.type in (TokenType.INTEGER, TokenType.IDENTIFIER):
                peek2 = self._peek(2)
                if peek2 and peek2.type == TokenType.KALI:
                    return self._repeat_n_loop()
            return self._loop_statement()
        if tt == TokenType.SETIAP:
            return self._foreach_statement()

        # Return: balikin expr
        if tt == TokenType.BALIKIN:
            return self._return_statement()

        # Try-catch: coba: ...
        if tt == TokenType.COBA:
            return self._try_statement()

        # Import: pake ... | pake_python ...
        if tt == TokenType.PAKE:
            return self._import_statement()
        if tt == TokenType.PAKE_PYTHON:
            return self._import_python_statement()

        # Break/Continue
        if tt == TokenType.STOP:
            self._advance()
            return ASTNode(type=NodeType.BREAK_STMT, line=self.current.line if self.current else 0)
        if tt == TokenType.LANJUT:
            self._advance()
            return ASTNode(type=NodeType.CONTINUE_STMT, line=self.current.line if self.current else 0)

        # Data import: masukin name dari source
        if tt == TokenType.MASUKIN:
            return self._data_import_statement()

        # Data export: keluarin data ke ...
        if tt == TokenType.KELUARIN:
            return self._data_export_statement()

        # Visualization: gambarrin data ...
        if tt == TokenType.GAMBARRIN:
            return self._visualization_statement()

        # Print: tampilin expr
        if tt == TokenType.TAMPILIN:
            return self._print_statement()

        # Database: sambung / tanya / putus
        if tt == TokenType.SAMBUNG:
            return self._database_connect_statement()
        if tt == TokenType.TANYA:
            return self._database_query_statement()
        if tt == TokenType.PUTUS:
            self._advance()
            return ASTNode(type=NodeType.DATABASE_DISCONNECT, line=self.current.line if self.current else 0)

        # API: ambil / kirim
        if tt == TokenType.AMBIL:
            return self._api_fetch_statement()
        if tt == TokenType.KIRIM:
            return self._api_send_statement()

        # Assert: pastikan expr "message"
        if tt == TokenType.PASTIKAN:
            return self._assert_statement()

        # Logging: catat expr
        if tt == TokenType.CATAT:
            return self._log_statement()

        # Yield: hasilkan expr
        if tt == TokenType.HASILKAN:
            return self._yield_statement()

        # Yield from: hasilkan_dari iterable
        if tt == TokenType.HASILKAN_DARI:
            return self._yield_from_statement()

        # Context manager: pakai expr sebagai var: body
        if tt == TokenType.PAKAI_CTX:
            return self._context_manager_statement()

        # Enum: jenis MyEnum: ...
        if tt == TokenType.JENIS:
            return self._enum_declaration()

        # Raise: lempar expr [dari cause]
        if tt == TokenType.LEMPAR:
            return self._raise_statement()

        # Global: global variabel
        if tt == TokenType.GLOBAL:
            return self._global_statement()

        # Nonlocal: nonlokal variabel
        if tt == TokenType.NONLOKAL:
            return self._nonlocal_statement()

        # === V4.0.0 Features ===

        # Sleep: tunggu N
        if tt == TokenType.TUNGGU:
            return self._sleep_statement()

        # Exit: keluar
        if tt == TokenType.KELUAR:
            return self._exit_statement()

        # Swap: tukar a dan b
        if tt == TokenType.TUKAR:
            return self._swap_statement()

        # Cek type: cek tipe expr
        if tt == TokenType.CEK:
            return self._check_type_statement()

        # Repeat N: ulang N kali: (special case of ulang)
        if tt == TokenType.ULANG:
            # Check if this is 'ulang N kali:' pattern
            if self._peek() and self._peek().type == TokenType.INTEGER:
                peek2 = self._peek(2)
                if peek2 and peek2.type == TokenType.KALI:
                    return self._repeat_n_loop()
            return self._loop_statement()

        # Nusantara builtins as statements: cetak/hapus/simp
        if tt == TokenType.CETAK:
            return self._print_statement()
        if tt == TokenType.HAPUS:
            return self._delete_statement()
        if tt == TokenType.SIMPAN:
            return self._save_statement()

        # === V5.0.0 Features ===

        # Jika...maka (natural if-then)
        if tt == TokenType.JIKA:
            return self._jika_maka_statement()

        # Selama (natural while)
        if tt == TokenType.SELAMA:
            return self._selama_statement()

        # Nusantara data builtins
        if tt == TokenType.HARI_LIBUR:
            return self._nusantara_data_statement()
        if tt == TokenType.PROVINSI_DETAIL:
            return self._nusantara_data_statement()

        # === V6.0.0 Features ===

        # Selesai (end program)
        if tt == TokenType.SELESAI:
            self._advance()
            return ASTNode(type=NodeType.END_STMT, line=self.current.line if self.current else 0)

        # Mulai (begin section)
        if tt == TokenType.MULAI:
            self._advance()
            return ASTNode(type=NodeType.BEGIN_STMT, line=self.current.line if self.current else 0)

        # Masukan (user input)
        if tt == TokenType.MASUKAN:
            return self._input_statement()

        # Apa benar (assert/validate)
        if tt == TokenType.APA_BENAR:
            return self._assert_v6_statement()

        # === V7.0.0 Features ===

        # For-range loop: untuk i dari start sampai end [step s]:
        if tt == TokenType.UNTUK:
            peek1 = self._peek()
            _all_usable = (TokenType.IDENTIFIER,) + tuple(self._USABLE_AS_IDENT) + tuple(self._KEYWORDS_AS_IDENT)
            if peek1 and peek1.type in _all_usable:
                peek2 = self._peek(2)
                if peek2 and peek2.type == TokenType.DARI:
                    return self._for_range_loop()

        # Guard clause with jika: jika tidak kondisi lanjutkan
        if tt == TokenType.JIKA:
            peek1 = self._peek()
            if peek1 and peek1.type == TokenType.TIDAK:
                peek2 = self._peek(2)
                if peek2 and peek2.type == TokenType.LANJUT:
                    return self._guard_statement()

        # File operations
        if tt == TokenType.BACA_FILE:
            return self._file_read_statement()
        if tt == TokenType.TULIS_FILE:
            return self._file_write_statement()

        # Nusantara V7 data as assignments (punya x = mata_uang)
        # These are handled in expression parser

        # Default: expression statement or assignment
        return self._expression_statement()

    # =========================================================================
    # Statement Parsers
    # =========================================================================

    def _variable_declaration(self) -> ASTNode:
        """punya name [= type] = expr
        punya (a, b) = (1, 2)  # tuple unpacking
        punya a, b = 1, 2      # multiple assignment
        """
        tok = self._expect(TokenType.PUNYA)

        # Check for tuple unpacking: punya (a, b) = expr
        if self.current and self.current.type == TokenType.LPAREN:
            self._advance()  # consume '('
            names: list[str] = []
            while self.current and self.current.type != TokenType.RPAREN:
                names.append(self._expect_name().value)
                if not self._match(TokenType.COMMA):
                    break
            self._expect(TokenType.RPAREN)
            self._expect(TokenType.ASSIGN)
            value = self._expression()
            # Track all declared variable names
            for n in names:
                self._declare_var(n)
            return ASTNode(
                type=NodeType.TUPLE_UNPACK,
                data={"names": names},
                line=tok.line,
                children=[value],
            )

        # Check for multiple assignment: punya a, b = expr
        name_tok = self._expect_name()
        names_list = [name_tok.value]
        while self._match(TokenType.COMMA):
            names_list.append(self._expect_name().value)

        if len(names_list) > 1:
            # Multiple assignment: punya a, b = 1, 2
            self._expect(TokenType.ASSIGN)
            # Parse comma-separated values as tuple
            values = [self._expression()]
            while self._match(TokenType.COMMA):
                if self.current and self.current.type in (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT):
                    break
                values.append(self._expression())
            if len(values) == 1:
                value = values[0]
            else:
                value = ASTNode(
                    type=NodeType.TUPLE_LITERAL,
                    children=values,
                    line=tok.line,
                )
            # Track all declared variable names
            for n in names_list:
                self._declare_var(n)
            return ASTNode(
                type=NodeType.TUPLE_UNPACK,
                data={"names": names_list},
                line=tok.line,
                children=[value],
            )

        # Single variable declaration: punya name [= type] = expr
        # Check for type annotation: punya name: tipe = expr
        type_annotation = None
        if self._match(TokenType.COLON):
            type_tok = self._type_token()
            type_annotation = type_tok.value

        self._expect(TokenType.ASSIGN)
        value = self._expression()

        # Track declared variable name
        self._declare_var(name_tok.value)

        node = ASTNode(
            type=NodeType.VARIABLE_DECL,
            data={"name": name_tok.value, "type_annotation": type_annotation},
            line=tok.line,
        )
        node.add_child(value)
        return node

    def _constant_declaration(self) -> ASTNode:
        """konstanta NAME = expr"""
        tok = self._expect(TokenType.KONSTANTA)
        name_tok = self._expect_name()
        self._expect(TokenType.ASSIGN)
        value = self._expression()

        node = ASTNode(
            type=NodeType.CONSTANT_DECL,
            data={"name": name_tok.value},
            line=tok.line,
        )
        node.add_child(value)
        return node

    def _function_declaration(self) -> ASTNode:
        """aksi name(params): body  OR  aksi name = aksi(params): expr (lambda)"""
        tok = self._expect(TokenType.AKSI)
        name_tok = self._expect_name()

        # Lambda: aksi name = aksi(params): expr
        if self._match(TokenType.ASSIGN):
            self._expect(TokenType.AKSI)
            params = self._parameter_list()
            self._expect(TokenType.COLON)
            body_expr = self._expression()
            return ASTNode(
                type=NodeType.FUNCTION_DECL,
                data={"name": name_tok.value, "params": params, "is_lambda": True},
                line=tok.line,
                children=[ASTNode(type=NodeType.RETURN_STMT, children=[body_expr])],
            )

        # Regular function
        params = self._parameter_list()
        self._expect(TokenType.COLON)
        body = self._block()

        return ASTNode(
            type=NodeType.FUNCTION_DECL,
            data={"name": name_tok.value, "params": params, "is_lambda": False},
            line=tok.line,
            children=body,
        )

    def _async_function_declaration(self) -> ASTNode:
        """async aksi name(params): body → async def name(params): body"""
        tok = self._expect(TokenType.ASYNC)
        self._expect(TokenType.AKSI)
        name_tok = self._expect_name()
        params = self._parameter_list()
        self._expect(TokenType.COLON)
        body = self._block()

        return ASTNode(
            type=NodeType.FUNCTION_DECL,
            data={"name": name_tok.value, "params": params, "is_lambda": False, "is_async": True},
            line=tok.line,
            children=body,
        )

    def _parameter_list(self) -> list[dict[str, Any]]:
        """(param1, param2 = default, ...)"""
        self._expect(TokenType.LPAREN)
        params: list[dict[str, Any]] = []

        if self.current and self.current.type != TokenType.RPAREN:
            while True:
                name = self._expect_name().value
                default = None
                if self._match(TokenType.ASSIGN):
                    default = self._expression()
                params.append({"name": name, "default": default})
                if not self._match(TokenType.COMMA):
                    break

        self._expect(TokenType.RPAREN)
        return params

    def _block(self) -> list[ASTNode]:
        """Parse indented block of statements."""
        stmts: list[ASTNode] = []
        self._skip_newlines()

        # Expect INDENT if present
        if self.current and self.current.type == TokenType.INDENT:
            self._advance()

        self._skip_newlines()

        # Tokens that end a block
        _BLOCK_ENDERS = {
            TokenType.DEDENT, TokenType.EOF, TokenType.NEWLINE,
            TokenType.KALO_GAK, TokenType.ATAU_KALO,
            TokenType.TANGKAP, TokenType.AKHIRNYA,
        }

        while self.current and self.current.type not in _BLOCK_ENDERS:
            stmt = self._statement()
            if stmt is not None:
                stmts.append(stmt)
            self._skip_newlines()

        # Consume DEDENT if present
        if self.current and self.current.type == TokenType.DEDENT:
            self._advance()

        return stmts

    def _class_field(self) -> ASTNode:
        """Parse class field: name [: type] [= default]"""
        name_tok = self._expect(TokenType.IDENTIFIER)
        type_annotation = None
        default = None

        if self._match(TokenType.COLON):
            # Type can be IDENTIFIER or built-in type keywords
            type_tok = self._type_token()
            type_annotation = type_tok.value

        if self._match(TokenType.ASSIGN):
            default = self._expression()

        node = ASTNode(
            type=NodeType.VARIABLE_DECL,
            data={"name": name_tok.value, "type_annotation": type_annotation, "is_field": True},
            line=name_tok.line,
        )
        if default:
            node.add_child(default)
        return node

    def _type_token(self) -> Token:
        """Parse a type token (identifier or built-in type keyword)."""
        if self.current and self.current.type in (
            TokenType.IDENTIFIER,
            TokenType.KONVERT_TEKS,   # teks
            TokenType.KONVERT_ANGKA,  # angka
            TokenType.KONVERT_DESIMAL, # desimal
            TokenType.KONVERT_DAFTAR, # daftar
        ):
            return self._advance()
        raise ParseError(
            f"Diharapkan nama tipe, tetapi dapat {self.current.type.name if self.current else 'EOF'}",
            self.current,
        )

    def _class_declaration(self) -> ASTNode:
        """bentuk Name [dari Parent]: body"""
        tok = self._expect(TokenType.BENTUK)
        name_tok = self._expect(TokenType.IDENTIFIER)

        parent = None
        if self._match(TokenType.DARI):
            parent = self._expect(TokenType.IDENTIFIER).value

        self._expect(TokenType.COLON)
        body = self._class_body()

        return ASTNode(
            type=NodeType.CLASS_DECL,
            data={"name": name_tok.value, "parent": parent},
            line=tok.line,
            children=body,
        )

    def _class_body(self) -> list[ASTNode]:
        """Parse class body with field declarations and methods."""
        stmts: list[ASTNode] = []
        self._skip_newlines()

        if self.current and self.current.type == TokenType.INDENT:
            self._advance()

        self._skip_newlines()
        while self.current and self.current.type not in (TokenType.DEDENT, TokenType.EOF):
            # Check for field declaration: name [: type] [= default]
            if (
                self.current
                and self.current.type == TokenType.IDENTIFIER
                and self._peek()
                and self._peek().type in (TokenType.COLON, TokenType.ASSIGN)
            ):
                stmts.append(self._class_field())
            else:
                stmt = self._statement()
                if stmt is not None:
                    stmts.append(stmt)
            self._skip_newlines()

        if self.current and self.current.type == TokenType.DEDENT:
            self._advance()

        return stmts

    def _match_statement(self) -> ASTNode:
        """Parse match/case: cocokkan expr: cases.

        Format:
            cocokkan x:
                1: tampilin "satu"
                2: tampilin "dua"
                _: tampilin "lainnya"

        With guards:
            cocokkan x:
                n kalo n > 0: tampilin "positif"
                n kalo n < 0: tampilin "negatif"
                _: tampilin "nol"

        With value binding:
            cocokkan x:
                (a, b): tampilin a + b
                _: tampilin "bukan tuple"
        """
        tok = self.current
        self._advance()  # consume 'cocokkan'
        subject = self._expression()
        self._expect(TokenType.COLON)
        self._skip_newlines()
        self._expect(TokenType.INDENT)
        cases: list[dict] = []
        while self.current and self.current.type not in (TokenType.DEDENT, TokenType.EOF):
            self._skip_newlines()
            if not self.current or self.current.type in (TokenType.DEDENT, TokenType.EOF):
                break
            # Parse case pattern (value or wildcard _)
            if self.current and self.current.type == TokenType.APA_AJA:
                case_val = ASTNode(type=NodeType.LITERAL, data={"value": "_", "type": "WILDCARD"}, line=self.current.line)
                self._advance()
            else:
                case_val = self._expression()
            # Check for guard: pattern kalo condition
            guard = None
            if self.current and self.current.type == TokenType.KALO:
                self._advance()  # consume 'kalo'
                guard = self._expression()
            self._expect(TokenType.COLON)
            self._skip_newlines()
            # Parse case body - a single statement on the next line (may be further indented)
            case_body = None
            if self.current and self.current.type == TokenType.INDENT:
                body_stmts = self._block()
                case_body = body_stmts[0] if len(body_stmts) == 1 else body_stmts
            elif self.current and self.current.type not in (TokenType.DEDENT, TokenType.EOF):
                case_body = self._statement()
            case_data = {"pattern": case_val, "body": case_body}
            if guard is not None:
                case_data["guard"] = guard
            cases.append(case_data)
        if self.current and self.current.type == TokenType.DEDENT:
            self._advance()
        return ASTNode(
            type=NodeType.MATCH_CASE,
            data={"cases": cases},
            children=[subject],
            line=tok.line,
        )

    def _if_statement(self) -> ASTNode:
        """kalo expr: body [atau_kalo expr: body ...] [kalo_gak: body]"""
        tok = self._expect(TokenType.KALO)
        condition = self._expression()
        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(type=NodeType.IF_STMT, line=tok.line)
        node.add_child(condition)
        node.children.extend(body)

        self._skip_newlines()

        # elif clauses
        while self.current and self.current.type == TokenType.ATAU_KALO:
            elif_tok = self._advance()
            elif_cond = self._expression()
            self._expect(TokenType.COLON)
            elif_body = self._block()
            elif_node = ASTNode(
                type=NodeType.ELIF_CLAUSE,
                line=elif_tok.line,
                children=[elif_cond] + elif_body,
            )
            node.add_child(elif_node)
            self._skip_newlines()

        # else clause
        if self.current and self.current.type == TokenType.KALO_GAK:
            else_tok = self._advance()
            self._expect(TokenType.COLON)
            else_body = self._block()
            else_node = ASTNode(
                type=NodeType.ELSE_CLAUSE,
                line=else_tok.line,
                children=else_body,
            )
            node.add_child(else_node)

        return node

    def _loop_statement(self) -> ASTNode:
        """ulang var dari start sampai end: body  OR  ulang condition: body  OR  ulang: body kalau condition"""
        tok = self._expect(TokenType.ULANG)

        # Do-while: ulang: ... kalau condition
        if self.current and self.current.type == TokenType.COLON:
            return self._do_while_loop(tok)

        # Check for for-loop pattern: identifier dari ...
        if self.current and self.current.type == TokenType.IDENTIFIER:
            if self._peek() and self._peek().type == TokenType.DARI:
                return self._for_loop()

        # While loop
        return self._while_loop()

    def _for_loop(self) -> ASTNode:
        """ulang var dari start sampai end [step expr]: body"""
        var_name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.DARI)
        start = self._expression()
        self._expect(TokenType.SAMPAI)
        end = self._expression()

        step = None
        if self.current and self.current.type == TokenType.STEP:
            self._advance()
            step = self._expression()

        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(
            type=NodeType.FOR_LOOP,
            data={"var_name": var_name},
            line=self.current.line if self.current else 0,
        )
        node.add_child(start)
        node.add_child(end)
        if step:
            node.add_child(step)
        node.children.extend(body)
        return node

    def _while_loop(self) -> ASTNode:
        """ulang condition: body"""
        condition = self._expression()
        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(type=NodeType.WHILE_LOOP, line=self.current.line if self.current else 0)
        node.add_child(condition)
        node.children.extend(body)
        return node

    def _do_while_loop(self, tok: Token) -> ASTNode:
        """ulang: body kalau condition"""
        self._expect(TokenType.COLON)
        # Parse body using standard block (INDENT/DEDENT)
        body = self._block()
        # After DEDENT, look for 'kalau' keyword
        self._skip_newlines()
        if self.current and self.current.type == TokenType.KALO:
            self._advance()  # consume 'kalau'
            condition = self._expression()
        else:
            # Default to True if no condition
            condition = ASTNode(type=NodeType.LITERAL, data={"value": True, "type": "BOOLEAN"}, line=tok.line)

        node = ASTNode(type=NodeType.DO_WHILE_LOOP, line=tok.line)
        node.add_child(condition)
        node.children.extend(body)
        return node

    def _foreach_statement(self) -> ASTNode:
        """setiap item dalam iterable: body"""
        self._expect(TokenType.SETIAP)
        var_name = self._expect_name().value
        self._expect(TokenType.DALAM)
        iterable = self._expression()
        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(
            type=NodeType.FOREACH_LOOP,
            data={"var_name": var_name},
            line=self.current.line if self.current else 0,
        )
        node.add_child(iterable)
        node.children.extend(body)
        return node

    def _return_statement(self) -> ASTNode:
        """balikin [expr]"""
        tok = self._expect(TokenType.BALIKIN)
        value = None
        if self.current and self.current.type not in (
            TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT,
        ):
            value = self._expression()

        node = ASTNode(type=NodeType.RETURN_STMT, line=tok.line)
        if value:
            node.add_child(value)
        return node

    def _try_statement(self) -> ASTNode:
        """coba: body [tangkap var: body] [tangkap_semua: body] [akhirnya: body]

        Supports multiple catch clauses:
            coba:
                proses_data()
            tangkap error_tipe:
                tampilin("Error tipe spesifik")
            tangkap_semua:
                tampilin("Error lainnya")
            akhirnya:
                bersihkan_sumber_daya()
        """
        tok = self._expect(TokenType.COBA)
        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(type=NodeType.TRY_STMT, line=tok.line)
        node.children = body

        self._skip_newlines()

        # Support multiple catch clauses
        while self.current and self.current.type in (TokenType.TANGKAP, TokenType.TANGKAP_SEMUANYA):
            if self.current.type == TokenType.TANGKAP_SEMUANYA:
                # Catch-all: tangkap_semua: body
                self._advance()  # consume 'tangkap_semua'
                self._expect(TokenType.COLON)
                catch_body = self._block()
                catch_node = ASTNode(
                    type=NodeType.ELIF_CLAUSE,  # reuse for catch
                    data={"catch_var": None, "is_catch_all": True},
                    children=catch_body,
                )
                node.add_child(catch_node)
            else:
                # Regular catch: tangkap var [jika kondisi]: body
                self._advance()  # consume 'tangkap'
                catch_var = None
                if self.current and self.current.type == TokenType.IDENTIFIER:
                    catch_var = self._advance().value
                # Optional condition: tangkap error jika iskoneksi
                catch_condition = None
                if self.current and self.current.type == TokenType.JIKA:
                    self._advance()  # consume 'jika'
                    catch_condition = self._expression()
                self._expect(TokenType.COLON)
                catch_body = self._block()
                catch_node = ASTNode(
                    type=NodeType.ELIF_CLAUSE,  # reuse for catch
                    data={"catch_var": catch_var, "catch_condition": catch_condition},
                    children=catch_body,
                )
                node.add_child(catch_node)
            self._skip_newlines()

        self._skip_newlines()

        # finally
        if self.current and self.current.type == TokenType.AKHIRNYA:
            self._advance()
            self._expect(TokenType.COLON)
            finally_body = self._block()
            finally_node = ASTNode(
                type=NodeType.ELSE_CLAUSE,  # reuse for finally
                children=finally_body,
            )
            node.add_child(finally_node)

        return node

    def _import_statement(self) -> ASTNode:
        """pake module [sebagai alias]  OR  pake name1, name2 dari package"""
        tok = self._expect(TokenType.PAKE)
        parts: list[str] = []
        parts.append(self._expect(TokenType.IDENTIFIER).value)
        while self._match(TokenType.DOT):
            parts.append(self._expect(TokenType.IDENTIFIER).value)

        name = ".".join(parts)

        # Check for comma-separated imports: pake name1, name2 dari package
        if self.current and self.current.type == TokenType.COMMA:
            # This is a from import with multiple names
            imports = [name]
            while self._match(TokenType.COMMA):
                imports.append(self._expect(TokenType.IDENTIFIER).value)
            # Now expect 'dari' keyword
            if self.current and self.current.type == TokenType.DARI:
                self._advance()  # consume 'dari'
                pkg_parts: list[str] = []
                pkg_parts.append(self._expect(TokenType.IDENTIFIER).value)
                while self._match(TokenType.DOT):
                    pkg_parts.append(self._expect(TokenType.IDENTIFIER).value)
                package = ".".join(pkg_parts)
                return ASTNode(
                    type=NodeType.IMPORT_MODULE,
                    data={"name": package, "imports": imports, "is_from_import": True},
                    line=tok.line,
                )

        # Check for 'dari' keyword (from import)
        if self.current and self.current.type == TokenType.DARI:
            self._advance()  # consume 'dari'
            # Parse package name
            pkg_parts: list[str] = []
            pkg_parts.append(self._expect(TokenType.IDENTIFIER).value)
            while self._match(TokenType.DOT):
                pkg_parts.append(self._expect(TokenType.IDENTIFIER).value)
            package = ".".join(pkg_parts)
            # name is actually the first imported name
            imports = [name]
            while self._match(TokenType.COMMA):
                imports.append(self._expect(TokenType.IDENTIFIER).value)
            return ASTNode(
                type=NodeType.IMPORT_MODULE,
                data={"name": package, "imports": imports, "is_from_import": True},
                line=tok.line,
            )

        alias = None
        if self.current and self.current.type == TokenType.SEBAGAI:
            self._advance()
            alias = self._expect(TokenType.IDENTIFIER).value

        return ASTNode(
            type=NodeType.IMPORT_MODULE,
            data={"name": name, "alias": alias},
            line=tok.line,
        )

    def _import_python_statement(self) -> ASTNode:
        """pake_python module [sebagai alias]"""
        tok = self._expect(TokenType.PAKE_PYTHON)
        name = self._expect(TokenType.IDENTIFIER).value
        alias = None
        if self.current and self.current.type == TokenType.SEBAGAI:
            self._advance()
            alias = self._expect(TokenType.IDENTIFIER).value

        return ASTNode(
            type=NodeType.IMPORT_PYTHON,
            data={"name": name, "alias": alias},
            line=tok.line,
        )

    def _data_import_statement(self) -> ASTNode:
        """masukin name dari source [dengan options]"""
        tok = self._expect(TokenType.MASUKIN)
        name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.DARI)

        # Check for excel/json keyword
        source_type = "csv"
        if self.current and self.current.type == TokenType.IDENTIFIER:
            kw = self.current.value
            if kw == "excel":
                source_type = "excel"
                self._advance()
                self._expect(TokenType.DARI)  # consume second 'dari'
            elif kw == "json":
                source_type = "json"
                self._advance()
                self._expect(TokenType.DARI)  # consume second 'dari'

        source = self._expression()

        return ASTNode(
            type=NodeType.DATA_IMPORT,
            data={"name": name, "source_type": source_type},
            line=tok.line,
            children=[source],
        )

    def _data_export_statement(self) -> ASTNode:
        """keluarin expr ke destination"""
        tok = self._expect(TokenType.KELUARIN)
        data_expr = self._expression()
        self._expect(TokenType.DARI)
        dest = self._expression()

        return ASTNode(
            type=NodeType.DATA_EXPORT,
            line=tok.line,
            children=[data_expr, dest],
        )

    def _visualization_statement(self) -> ASTNode:
        """gambarrin expr pakai "chart_type" [dari kolom x [dan y]]"""
        tok = self._expect(TokenType.GAMBARRIN)
        data_expr = self._expression()

        chart_type = "batang"
        if self._match(TokenType.PAKAI):
            if self.current and self.current.type in (TokenType.STRING_DQ, TokenType.STRING_SQ):
                chart_type = self._advance().value

        x_col = None
        y_col = None

        if self.current and self.current.type == TokenType.DARI:
            self._advance()
            # Skip optional "kolom" keyword
            if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "kolom":
                self._advance()
            # Parse column expressions as strings
            if self.current and self.current.type in (TokenType.STRING_DQ, TokenType.STRING_SQ):
                x_col = self._primary()
            elif self.current and self.current.type == TokenType.IDENTIFIER:
                x_col = self._primary()
            if self._match(TokenType.DAN):
                if self.current and self.current.type in (TokenType.STRING_DQ, TokenType.STRING_SQ):
                    y_col = self._primary()
                elif self.current and self.current.type == TokenType.IDENTIFIER:
                    y_col = self._primary()

        return ASTNode(
            type=NodeType.VISUALIZATION,
            data={"chart_type": chart_type},
            line=tok.line,
            children=[data_expr] + ([x_col] if x_col else []) + ([y_col] if y_col else []),
        )

    def _database_connect_statement(self) -> ASTNode:
        """sambung ke database "url" """
        tok = self._expect(TokenType.SAMBUNG)
        # Skip "ke" if present (might be a keyword mapped differently)
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "ke":
            self._advance()
        # Skip "database" keyword if present
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "database":
            self._advance()
        url = self._expression()

        return ASTNode(
            type=NodeType.DATABASE_CONNECT,
            data={},
            line=tok.line,
            children=[url],
        )

    def _print_statement(self) -> ASTNode:
        """tampilin expr / cetak expr [\"sep\"] [end=\"\"]"""
        if self.current and self.current.type == TokenType.CETAK:
            tok = self._advance()
        else:
            tok = self._expect(TokenType.TAMPILIN)
        args = self._expression_list()

        return ASTNode(
            type=NodeType.FUNCTION_CALL,
            data={"name": "print"},
            line=tok.line,
            children=args,
        )

    def _expression_list(self) -> list[ASTNode]:
        """Parse comma-separated expression list."""
        exprs: list[ASTNode] = []
        exprs.append(self._expression())
        while self._match(TokenType.COMMA):
            if self.current and self.current.type in (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT):
                break
            exprs.append(self._expression())
        return exprs

    def _database_query_statement(self) -> ASTNode:
        """tanya "SELECT ..." """
        tok = self._expect(TokenType.TANYA)
        query = self._expression()

        return ASTNode(
            type=NodeType.DATABASE_QUERY,
            data={},
            line=tok.line,
            children=[query],
        )

    def _api_fetch_statement(self) -> ASTNode:
        """ambil dari URL [dengan options]"""
        tok = self._expect(TokenType.AMBIL)
        # Skip 'dari' keyword
        if self.current and self.current.type == TokenType.DARI:
            self._advance()

        # Check for 'web' keyword
        is_web = False
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "web":
            is_web = True
            self._advance()

        url = self._expression()

        # Parse optional 'dengan' options
        options = None
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "dengan":
            self._advance()
            # Parse dict literal as options
            if self.current and self.current.type == TokenType.LBRACE:
                options = self._primary()

        node = ASTNode(
            type=NodeType.API_FETCH if not is_web else NodeType.WEB_SCRAPE,
            data={"is_web": is_web},
            line=tok.line,
            children=[url] + ([options] if options else []),
        )
        return node

    def _api_send_statement(self) -> ASTNode:
        """kirim ke URL [dengan body]"""
        tok = self._expect(TokenType.KIRIM)
        # Skip 'ke' keyword
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "ke":
            self._advance()

        url = self._expression()

        # Parse optional 'dengan' body
        body = None
        method = "POST"
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "dengan":
            self._advance()
            # Parse dict literal as body
            if self.current and self.current.type == TokenType.LBRACE:
                body = self._primary()

        node = ASTNode(
            type=NodeType.API_SEND,
            data={"method": method},
            line=tok.line,
            children=[url] + ([body] if body else []),
        )
        return node

    def _assert_statement(self) -> ASTNode:
        """pastikan expr [\"message\"]"""
        tok = self._expect(TokenType.PASTIKAN)
        condition = self._expression()
        message = None
        if self.current and self.current.type in (TokenType.STRING_DQ, TokenType.STRING_SQ):
            message = self._advance().value
        return ASTNode(
            type=NodeType.EXPRESSION_STMT,
            data={"assert_msg": message},
            line=tok.line,
            children=[ASTNode(
                type=NodeType.FUNCTION_CALL,
                data={"name": "assert"},
                line=tok.line,
                children=[condition] + ([ASTNode(
                    type=NodeType.LITERAL,
                    data={"value": message, "type": "STRING"},
                    line=tok.line,
                )] if message else []),
            )],
        )

    def _log_statement(self) -> ASTNode:
        """catat expr"""
        tok = self._expect(TokenType.CATAT)
        args = self._expression_list()
        return ASTNode(
            type=NodeType.FUNCTION_CALL,
            data={"name": "print"},
            line=tok.line,
            children=[ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": "+"},
                line=tok.line,
                children=[
                    ASTNode(type=NodeType.LITERAL, data={"value": "[LOG] ", "type": "STRING"}, line=tok.line),
                    args[0] if args else ASTNode(type=NodeType.LITERAL, data={"value": "", "type": "STRING"}, line=tok.line),
                ],
            )] + args[1:],
        )

    # =========================================================================
    # V3 Feature: Yield (Generator)
    # =========================================================================

    def _yield_statement(self) -> ASTNode:
        """hasilkan [expr]"""
        tok = self._expect(TokenType.HASILKAN)
        value = None
        if self.current and self.current.type not in (
            TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT,
        ):
            value = self._expression()

        node = ASTNode(type=NodeType.YIELD_STMT, line=tok.line)
        if value:
            node.add_child(value)
        return node

    def _yield_from_statement(self) -> ASTNode:
        """hasilkan_dari iterable → yield from iterable"""
        tok = self._expect(TokenType.HASILKAN_DARI)
        iterable = self._expression()
        return ASTNode(type=NodeType.YIELD_FROM_STMT, line=tok.line, children=[iterable])

    # =========================================================================
    # V3 Feature: Context Manager
    # =========================================================================

    def _context_manager_statement(self) -> ASTNode:
        """pakai expr [sebagai var] : body"""
        tok = self._expect(TokenType.PAKAI_CTX)
        ctx_expr = self._expression()

        var_name = None
        if self.current and self.current.type == TokenType.SEBAGAI:
            self._advance()  # consume 'sebagai'
            var_name = self._expect_name().value

        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(
            type=NodeType.CONTEXT_MANAGER,
            data={"var_name": var_name},
            line=tok.line,
            children=[ctx_expr] + body,
        )
        return node

    # =========================================================================
    # V3 Feature: Enum Declaration
    # =========================================================================

    def _enum_declaration(self) -> ASTNode:
        """jenis MyEnum:
            SATU = "satu"
            DUA = "dua"
        """
        tok = self._expect(TokenType.JENIS)
        name_tok = self._expect(TokenType.IDENTIFIER)
        self._expect(TokenType.COLON)

        members: list[dict[str, Any]] = []
        self._skip_newlines()
        if self.current and self.current.type == TokenType.INDENT:
            self._advance()

        self._skip_newlines()
        while self.current and self.current.type not in (TokenType.DEDENT, TokenType.EOF):
            self._skip_newlines()
            if not self.current or self.current.type in (TokenType.DEDENT, TokenType.EOF):
                break
            # Parse member: NAME = value
            member_name = self._expect(TokenType.IDENTIFIER)
            member_value = None
            if self._match(TokenType.ASSIGN):
                member_value = self._expression()
            members.append({"name": member_name.value, "value": member_value, "line": member_name.line})
            self._skip_newlines()

        if self.current and self.current.type == TokenType.DEDENT:
            self._advance()

        return ASTNode(
            type=NodeType.ENUM_DECL,
            data={"name": name_tok.value, "members": members},
            line=tok.line,
        )

    # =========================================================================
    # V3.0.0 Feature: Exception Raising
    # =========================================================================

    def _raise_statement(self) -> ASTNode:
        """lempar expr [dari cause]"""
        tok = self._expect(TokenType.LEMPAR)
        value = None
        cause = None
        if self.current and self.current.type not in (
            TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT,
        ):
            value = self._expression()
        # Check for 'dari cause' (exception chaining)
        if self.current and self.current.type == TokenType.DARI:
            self._advance()  # consume 'dari'
            cause = self._expression()
        node = ASTNode(type=NodeType.RAISE_STMT, line=tok.line)
        if value:
            node.add_child(value)
        if cause:
            node.data["cause"] = cause
        return node

    # =========================================================================
    # V3.0.0 Feature: Global/Nonlocal
    # =========================================================================

    def _global_statement(self) -> ASTNode:
        """global variabel"""
        tok = self._expect(TokenType.GLOBAL)
        names = [self._expect_name().value]
        while self._match(TokenType.COMMA):
            names.append(self._expect_name().value)
        return ASTNode(
            type=NodeType.GLOBAL_STMT,
            data={"names": names},
            line=tok.line,
        )

    def _nonlocal_statement(self) -> ASTNode:
        """nonlokal variabel"""
        tok = self._expect(TokenType.NONLOKAL)
        names = [self._expect_name().value]
        while self._match(TokenType.COMMA):
            names.append(self._expect_name().value)
        return ASTNode(
            type=NodeType.NONLOCAL_STMT,
            data={"names": names},
            line=tok.line,
        )

    # =========================================================================
    # V4.0.0 Feature Parsers
    # =========================================================================

    def _sleep_statement(self) -> ASTNode:
        """tunggu N → sleep(N)"""
        tok = self._expect(TokenType.TUNGGU)
        value = self._expression()
        return ASTNode(
            type=NodeType.SLEEP_STMT,
            line=tok.line,
            children=[value],
        )

    def _exit_statement(self) -> ASTNode:
        """keluar [code] → exit(code)"""
        tok = self._expect(TokenType.KELUAR)
        code = None
        if self.current and self.current.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT):
            code = self._expression()
        node = ASTNode(type=NodeType.EXIT_STMT, line=tok.line)
        if code:
            node.add_child(code)
        return node

    def _swap_statement(self) -> ASTNode:
        """tukar a dan b → a, b = b, a"""
        tok = self._expect(TokenType.TUKAR)
        name1 = self._expect_name().value
        self._expect(TokenType.DAN)  # 'dan' keyword
        name2 = self._expect_name().value
        return ASTNode(
            type=NodeType.SWAP_STMT,
            data={"names": [name1, name2]},
            line=tok.line,
        )

    def _check_type_statement(self) -> ASTNode:
        """cek tipe expr → type(expr).__name__"""
        tok = self._expect(TokenType.CEK)
        # Skip 'tipe' keyword if present
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "tipe":
            self._advance()
        expr = self._expression()
        return ASTNode(
            type=NodeType.CHECK_TYPE,
            line=tok.line,
            children=[expr],
        )

    def _repeat_n_loop(self) -> ASTNode:
        """ulang N kali: body → for _ in range(N): body"""
        tok = self._expect(TokenType.ULANG)
        count = self._expression()  # N
        self._expect(TokenType.KALI)  # 'kali' keyword
        self._expect(TokenType.COLON)
        body = self._block()
        node = ASTNode(
            type=NodeType.REPEAT_N_LOOP,
            line=tok.line,
            children=[count] + body,
        )
        return node

    def _delete_statement(self) -> ASTNode:
        """hapus expr → del expr / os.remove(expr)"""
        tok = self._expect(TokenType.HAPUS)
        expr = self._expression()
        return ASTNode(
            type=NodeType.EXPRESSION_STMT,
            line=tok.line,
            children=[ASTNode(
                type=NodeType.FUNCTION_CALL,
                data={"name": "__hapus"},
                line=tok.line,
                children=[expr],
            )],
        )

    def _save_statement(self) -> ASTNode:
        """simp expr ke dest → save expr to dest"""
        tok = self._expect(TokenType.SIMPAN)
        data_expr = self._expression()
        # Check for 'ke' keyword
        if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "ke":
            self._advance()
        dest = self._expression()
        return ASTNode(
            type=NodeType.EXPRESSION_STMT,
            line=tok.line,
            children=[ASTNode(
                type=NodeType.FUNCTION_CALL,
                data={"name": "__simpan"},
                line=tok.line,
                children=[data_expr, dest],
            )],
        )

    # =========================================================================
    # V5.0.0 Feature Parsers
    # =========================================================================

    def _jika_maka_statement(self) -> ASTNode:
        """jika expr maka stmt / jika expr: body"""
        tok = self._expect(TokenType.JIKA)
        condition = self._expression()

        # Check for 'maka' (one-liner if-then)
        if self.current and self.current.type == TokenType.MAKA:
            self._advance()  # consume 'maka'
            body_stmt = self._statement()
            node = ASTNode(type=NodeType.JIKA_MAKA, line=tok.line)
            node.add_child(condition)
            if body_stmt:
                node.add_child(body_stmt)
            return node

        # Standard if: jika expr: body
        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(type=NodeType.IF_STMT, line=tok.line)
        node.add_child(condition)
        node.children.extend(body)

        self._skip_newlines()

        # Check for 'atau jika' (elif)
        while self.current and self.current.type == TokenType.ATAU_KALO:
            elif_tok = self._advance()
            elif_cond = self._expression()
            self._expect(TokenType.COLON)
            elif_body = self._block()
            elif_node = ASTNode(
                type=NodeType.ELIF_CLAUSE,
                line=elif_tok.line,
                children=[elif_cond] + elif_body,
            )
            node.add_child(elif_node)
            self._skip_newlines()

        # Check for 'jika tidak' or 'kalo_gak' (else)
        if self.current and self.current.type == TokenType.KALO_GAK:
            else_tok = self._advance()
            self._expect(TokenType.COLON)
            else_body = self._block()
            else_node = ASTNode(
                type=NodeType.ELSE_CLAUSE,
                line=else_tok.line,
                children=else_body,
            )
            node.add_child(else_node)

        return node

    def _selama_statement(self) -> ASTNode:
        """selama expr: body (natural while)"""
        tok = self._expect(TokenType.SELAMA)
        condition = self._expression()
        self._expect(TokenType.COLON)
        body = self._block()

        node = ASTNode(type=NodeType.WHILE_LOOP, line=tok.line)
        node.add_child(condition)
        node.children.extend(body)
        return node

    def _nusantara_data_statement(self) -> ASTNode:
        """Nusantara data builtins as expressions"""
        tok = self.current
        func_name = tok.value
        self._advance()

        # These can also be used as variable assignments
        return ASTNode(
            type=NodeType.NUKE_DATA,
            data={"func": func_name},
            line=tok.line,
        )

    # =========================================================================
    # V6.0.0 Feature Parsers
    # =========================================================================

    def _input_statement(self) -> ASTNode:
        """masukan "prompt" → input("prompt")"""
        tok = self._expect(TokenType.MASUKAN)
        prompt = None
        if self.current and self.current.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT):
            prompt = self._expression()
        node = ASTNode(type=NodeType.INPUT_STMT, line=tok.line)
        if prompt:
            node.add_child(prompt)
        return node

    def _assert_v6_statement(self) -> ASTNode:
        """apa_benar expr → assert expr"""
        tok = self._expect(TokenType.APA_BENAR)
        expr = self._expression()
        msg = None
        # Check for optional message
        if self.current and self.current.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT):
            msg = self._expression()
        node = ASTNode(type=NodeType.ASSERT_STMT, line=tok.line)
        node.add_child(expr)
        if msg:
            node.add_child(msg)
        return node

    # =========================================================================
    # V7.0.0 Feature Parsers
    # =========================================================================

    def _guard_statement(self) -> ASTNode:
        """kalau tidak kondisi lanjutkan → if not cond: continue"""
        tok = self._advance()  # consume kalo/jika
        self._advance()  # consume 'tidak'
        cond = self._expression()
        self._advance()  # consume 'lanjutkan'
        return ASTNode(
            type=NodeType.GUARD_STMT,
            data={},
            line=tok.line,
            children=[cond],
        )

    def _file_read_statement(self) -> ASTNode:
        """baca_file("path") or baca_file "path" → open(path).read()"""
        tok = self._expect(TokenType.BACA_FILE)
        # Handle parenthesized args: baca_file("path")
        if self.current and self.current.type == TokenType.LPAREN:
            self._advance()  # consume (
            args = self._argument_list()
            self._expect(TokenType.RPAREN)
            node = ASTNode(type=NodeType.FILE_OP, data={"func": "baca_file"}, line=tok.line)
            for a in args:
                node.add_child(a)
            return node
        path = self._expression()
        node = ASTNode(type=NodeType.FILE_OP, data={"func": "baca_file"}, line=tok.line)
        node.add_child(path)
        return node

    def _file_write_statement(self) -> ASTNode:
        """tulis_file("path", "isi") or tulis_file "path" isi → open(path, 'w').write(isi)"""
        tok = self._expect(TokenType.TULIS_FILE)
        # Handle parenthesized args: tulis_file("path", "isi")
        if self.current and self.current.type == TokenType.LPAREN:
            self._advance()  # consume (
            args = self._argument_list()
            self._expect(TokenType.RPAREN)
            node = ASTNode(type=NodeType.FILE_OP, data={"func": "tulis_file"}, line=tok.line)
            for a in args:
                node.add_child(a)
            return node
        path = self._expression()
        content = None
        if self.current and self.current.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT):
            content = self._expression()
        node = ASTNode(type=NodeType.FILE_OP, data={"func": "tulis_file"}, line=tok.line)
        node.add_child(path)
        if content:
            node.add_child(content)
        return node

    def _for_range_loop(self) -> ASTNode:
        """untuk i dari start sampai end [step s]: body
        → for i in range(start, end): body
        """
        tok = self._expect(TokenType.UNTUK)
        var_name = self._expect_name().value
        self._expect(TokenType.DARI)
        start = self._expression()
        self._expect(TokenType.SAMPAI)
        end = self._expression()
        # Optional step: step expr
        step = None
        if self.current and self.current.type == TokenType.STEP:
            self._advance()  # consume 'step'
            step = self._expression()
        self._expect(TokenType.COLON)
        body = self._block()
        data = {"var_name": var_name, "has_step": step is not None}
        children = [start, end] + ([step] if step else []) + body
        return ASTNode(type=NodeType.FOR_RANGE, data=data, line=tok.line, children=children)

    def _expression_statement(self) -> ASTNode:
        """Expression or assignment."""
        expr = self._postfix()

        # Check for assignment operators
        if self.current and self.current.type in (
            TokenType.ASSIGN, TokenType.PLUS_EQ, TokenType.MINUS_EQ,
            TokenType.STAR_EQ, TokenType.SLASH_EQ, TokenType.PERCENT_EQ,
            TokenType.POWER_EQ, TokenType.COLON_EQ,
        ):
            op_tok = self._advance()
            value = self._expression()
            if expr.type == NodeType.IDENTIFIER:
                return ASTNode(
                    type=NodeType.ASSIGNMENT,
                    data={"target": expr.data["name"], "operator": op_tok.value},
                    line=expr.line,
                    children=[value],
                )
            if expr.type == NodeType.ATTRIBUTE_ACCESS:
                return ASTNode(
                    type=NodeType.ASSIGNMENT,
                    data={"target": "__attr__", "operator": op_tok.value, "attr_target": expr},
                    line=expr.line,
                    children=[value],
                )
            if expr.type == NodeType.INDEX_ACCESS:
                return ASTNode(
                    type=NodeType.ASSIGNMENT,
                    data={"target": "__index__", "operator": op_tok.value, "index_target": expr},
                    line=expr.line,
                    children=[value],
                )
            raise ParseError("Assignment target harus identifier atau atribut", op_tok)

        return ASTNode(
            type=NodeType.EXPRESSION_STMT,
            line=expr.line,
            children=[expr],
        )

    # =========================================================================
    # Expression Parsing (Pratt / Operator Precedence)
    # =========================================================================

    def _expression(self) -> ASTNode:
        """Expression with pipe operator support (lowest precedence)."""
        left = self._null_coalesce_expr()
        # Pipe operator: expr |> func(args)
        if self.current and self.current.type == TokenType.PIPE:
            self._advance()  # consume '|>'
            right = self._walrus_expr()
            # right should be a function call
            if right.type == NodeType.FUNCTION_CALL:
                # Insert left as first argument: func(left, args...)
                return ASTNode(
                    type=NodeType.PIPE_EXPR,
                    data={},
                    line=left.line,
                    children=[left, right],
                )
            elif right.type == NodeType.METHOD_CALL:
                # method call on piped value: expr |> obj.method()
                return ASTNode(
                    type=NodeType.PIPE_EXPR,
                    data={},
                    line=left.line,
                    children=[left, right],
                )
            else:
                # Wrap as a simple pipe: left |> right
                return ASTNode(
                    type=NodeType.PIPE_EXPR,
                    data={},
                    line=left.line,
                    children=[left, right],
                )
        return left

    def _walrus_expr(self) -> ASTNode:
        """Parse walrus operator: name := expr"""
        left = self._or_expr()
        if self.current and self.current.type == TokenType.COLON_EQ:
            self._advance()  # consume ':='
            right = self._walrus_expr()  # right-associative
            if left.type == NodeType.IDENTIFIER:
                return ASTNode(
                    type=NodeType.ASSIGNMENT,
                    data={"target": left.data["name"], "operator": ":="},
                    line=left.line,
                    children=[right],
                )
            raise ParseError("Walrus operator harus diikuti nama variabel di sebelah kiri", left)
        return left

    def _null_coalesce_expr(self) -> ASTNode:
        """Parse null coalescing: expr ?? default"""
        left = self._walrus_expr()
        while self.current and self.current.type == TokenType.NULL_COALESCE:
            self._advance()  # consume '??'
            right = self._walrus_expr()
            left = ASTNode(
                type=NodeType.NULL_COALESCE,
                line=left.line,
                children=[left, right],
            )
        return left

    def _or_expr(self) -> ASTNode:
        left = self._and_expr()
        while self.current and self.current.type == TokenType.ATAU:
            self._advance()
            right = self._and_expr()
            left = ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": "atau"},
                children=[left, right],
            )
        return left

    def _and_expr(self) -> ASTNode:
        left = self._comparison()
        while self.current and self.current.type == TokenType.DAN:
            self._advance()
            right = self._comparison()
            left = ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": "dan"},
                children=[left, right],
            )
        return left

    def _comparison(self) -> ASTNode:
        left = self._addition()
        while self.current and self.current.type in (
            TokenType.EQ, TokenType.NEQ, TokenType.GT, TokenType.LT,
            TokenType.GTE, TokenType.LTE,
        ):
            op = self._advance()
            right = self._addition()
            left = ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": op.value},
                children=[left, right],
            )
        return left

    def _addition(self) -> ASTNode:
        left = self._multiplication()
        while self.current and self.current.type in (TokenType.PLUS, TokenType.MINUS):
            op = self._advance()
            right = self._multiplication()
            left = ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": op.value},
                children=[left, right],
            )
        return left

    def _multiplication(self) -> ASTNode:
        left = self._power()
        while self.current and self.current.type in (TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op = self._advance()
            right = self._power()
            left = ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": op.value},
                children=[left, right],
            )
        return left

    def _power(self) -> ASTNode:
        left = self._unary()
        if self.current and self.current.type == TokenType.POWER:
            self._advance()
            right = self._power()  # right-associative
            left = ASTNode(
                type=NodeType.BINARY_EXPR,
                data={"operator": "**"},
                children=[left, right],
            )
        return left

    def _unary(self) -> ASTNode:
        if self.current and self.current.type == TokenType.MINUS:
            self._advance()
            operand = self._unary()
            return ASTNode(
                type=NodeType.UNARY_EXPR,
                data={"operator": "-"},
                children=[operand],
            )
        if self.current and self.current.type == TokenType.BUKAN:
            self._advance()
            operand = self._unary()
            return ASTNode(
                type=NodeType.UNARY_EXPR,
                data={"operator": "bukan"},
                children=[operand],
            )
        # V5: 'tidak' as natural 'not'
        if self.current and self.current.type == TokenType.TIDAK:
            self._advance()
            operand = self._unary()
            return ASTNode(
                type=NodeType.UNARY_EXPR,
                data={"operator": "bukan"},
                children=[operand],
            )
        # V9: 'tunggu_async' as await
        if self.current and self.current.type == TokenType.TUNGGU_ASYNC:
            self._advance()
            operand = self._unary()
            return ASTNode(
                type=NodeType.UNARY_EXPR,
                data={"operator": "await"},
                children=[operand],
            )
        return self._postfix()

    def _postfix(self) -> ASTNode:
        """Primary with chained: function calls, .attr, [index]"""
        expr = self._primary()

        while True:
            if self.current is None:
                break

            # Function call: expr(args)
            if self.current.type == TokenType.LPAREN:
                self._advance()
                args = self._argument_list()
                self._expect(TokenType.RPAREN)

                if expr.type == NodeType.IDENTIFIER:
                    expr = ASTNode(
                        type=NodeType.FUNCTION_CALL,
                        data={"name": expr.data["name"]},
                        line=expr.line,
                        children=args,
                    )
                elif expr.type == NodeType.ATTRIBUTE_ACCESS:
                    obj = expr.children[0]
                    method = expr.data["attr"]
                    expr = ASTNode(
                        type=NodeType.METHOD_CALL,
                        data={"method": method},
                        line=expr.line,
                        children=[obj] + args,
                    )
                else:
                    # Generic call
                    call = ASTNode(
                        type=NodeType.FUNCTION_CALL,
                        data={"name": ""},
                        line=expr.line,
                        children=args,
                    )
                    call.children.insert(0, expr)
                    expr = call

            # Attribute access: .attr
            elif self.current.type == TokenType.DOT:
                self._advance()
                # Allow certain keywords as attribute names after '.'
                _KEYWORD_ATTRS = frozenset({
                    TokenType.YANG_KOSONG,
                    TokenType.YANG_DUPLIKAT,
                    TokenType.SARING,
                    TokenType.URUTIN,
                    TokenType.KELOMPOKIN,
                    TokenType.GABUNGIN,
                    TokenType.PISAHIN,
                    TokenType.ANALISISIN,
                    TokenType.RANGKUM,
                    TokenType.PUTAR,
                    TokenType.LELEH,
                    TokenType.BERSIHIN,
                })
                if self.current and self.current.type in _KEYWORD_ATTRS:
                    attr = self._advance().value
                else:
                    attr = self._expect(TokenType.IDENTIFIER).value
                expr = ASTNode(
                    type=NodeType.ATTRIBUTE_ACCESS,
                    data={"attr": attr},
                    line=expr.line,
                    children=[expr],
                )

            # Optional chaining: obj?.attr
            elif self.current and self.current.type == TokenType.OPTIONAL_CHAIN:
                self._advance()  # consume '?.'
                if self.current and self.current.type == TokenType.IDENTIFIER:
                    attr = self._advance().value
                elif self.current and self.current.type in _KEYWORD_ATTRS:
                    attr = self._advance().value
                else:
                    raise ParseError("Diharapkan nama atribut setelah '?.'", self.current)
                expr = ASTNode(
                    type=NodeType.OPTIONAL_CHAIN,
                    data={"attr": attr},
                    line=expr.line,
                    children=[expr],
                )

            # Index access: [expr] or slice [start:end] or [start:end:step]
            elif self.current.type == TokenType.LBRACKET:
                self._advance()
                # Check for slice notation: [:], [start:], [:end], [start:end], [start:end:step]
                # If first token is COLON, it's a slice (empty start)
                if self.current and self.current.type == TokenType.COLON:
                    self._advance()  # consume first ':'
                    second_expr = None
                    if self.current and self.current.type not in (TokenType.RBRACKET, TokenType.COMMA, TokenType.COLON):
                        second_expr = self._expression()
                    step_expr = None
                    if self.current and self.current.type == TokenType.COLON:
                        self._advance()  # consume second ':'
                        if self.current and self.current.type not in (TokenType.RBRACKET,):
                            step_expr = self._expression()
                    self._expect(TokenType.RBRACKET)
                    # Empty first_expr for slices like [:3] or [::2]
                    NONE_NODE = ASTNode(type=NodeType.LITERAL, data={"value": None, "type": "NULL"}, line=expr.line)
                    slice_children = [NONE_NODE, second_expr if second_expr else NONE_NODE]
                    if step_expr:
                        slice_children.append(step_expr)
                    expr = ASTNode(
                        type=NodeType.SLICE,
                        line=expr.line,
                        children=[expr] + slice_children,
                    )
                else:
                    first_expr = self._expression()
                    # Check for slice notation: [expr:expr] or [expr:expr:expr]
                    if self.current and self.current.type == TokenType.COLON:
                        self._advance()  # consume first ':'
                        second_expr = None
                        if self.current and self.current.type not in (TokenType.RBRACKET, TokenType.COMMA):
                            second_expr = self._expression()
                        step_expr = None
                        if self.current and self.current.type == TokenType.COLON:
                            self._advance()  # consume second ':'
                            if self.current and self.current.type not in (TokenType.RBRACKET,):
                                step_expr = self._expression()
                        self._expect(TokenType.RBRACKET)
                        NONE_NODE = ASTNode(type=NodeType.LITERAL, data={"value": None, "type": "NULL"}, line=expr.line)
                        slice_children = [first_expr, second_expr if second_expr else NONE_NODE]
                        if step_expr:
                            slice_children.append(step_expr)
                        expr = ASTNode(
                            type=NodeType.SLICE,
                            line=expr.line,
                            children=[expr] + slice_children,
                        )
                    else:
                        self._expect(TokenType.RBRACKET)
                        expr = ASTNode(
                            type=NodeType.INDEX_ACCESS,
                            line=expr.line,
                            children=[expr, first_expr],
                        )

            else:
                break

        return expr

    def _primary(self) -> ASTNode:
        """Parse primary expression: literal, identifier, grouping."""
        if self.current is None:
            raise ParseError("Unexpected end of input")

        tok = self.current

        # Integer
        if tok.type == TokenType.INTEGER:
            self._advance()
            return ASTNode(type=NodeType.LITERAL, data={"value": int(tok.value), "type": "INTEGER"}, line=tok.line)

        # Float
        if tok.type == TokenType.FLOAT:
            self._advance()
            return ASTNode(type=NodeType.LITERAL, data={"value": float(tok.value), "type": "FLOAT"}, line=tok.line)

        # String
        if tok.type in (TokenType.STRING_DQ, TokenType.STRING_SQ):
            self._advance()
            return ASTNode(type=NodeType.LITERAL, data={"value": tok.value, "type": "STRING"}, line=tok.line)

        # Boolean
        if tok.type == TokenType.BENER:
            self._advance()
            return ASTNode(type=NodeType.LITERAL, data={"value": True, "type": "BOOLEAN"}, line=tok.line)
        if tok.type == TokenType.SALAH:
            self._advance()
            return ASTNode(type=NodeType.LITERAL, data={"value": False, "type": "BOOLEAN"}, line=tok.line)

        # Null
        if tok.type == TokenType.KOSONG:
            self._advance()
            return ASTNode(type=NodeType.LITERAL, data={"value": None, "type": "NULL"}, line=tok.line)

        # Identifier
        if tok.type == TokenType.IDENTIFIER:
            self._advance()
            return ASTNode(type=NodeType.IDENTIFIER, data={"name": tok.value}, line=tok.line)

        # === V4.0.0 Nusantara Builtins as expressions ===
        if tok.type == TokenType.TERBILANG:
            self._advance()
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                expr = self._expression()
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "terbilang"}, line=tok.line, children=[expr])
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "terbilang"}, line=tok.line)
        if tok.type == TokenType.RUPIAH_FMT:
            self._advance()
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                expr = self._expression()
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "rupiah"}, line=tok.line, children=[expr])
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "rupiah"}, line=tok.line)
        if tok.type == TokenType.TANGGAL_SKR:
            self._advance()
            self._match(TokenType.LPAREN)  # optional parens
            self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "tanggal_sekarang"}, line=tok.line)
        if tok.type == TokenType.HARI_INI:
            self._advance()
            self._match(TokenType.LPAREN)
            self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "hari_ini"}, line=tok.line)
        if tok.type == TokenType.BULAN_INI:
            self._advance()
            self._match(TokenType.LPAREN)
            self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "bulan_ini"}, line=tok.line)
        if tok.type == TokenType.WAKTU_SKR:
            self._advance()
            self._match(TokenType.LPAREN)
            self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "waktu_sekarang"}, line=tok.line)
        if tok.type == TokenType.SAPAAN:
            self._advance()
            self._match(TokenType.LPAREN)
            self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "sapaan"}, line=tok.line)
        if tok.type == TokenType.ACAK:
            self._advance()
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                args = [self._expression()]
                while self._match(TokenType.COMMA):
                    args.append(self._expression())
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "acak"}, line=tok.line, children=args)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "acak"}, line=tok.line)
        if tok.type == TokenType.PROVINSI:
            self._advance()
            self._match(TokenType.LPAREN)
            self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_LITERAL, data={"func": "provinsi"}, line=tok.line)
        if tok.type == TokenType.GABUNG_TEKS:
            self._advance()
            self._expect(TokenType.LPAREN)
            args = [self._expression()]
            while self._match(TokenType.COMMA):
                args.append(self._expression())
            self._expect(TokenType.RPAREN)
            return ASTNode(type=NodeType.STR_JOIN, line=tok.line, children=args)
        if tok.type == TokenType.PISAH_TEKS:
            self._advance()
            self._expect(TokenType.LPAREN)
            args = [self._expression()]
            while self._match(TokenType.COMMA):
                args.append(self._expression())
            self._expect(TokenType.RPAREN)
            return ASTNode(type=NodeType.STR_SPLIT, line=tok.line, children=args)

        # V4: cek tipe expr → type(expr).__name__
        if tok.type == TokenType.CEK:
            self._advance()
            # Skip 'tipe' keyword if present
            if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "tipe":
                self._advance()
            expr = self._expression()
            return ASTNode(type=NodeType.CHECK_TYPE, line=tok.line, children=[expr])

        # V9: If token is in _KEYWORDS_AS_IDENT and has been declared as a variable,
        # treat it as an identifier (not a Nusantara data keyword)
        if tok.type in self._KEYWORDS_AS_IDENT and tok.value in self._declared_vars:
            self._advance()
            return ASTNode(type=NodeType.IDENTIFIER, data={"name": tok.value}, line=tok.line)

        # V5: Nusantara data builtins as expressions
        nusantara_data_funcs = {
            TokenType.HARI_LIBUR: "hari_libur",
            TokenType.PROVINSI_DETAIL: "provinsi_detail",
            TokenType.FORMAT_INDO: "format_indo",
            TokenType.BULAN_INDO: "bulan_indo",
            TokenType.HARI_INDO: "hari_indo",
            TokenType.ANGKA_ROMAWI: "angka_romawi",
        }
        if tok.type in nusantara_data_funcs:
            func = nusantara_data_funcs[tok.type]
            self._advance()
            # Check for parentheses (optional)
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                args = []
                if self.current and self.current.type != TokenType.RPAREN:
                    args.append(self._expression())
                    while self._match(TokenType.COMMA):
                        args.append(self._expression())
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.NUKE_DATA, data={"func": func}, line=tok.line, children=args)
            return ASTNode(type=NodeType.NUKE_DATA, data={"func": func}, line=tok.line)

        # V5: String operations as expressions
        # Only match if followed by LPAREN with args (not empty parens like 'ubah()')
        string_ops = {
            TokenType.PENCARIAN: "pencarian",
            TokenType.HITUNG: "hitung_jumlah",
            TokenType.GABUNG: "gabung_list",
            TokenType.BALIK: "balik",
            TokenType.POTONG: "potong_teks",
            TokenType.UBAH: "ubah_teks",
            TokenType.MENGANDUNG: "mengandung",
            TokenType.DIMULAI: "dimulai_dengan",
            TokenType.DIAKHIRI: "diakhiri_dengan",
            TokenType.KECILKAN: "kecilkan",
            TokenType.BESARKAN: "besarkan",
        }
        if tok.type in string_ops and self._peek() and self._peek().type == TokenType.LPAREN:
            # Check that it has at least one arg (not empty parens)
            peek2 = self._peek(2)
            if peek2 and peek2.type != TokenType.RPAREN:
                func = string_ops[tok.type]
                self._advance()
                self._advance()  # consume LPAREN
                args = [self._expression()]
                while self._match(TokenType.COMMA):
                    args.append(self._expression())
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.STRING_OP, data={"func": func}, line=tok.line, children=args)

        # V6: Math operations as expressions
        math_ops = {
            TokenType.PANGKAT: "pangkat",
            TokenType.AKAR: "akar",
            TokenType.MODULO_KW: "modulo",
            TokenType.MUTLAK: "mutlak",
            TokenType.BULATKAN: "bulatkan",
            TokenType.MAKSIMUM: "maksimum",
            TokenType.MINIMUM: "minimum",
        }
        if tok.type in math_ops and self._peek() and self._peek().type == TokenType.LPAREN:
            func = math_ops[tok.type]
            self._advance()  # consume function name
            self._expect(TokenType.LPAREN)  # consume (
            args = self._argument_list()  # parse arguments properly
            self._expect(TokenType.RPAREN)  # consume )
            return ASTNode(type=NodeType.NUKE_MATH, data={"func": func}, line=tok.line, children=args)

        # V6: List operations as expressions
        list_ops = {
            TokenType.URUTKAN: "urutkan",
            TokenType.ACAK_ACAKAN: "acak_acakan",
            TokenType.HAPUS_DUPLIKAT: "hapus_duplikat",
            TokenType.GABUNGKAN: "gabungkan",
            TokenType.SISIPKAN: "sisipkan",
            TokenType.HITUNG_ELEMEN: "hitung_elemen",
        }
        if tok.type in list_ops and self._peek() and self._peek().type == TokenType.LPAREN:
            func = list_ops[tok.type]
            self._advance()  # consume function name
            self._expect(TokenType.LPAREN)  # consume (
            args = self._argument_list()  # parse arguments properly
            self._expect(TokenType.RPAREN)  # consume )
            return ASTNode(type=NodeType.NUKE_LIST_OP, data={"func": func}, line=tok.line, children=args)

        # V6: String operations as expressions
        str_ops2 = {
            TokenType.POTONGAN: "potongan",
            TokenType.GANTI_SEMUA: "ganti_semua",
            TokenType.MULAI_DENGAN: "mulai_dengan",
            TokenType.AKHIRI_DENGAN: "akhiri_dengan",
        }
        if tok.type in str_ops2 and self._peek() and self._peek().type == TokenType.LPAREN:
            func = str_ops2[tok.type]
            self._advance()  # consume function name
            self._expect(TokenType.LPAREN)  # consume (
            args = self._argument_list()  # parse arguments properly
            self._expect(TokenType.RPAREN)  # consume )
            return ASTNode(type=NodeType.NUKE_STR_OP2, data={"func": func}, line=tok.line, children=args)

        # V6: Nusantara culture data
        nusantara_culture = {
            TokenType.PULAU: "pulau",
            TokenType.SUKU: "suku",
            TokenType.BAHASA_DAERAH: "bahasa_daerah",
            TokenType.MAKANAN_KHAS: "makanan_khas",
            TokenType.SENJATA: "senjata",
            TokenType.TARIAN: "tarian",
            TokenType.BUDAYA: "budaya",
            TokenType.LAGU_DAERAH: "lagu_daerah",
        }
        if tok.type in nusantara_culture:
            func = nusantara_culture[tok.type]
            self._advance()
            # Optional parens
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_DATA, data={"func": func}, line=tok.line)

        # V7: Nusantara culture data (expanded)
        nusantara_v7 = {
            TokenType.MATA_UANG: "mata_uang",
            TokenType.PAHLAWAN: "pahlawan",
            TokenType.TOKOH_BANGSA: "tokoh_bangsa",
            TokenType.BAHASA_PEMROGRAMAN: "bahasa_pemrograman",
            TokenType.PULAU_NUSANTARA: "pulau_nusantara",
            TokenType.PROVINSI_LENGKAP: "provinsi_lengkap",
            TokenType.SUKU_BANGSA: "suku_bangsa",
            TokenType.TARIAN_TRADISIONAL: "tarian_tradisional",
            TokenType.MAKANAN_NUSANTARA: "makanan_nusantara",
        }
        if tok.type in nusantara_v7:
            func = nusantara_v7[tok.type]
            self._advance()
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_DATA_V7, data={"func": func}, line=tok.line)

        # V8: Comprehensive Nusantara data
        nusantara_v8 = {
            TokenType.GUNUNG: "gunung",
            TokenType.SUNGAI: "sungai",
            TokenType.DANAU: "danau",
            TokenType.PANTAI: "pantai",
            TokenType.TAMAN_NASIONAL: "taman_nasional",
            TokenType.KERAJAAN: "kerajaan",
            TokenType.PENEMUAN: "penemuan",
            TokenType.UNIVERSITAS: "universitas",
            TokenType.LIGA: "liga",
            TokenType.MASKAPAI: "maskapai",
            TokenType.EKSPOR: "ekspor",
            TokenType.FLORA: "flora",
            TokenType.FAUNA: "fauna",
            # V8.5: Data Tambahan
            TokenType.KOTA_BESAR: "kota_besar",
            TokenType.ALAT_MUSIK: "alat_musik",
            TokenType.KAIN_TRADISIONAL: "kain_tradisional",
            TokenType.UPACARA_ADAT: "upacara_adat",
            TokenType.TOKOH_PEWAYANGAN: "tokoh_pewayangan",
            TokenType.CANDI: "candi",
            TokenType.ARSITEKTUR: "arsitektur",
            TokenType.TUMBUHAN_OBAT: "tumbuhan_obat",
            TokenType.BUNGA: "bunga",
            TokenType.BUAH: "buah",
            TokenType.SAYUR: "sayur",
            TokenType.IKAN: "ikan",
            TokenType.BURUNG: "burung",
            TokenType.REPTIL: "reptil",
            TokenType.SERANGGA: "serangga",
            TokenType.STARTUP: "startup",
            TokenType.BUMN: "bumn",
            TokenType.MEREK: "merek",
            TokenType.FILM: "film",
            TokenType.LAGU_NASIONAL: "lagu_nasional",
            TokenType.PUISI: "puisi",
            TokenType.SASTRA: "sastra",
            TokenType.SENI_RUPA: "seni_rupa",
            TokenType.MUSIK_INDO: "musik_indo",
            TokenType.ATLET: "atlet",
            TokenType.MEDALI: "medali",
            TokenType.RESEP: "resep",
            TokenType.BUMBU: "bumbu",
            TokenType.MINUMAN: "minuman",
            TokenType.JAJANAN: "jajanan",
        }
        if tok.type in nusantara_v8:
            func = nusantara_v8[tok.type]
            self._advance()
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                self._match(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_DATA_V7, data={"func": func}, line=tok.line)

        # V8: Data processing functions
        data_ops = {
            TokenType.FILTER_DATA: "filter_data",
            TokenType.SORT_DATA: "sort_data",
            TokenType.GROUP_DATA: "group_data",
            TokenType.STATISTIK: "statistik",
            TokenType.FORMAT_TABEL: "format_tabel",
            TokenType.CARI_DATA: "cari_data",
            TokenType.GABUNG_DATA: "gabung_data",
            # V8.5: Advanced data processing
            TokenType.PIVOT_DATA: "pivot_data",
            TokenType.AGGREGATE_DATA: "aggregate_data",
            TokenType.UNIQUE_DATA: "unique_data",
            TokenType.SAMPLE_DATA: "sample_data",
            TokenType.HEAD_DATA: "head_data",
            TokenType.TAIL_DATA: "tail_data",
            TokenType.COUNT_DATA: "count_data",
            TokenType.SUM_DATA: "sum_data",
            TokenType.AVG_DATA: "avg_data",
            TokenType.DISTINCT_DATA: "distinct_data",
            TokenType.FLATTEN_DATA: "flatten_data",
            TokenType.ZIP_DATA: "zip_data",
            TokenType.ENUMERATE_DATA: "enumerate_data",
            TokenType.CHUNK_DATA: "chunk_data",
            TokenType.SEARCH_DATA: "search_data",
        }
        if tok.type in data_ops and self._peek() and self._peek().type == TokenType.LPAREN:
            func = data_ops[tok.type]
            self._advance()
            self._expect(TokenType.LPAREN)
            args = self._argument_list()
            self._expect(TokenType.RPAREN)
            return ASTNode(type=NodeType.NUKE_DATA_V7, data={"func": func}, line=tok.line, children=args)

        # V7: Math advanced functions
        math_v7 = {
            TokenType.LOGARITMA: "logaritma",
            TokenType.SIN: "sin",
            TokenType.COS: "cos",
            TokenType.TAN: "tan",
            TokenType.TAKHINGGA: "tak_hingga",
        }
        if tok.type in math_v7:
            func = math_v7[tok.type]
            self._advance()
            if func == "tak_hingga":
                # Constant: no args
                return ASTNode(type=NodeType.NUKE_MATH_V7, data={"func": func}, line=tok.line)
            # Function: needs args
            if self.current and self.current.type == TokenType.LPAREN:
                self._advance()
                args = self._argument_list()
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.NUKE_MATH_V7, data={"func": func}, line=tok.line, children=args)
            # Used as identifier
            return ASTNode(type=NodeType.IDENTIFIER, data={"name": tok.value}, line=tok.line)

        # V7: Regex operations
        regex_ops = {
            TokenType.COCOK_REGULER: "cocok_reguler",
            TokenType.CARI_REGULER: "cari_reguler",
        }
        if tok.type in regex_ops and self._peek() and self._peek().type == TokenType.LPAREN:
            func = regex_ops[tok.type]
            self._advance()
            self._expect(TokenType.LPAREN)
            args = self._argument_list()
            self._expect(TokenType.RPAREN)
            return ASTNode(type=NodeType.REGEX_OP, data={"func": func}, line=tok.line, children=args)

        # V7: File operations as expressions
        file_ops_expr = {
            TokenType.BACA_FILE: "baca_file",
            TokenType.TULIS_FILE: "tulis_file",
        }
        if tok.type in file_ops_expr and self._peek() and self._peek().type == TokenType.LPAREN:
            func = file_ops_expr[tok.type]
            self._advance()
            self._expect(TokenType.LPAREN)
            args = self._argument_list()
            self._expect(TokenType.RPAREN)
            return ASTNode(type=NodeType.FILE_OP, data={"func": func}, line=tok.line, children=args)

        # V5: Keywords that can also be used as identifiers (fallback)
        if tok.type in self._KEYWORDS_AS_IDENT:
            self._advance()
            return ASTNode(type=NodeType.IDENTIFIER, data={"name": tok.value}, line=tok.line)

        # Parenthesized expression or tuple
        if tok.type == TokenType.LPAREN:
            self._advance()
            expr = self._expression()
            if self._match(TokenType.COMMA):
                elements = [expr]
                while self.current and self.current.type != TokenType.RPAREN:
                    elements.append(self._expression())
                    if not self._match(TokenType.COMMA):
                        break
                self._expect(TokenType.RPAREN)
                return ASTNode(type=NodeType.TUPLE_LITERAL, children=elements, line=tok.line)
            self._expect(TokenType.RPAREN)
            return expr

        # List literal
        if tok.type == TokenType.LBRACKET:
            self._advance()
            # Empty list: []
            if self.current and self.current.type == TokenType.RBRACKET:
                self._advance()
                return ASTNode(type=NodeType.LIST_LITERAL, children=[], line=tok.line)
            # Check for list comprehension: [expr untuk x dalam iterable]
            first_expr = self._expression()
            if self.current and self.current.type == TokenType.UNTUK:
                # List comprehension: [expr untuk var dalam iterable] atau
                # [expr untuk var dalam iterable kalau kondisi]
                self._advance()  # consume 'untuk'
                var_name = self._expect(TokenType.IDENTIFIER).value
                self._expect(TokenType.DALAM)
                iterable = self._expression()
                # Optional filter: kalau kondisi
                filter_expr = None
                if self.current and self.current.type == TokenType.KALO:
                    self._advance()  # consume 'kalau'
                    filter_expr = self._expression()
                self._expect(TokenType.RBRACKET)
                data = {"var_name": var_name}
                children = [first_expr, iterable]
                if filter_expr is not None:
                    data["filter"] = True
                    children.append(filter_expr)
                return ASTNode(
                    type=NodeType.LIST_COMP,
                    data=data,
                    line=tok.line,
                    children=children,
                )
            elements: list[ASTNode] = [first_expr]
            while self._match(TokenType.COMMA):
                if self.current and self.current.type == TokenType.RBRACKET:
                    break
                elements.append(self._expression())
            self._expect(TokenType.RBRACKET)
            return ASTNode(type=NodeType.LIST_LITERAL, children=elements, line=tok.line)

        # Dict literal or dict/set comprehension
        if tok.type == TokenType.LBRACE:
            self._advance()
            # Empty dict: {}
            if self.current and self.current.type == TokenType.RBRACE:
                self._advance()
                return ASTNode(type=NodeType.DICT_LITERAL, children=[], line=tok.line)
            # Parse first expression
            first_expr = self._expression()
            # Dict comprehension: {k: v untuk k, v dalam items} or {k: v untuk x dalam iterable kalau kondisi}
            if self.current and self.current.type == TokenType.COLON:
                self._advance()  # consume ':'
                second_expr = self._expression()
                # Check for comprehension
                if self.current and self.current.type == TokenType.UNTUK:
                    self._advance()  # consume 'untuk'
                    # Parse variable names (supports tuple unpacking: k, v)
                    var_names: list[str] = []
                    var_names.append(self._expect(TokenType.IDENTIFIER).value)
                    while self._match(TokenType.COMMA):
                        if self.current and self.current.type == TokenType.DALAM:
                            break
                        var_names.append(self._expect(TokenType.IDENTIFIER).value)
                    self._expect(TokenType.DALAM)
                    iterable = self._expression()
                    filter_expr = None
                    if self.current and self.current.type == TokenType.KALO:
                        self._advance()  # consume 'kalau'
                        filter_expr = self._expression()
                    self._expect(TokenType.RBRACE)
                    data = {"var_names": var_names, "is_dict_comp": True}
                    children = [first_expr, second_expr, iterable]
                    if filter_expr is not None:
                        data["filter"] = True
                        children.append(filter_expr)
                    return ASTNode(
                        type=NodeType.DICT_COMP,
                        data=data,
                        line=tok.line,
                        children=children,
                    )
                # Regular dict literal
                pairs: list[ASTNode] = [first_expr, second_expr]
                while self._match(TokenType.COMMA):
                    if self.current and self.current.type == TokenType.RBRACE:
                        break
                    key = self._expression()
                    self._expect(TokenType.COLON)
                    val = self._expression()
                    pairs.extend([key, val])
                self._expect(TokenType.RBRACE)
                return ASTNode(type=NodeType.DICT_LITERAL, children=pairs, line=tok.line)
            # Set comprehension: {expr untuk x dalam iterable}
            if self.current and self.current.type == TokenType.UNTUK:
                self._advance()  # consume 'untuk'
                var_name = self._expect(TokenType.IDENTIFIER).value
                self._expect(TokenType.DALAM)
                iterable = self._expression()
                filter_expr = None
                if self.current and self.current.type == TokenType.KALO:
                    self._advance()  # consume 'kalau'
                    filter_expr = self._expression()
                self._expect(TokenType.RBRACE)
                data = {"var_name": var_name}
                children = [first_expr, iterable]
                if filter_expr is not None:
                    data["filter"] = True
                    children.append(filter_expr)
                return ASTNode(
                    type=NodeType.SET_COMP,
                    data=data,
                    line=tok.line,
                    children=children,
                )
            # Set literal: {expr, expr, ...}
            elements: list[ASTNode] = [first_expr]
            while self._match(TokenType.COMMA):
                if self.current and self.current.type == TokenType.RBRACE:
                    break
                elements.append(self._expression())
            self._expect(TokenType.RBRACE)
            return ASTNode(type=NodeType.SET_LITERAL, children=elements, line=tok.line)

        # Ternary operator: kalo kondisi ? true_expr : false_expr
        if tok.type == TokenType.KALO:
            saved_pos = self.pos
            self._advance()  # consume 'kalo'
            cond = self._comparison()
            if self.current and self.current.type == TokenType.QUESTION:
                self._advance()  # consume '?'
                true_expr = self._expression()
                self._expect(TokenType.COLON)
                false_expr = self._expression()
                return ASTNode(
                    type=NodeType.TERNARY,
                    children=[cond, true_expr, false_expr],
                    line=tok.line,
                )
            # Not ternary - backtrack
            self.pos = saved_pos
            self.current = self.tokens[self.pos] if self.pos < len(self.tokens) else None

        # Built-in functions that look like identifiers
        # Only treat as function call if followed by '('; otherwise treat as variable name
        _BUILTIN_FUNCS = frozenset({
            TokenType.KONVERT_ANGKA, TokenType.KONVERT_TEKS, TokenType.KONVERT_DESIMAL,
            TokenType.KONVERT_BENER_DARI, TokenType.KONVERT_DAFTAR, TokenType.PANJANG,
            TokenType.SEKARANG, TokenType.FORMAT_RUPIAH,
        })
        if tok.type in _BUILTIN_FUNCS:
            if self._peek() and self._peek().type == TokenType.LPAREN:
                self._advance()
                # Expect (args)
                self._expect(TokenType.LPAREN)
                args = self._argument_list()
                self._expect(TokenType.RPAREN)
                return ASTNode(
                    type=NodeType.FUNCTION_CALL,
                    data={"name": tok.value},
                    line=tok.line,
                    children=args,
                )
            else:
                # Used as a variable name, not a function call
                self._advance()
                return ASTNode(
                    type=NodeType.IDENTIFIER,
                    data={"name": tok.value},
                    line=tok.line,
                )

        # Lambda expression: aksi(params): [balikin] expr
        if tok.type == TokenType.AKSI:
            self._advance()
            params = self._parameter_list()
            self._expect(TokenType.COLON)
            # Handle optional balikin keyword
            if self.current and self.current.type == TokenType.BALIKIN:
                self._advance()
            body_expr = self._expression()
            return ASTNode(
                type=NodeType.FUNCTION_DECL,
                data={"name": "<lambda>", "params": params, "is_lambda": True},
                line=tok.line,
                children=[ASTNode(type=NodeType.RETURN_STMT, children=[body_expr])],
            )

        # TANYA as expression (database query used as value)
        if tok.type == TokenType.TANYA:
            self._advance()
            query = self._expression()
            return ASTNode(
                type=NodeType.DATABASE_QUERY,
                data={},
                line=tok.line,
                children=[query],
            )

        # masukin as expression (data import used as value)
        if tok.type == TokenType.MASUKIN:
            self._advance()
            # Check for source type keyword (excel, json)
            source_type = "csv"
            if self.current and self.current.type == TokenType.IDENTIFIER:
                if self.current.value == "excel":
                    source_type = "excel"
                    self._advance()
                elif self.current.value == "json":
                    source_type = "json"
                    self._advance()
            # Check for 'dari' keyword
            if self.current and self.current.type == TokenType.DARI:
                self._advance()
            source = self._expression()
            return ASTNode(
                type=NodeType.DATA_IMPORT,
                data={"name": "<inline>", "source_type": source_type},
                line=tok.line,
                children=[source],
            )

        # AMBIL as expression (fetch API data)
        if tok.type == TokenType.AMBIL:
            self._advance()
            # Check for 'dari' keyword
            if self.current and self.current.type == TokenType.DARI:
                self._advance()
            # Check for 'web' keyword
            is_web = False
            if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "web":
                is_web = True
                self._advance()
            url = self._expression()
            # Check for 'dengan' options
            options = None
            if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "dengan":
                self._advance()
                if self.current and self.current.type == TokenType.LBRACE:
                    options = self._primary()
            node = ASTNode(
                type=NodeType.API_FETCH if not is_web else NodeType.WEB_SCRAPE,
                data={"is_web": is_web},
                line=tok.line,
                children=[url] + ([options] if options else []),
            )
            return node

        # KIRIM as expression (send API data)
        if tok.type == TokenType.KIRIM:
            self._advance()
            # Skip 'ke' keyword
            if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "ke":
                self._advance()
            url = self._expression()
            body = None
            if self.current and self.current.type == TokenType.IDENTIFIER and self.current.value == "dengan":
                self._advance()
                if self.current and self.current.type == TokenType.LBRACE:
                    body = self._primary()
            node = ASTNode(
                type=NodeType.API_SEND,
                data={"method": "POST"},
                line=tok.line,
                children=[url] + ([body] if body else []),
            )
            return node

        # Keywords that can be used as identifiers in expressions
        _KEYWORDS_AS_IDENT = frozenset({
            TokenType.UNTUK, TokenType.PASTIKAN, TokenType.CATAT,
            TokenType.JENIS, TokenType.SECARA,
        })
        if tok.type in _KEYWORDS_AS_IDENT:
            self._advance()
            return ASTNode(
                type=NodeType.IDENTIFIER,
                data={"name": tok.value},
                line=tok.line,
            )

        raise ParseError(f"Token tidak terduga: {tok.type.name} ({tok.value!r})", tok)

    def _argument_list(self) -> list[ASTNode]:
        """Parse argument list: arg1, arg2, name=value, ..."""
        args: list[ASTNode] = []

        if self.current and self.current.type != TokenType.RPAREN:
            # Check for keyword arg at the start
            if self._parse_keyword_arg(args):
                pass  # keyword arg parsed
            else:
                args.append(self._expression())
            while self._match(TokenType.COMMA):
                if self.current and self.current.type == TokenType.RPAREN:
                    break
                # Check for keyword arg
                if not self._parse_keyword_arg(args):
                    args.append(self._expression())

        return args

    def _parse_keyword_arg(self, args: list[ASTNode]) -> bool:
        """Try to parse a keyword argument name=value. Returns True if parsed."""
        if (
            self.current
            and self.current.type == TokenType.IDENTIFIER
            and self._peek()
            and self._peek().type == TokenType.ASSIGN
        ):
            name = self._advance().value
            self._advance()  # skip =
            value = self._expression()
            kw = ASTNode(
                type=NodeType.IDENTIFIER,
                data={"name": name, "is_keyword": True},
            )
            kw.add_child(value)
            args.append(kw)
            return True
        return False
