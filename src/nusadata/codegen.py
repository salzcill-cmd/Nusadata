"""
NUSADATA Code Generator — Transpilasi AST ke Python

Modul ini bertanggung jawab untuk mengubah AST NUSADATA menjadi
kode Python 3.12+ yang valid dan efisien.

Pipeline transpilasi:
    Source Code (.nds) → [Lexer] → Tokens → [Parser] → AST → [Codegen] → Python
"""

from __future__ import annotations

from typing import Any

from nusadata.parser import ASTNode, NodeType


class CodegenError(Exception):
    """Error yang terjadi saat code generation."""

    def __init__(self, message: str, node: ASTNode | None = None) -> None:
        self.node = node
        if node:
            super().__init__(f"Codegen error di baris {node.line}: {message}")
        else:
            super().__init__(f"Codegen error: {message}")


# =============================================================================
# Built-in function mapping: NUSADATA → Python
# =============================================================================

BUILTIN_FUNCTIONS: dict[str, str] = {
    # Print & conversion
    "tampilin": "print",
    "angka": "int",
    "teks": "str",
    "desimal": "float",
    "bener_dari": "bool",
    "panjang": "len",
    "daftar": "list",
    "sekarang": "__import__('datetime').datetime.now",
    "format_rupiah": "__format_rupiah",
    # V9.0.0 Collection helpers
    "jumlah_kan": "sum",
    "maks_kan": "max",
    "min_kan": "min",
    "ada_semua": "all",
    "ada_salah": "any",
    "buat_set": "set",
}

# V9.0.0: Functions that need special code generation
_V9_SPECIAL_FUNCS = frozenset({
    "gabung_set", "iris_set", "selisih_set",
    "pilih", "kurangi",
    "rata_kan", "peta_dari", "kunci_dari", "nilai_dari", "pasangan",
    "ganti_teks", "potong_teks", "panjang_teks",
    "huruf_besar", "huruf_kecil", "trim_teks",
    "mulai_dengan2", "akhiri_dengan2", "mengandung2",
    "isi_ulang", "salin", "tambah_ke", "hapus_dari",
    "cari_indeks", "balikkan", "gandakan",
})

# DataFrame method mapping: NUSADATA → Pandas
DF_METHODS: dict[str, str] = {
    "rata_rata": "mean",
    "tengah": "median",
    "paling_banyak": "mode().iloc[0]",
    "sebaran": "std",
    "penyebaran": "var",
    "terkecil": "min",
    "terbesar": "max",
    "jumlah": "sum",
    "banyak": "count",
    "persentil": "quantile",
    "lima_baris_pertama": "head()",
    "info": "info()",
    "ringkasan": "describe()",
    "jumlah_baris": "__len__()",
    "jumlah_kolom": "__len__(columns)",
    "yang_kosong": "isnull().sum()",
    "yang_duplikat": "duplicated().sum()",
    "tipe_data": "dtypes",
}


class CodeGenerator:
    """
    Code generator untuk NUSADATA.

    Mengubah AST NUSADATA menjadi kode Python 3.12+ yang valid.

    Contoh penggunaan:
        from nusadata.lexer import NusaLexer
        from nusadata.parser import NusaParser
        from nusadata.codegen import CodeGenerator

        tokens = NusaLexer().tokenize('tampilin "Halo"')
        ast = NusaParser().parse(tokens)
        python_code = CodeGenerator().generate(ast)
    """

    def __init__(self) -> None:
        self._indent_level: int = 0
        self._imports: list[str] = []
        self._generated_code: list[str] = []
        self._needs_pandas: bool = False
        self._needs_matplotlib: bool = False

    def generate(self, ast: ASTNode) -> str:
        """
        Generate kode Python dari AST.

        Args:
            ast: Root AST node (PROGRAM)

        Returns:
            Kode Python yang valid

        Raises:
            CodegenError: Jika ada error saat code generation
        """
        self._indent_level = 0
        self._imports = []
        self._generated_code = []
        self._needs_pandas = False
        self._needs_matplotlib = False

        # Generate code for each statement
        for child in ast.children:
            code = self._generate_node(child)
            if code:
                self._generated_code.append(code)

        # Build final output
        all_code: list[str] = []

        # Add helper functions if needed
        if self._needs_pandas:
            self._imports.append("import pandas as pd")
            self._imports.append("import numpy as np")

        if self._needs_matplotlib:
            self._imports.append("import matplotlib.pyplot as plt")

        # Add math import if needed
        if any("math." in line for line in self._generated_code):
            self._imports.append("import math")

        # Add re import if needed
        if any("re.search" in line or "re.findall" in line for line in self._generated_code):
            self._imports.append("import re")

        # Add helper for format_rupiah if used
        if any("format_rupiah" in line for line in self._generated_code):
            all_code.append(
                "def __format_rupiah(value):\n"
                "    return f'Rp{int(value):,}'.replace(',', '.')"
            )
            all_code.append("")

        # Add helper for terbilang if used
        if any("__terbilang" in line for line in self._generated_code):
            all_code.append(
                "def __terbilang(n):\n"
                "    if n == 0: return 'nol'\n"
                "    satuan = ['','satu','dua','tiga','empat','lima','enam','tujuh','delapan','sembilan']\n"
                "    belasan = ['sepuluh','sebelas','dua belas','tiga belas','empat belas',\n"
                "               'lima belas','enam belas','tujuh belas','delapan belas','sembilan belas']\n"
                "    if n < 0: return 'negatif ' + __terbilang(-n)\n"
                "    if n < 10: return satuan[n]\n"
                "    if n < 20: return belasan[n - 10]\n"
                "    if n < 100: return satuan[n // 10] + ' puluh' + (' ' + satuan[n % 10] if n % 10 else '')\n"
                "    if n < 1000: return satuan[n // 100] + ' ratus' + (' ' + __terbilang(n % 100) if n % 100 else '')\n"
                "    if n < 1000000: return __terbilang(n // 1000) + ' ribu' + (' ' + __terbilang(n % 1000) if n % 1000 else '')\n"
                "    if n < 1000000000: return __terbilang(n // 1000000) + ' juta' + (' ' + __terbilang(n % 1000000) if n % 1000000 else '')\n"
                "    return __terbilang(n // 1000000000) + ' miliar' + (' ' + __terbilang(n % 1000000000) if n % 1000000000 else '')"
            )
            all_code.append("")

        # Add helper for hapus (delete) if used
        if any("__hapus" in line for line in self._generated_code):
            all_code.append(
                "def __hapus(path):\n"
                "    import os\n"
                "    if os.path.exists(path): os.remove(path)\n"
                "    else: raise FileNotFoundError(f'File tidak ditemukan: {path}')"
            )
            all_code.append("")

        # Add helper for simpan (save) if used
        if any("__simpan" in line for line in self._generated_code):
            all_code.append(
                "def __simpan(data, path):\n"
                "    import json\n"
                "    if hasattr(data, 'to_csv'): data.to_csv(path, index=False)\n"
                "    elif isinstance(data, (dict, list)): json.dump(data, open(path, 'w'))\n"
                "    else: open(path, 'w').write(str(data))"
            )
            all_code.append("")

        # Add helper for angka_romawi if used
        if any("__angka_romawi" in line for line in self._generated_code):
            all_code.append(
                "def __angka_romawi(n):\n"
                "    vals = [1000,900,500,400,100,90,50,40,10,9,5,4,1]\n"
                "    syms = ['M','CM','D','CD','C','XC','L','XL','X','IX','V','IV','I']\n"
                "    result = ''\n"
                "    for v, s in zip(vals, syms):\n"
                "        while n >= v:\n"
                "            result += s\n"
                "            n -= v\n"
                "    return result"
            )
            all_code.append("")

        # Add helper for acak_acakan if used
        if any("__acak_acakan" in line for line in self._generated_code):
            all_code.append(
                "def __acak_acakan(lst):\n"
                "    import random\n"
                "    result = list(lst)\n"
                "    random.shuffle(result)\n"
                "    return result"
            )
            all_code.append("")

        # Add imports
        if self._imports:
            all_code.extend(sorted(set(self._imports)))
            all_code.append("")

        all_code.extend(self._generated_code)

        return "\n".join(all_code)

    def _indent(self) -> str:
        """Return current indentation string."""
        return "    " * self._indent_level

    # =========================================================================
    # Node Generator Dispatcher
    # =========================================================================

    def _generate_node(self, node: ASTNode) -> str:
        """Generate code for a single AST node."""
        generators: dict[NodeType, Any] = {
            NodeType.PROGRAM: self._gen_program,
            NodeType.VARIABLE_DECL: self._gen_variable_decl,
            NodeType.CONSTANT_DECL: self._gen_constant_decl,
            NodeType.ASSIGNMENT: self._gen_assignment,
            NodeType.FUNCTION_DECL: self._gen_function_decl,
            NodeType.CLASS_DECL: self._gen_class_decl,
            NodeType.IF_STMT: self._gen_if_stmt,
            NodeType.ELIF_CLAUSE: self._gen_elif_clause,
            NodeType.ELSE_CLAUSE: self._gen_else_clause,
            NodeType.FOR_LOOP: self._gen_for_loop,
            NodeType.WHILE_LOOP: self._gen_while_loop,
            NodeType.FOREACH_LOOP: self._gen_foreach_loop,
            NodeType.BREAK_STMT: self._gen_break,
            NodeType.CONTINUE_STMT: self._gen_continue,
            NodeType.RETURN_STMT: self._gen_return,
            NodeType.BINARY_EXPR: self._gen_binary_expr,
            NodeType.UNARY_EXPR: self._gen_unary_expr,
            NodeType.LITERAL: self._gen_literal,
            NodeType.IDENTIFIER: self._gen_identifier,
            NodeType.FUNCTION_CALL: self._gen_function_call,
            NodeType.METHOD_CALL: self._gen_method_call,
            NodeType.ATTRIBUTE_ACCESS: self._gen_attribute_access,
            NodeType.INDEX_ACCESS: self._gen_index_access,
            NodeType.DATA_IMPORT: self._gen_data_import,
            NodeType.DATA_EXPORT: self._gen_data_export,
            NodeType.VISUALIZATION: self._gen_visualization,
            NodeType.TRY_STMT: self._gen_try_stmt,
            NodeType.EXPRESSION_STMT: self._gen_expression_stmt,
            NodeType.LIST_LITERAL: self._gen_list_literal,
            NodeType.LIST_COMP: self._gen_list_comp,
            NodeType.TERNARY: self._gen_ternary,
            NodeType.MATCH_CASE: self._gen_match_case,
            NodeType.DICT_LITERAL: self._gen_dict_literal,
            NodeType.TUPLE_LITERAL: self._gen_tuple_literal,
            NodeType.IMPORT_MODULE: self._gen_import_module,
            NodeType.IMPORT_PYTHON: self._gen_import_python,
            NodeType.DATABASE_CONNECT: self._gen_database_connect,
            NodeType.DATABASE_QUERY: self._gen_database_query,
            NodeType.DATABASE_DISCONNECT: self._gen_database_disconnect,
            NodeType.API_FETCH: self._gen_api_fetch,
            NodeType.API_SEND: self._gen_api_send,
            NodeType.WEB_SCRAPE: self._gen_web_scrape,
            NodeType.YIELD_STMT: self._gen_yield,
            NodeType.CONTEXT_MANAGER: self._gen_context_manager,
            NodeType.ENUM_DECL: self._gen_enum_decl,
            NodeType.TUPLE_UNPACK: self._gen_tuple_unpack,
            NodeType.RAISE_STMT: self._gen_raise,
            NodeType.DICT_COMP: self._gen_dict_comp,
            NodeType.SET_COMP: self._gen_set_comp,
            NodeType.DO_WHILE_LOOP: self._gen_do_while,
            NodeType.GLOBAL_STMT: self._gen_global,
            NodeType.NONLOCAL_STMT: self._gen_nonlocal,
            NodeType.SLICE: self._gen_slice,
            # V4.0.0
            NodeType.SLEEP_STMT: self._gen_sleep,
            NodeType.EXIT_STMT: self._gen_exit,
            NodeType.SWAP_STMT: self._gen_swap,
            NodeType.REPEAT_N_LOOP: self._gen_repeat_n,
            NodeType.CHECK_TYPE: self._gen_check_type,
            NodeType.NUKE_LITERAL: self._gen_nusantara_literal,
            NodeType.STR_JOIN: self._gen_str_join,
            NodeType.STR_SPLIT: self._gen_str_split,
            # V5.0.0
            NodeType.JIKA_MAKA: self._gen_jika_maka,
            NodeType.TIDAK_EXPR: self._gen_tidak_expr,
            NodeType.STRING_OP: self._gen_string_op,
            NodeType.NUKE_DATA: self._gen_nusantara_data,
            # V6.0.0
            NodeType.END_STMT: self._gen_end,
            NodeType.BEGIN_STMT: self._gen_begin,
            NodeType.INPUT_STMT: self._gen_input,
            NodeType.ASSERT_STMT: self._gen_assert_v6,
            NodeType.NUKE_MATH: self._gen_nusantara_math,
            NodeType.NUKE_LIST_OP: self._gen_nusantara_list_op,
            NodeType.NUKE_STR_OP2: self._gen_nusantara_str_op2,
            # V7.0.0
            NodeType.PIPE_EXPR: self._gen_pipe_expr,
            NodeType.FOR_RANGE: self._gen_for_range,
            NodeType.GUARD_STMT: self._gen_guard,
            NodeType.NUKE_DATA_V7: self._gen_nusantara_v7,
            NodeType.NUKE_MATH_V7: self._gen_math_v7,
            NodeType.FILE_OP: self._gen_file_op,
            NodeType.REGEX_OP: self._gen_regex_op,
            # V9.0.0
            NodeType.OPTIONAL_CHAIN: self._gen_optional_chain,
            NodeType.NULL_COALESCE: self._gen_null_coalesce,
            NodeType.SET_LITERAL: self._gen_set_literal,
            NodeType.ARROW_FUNC_EXPR: self._gen_arrow_func,
            NodeType.SPREAD_EXPR: self._gen_spread,
            NodeType.TERNARY_EXPR: self._gen_ternary,
            NodeType.YIELD_FROM_STMT: self._gen_yield_from,
        }

        generator = generators.get(node.type)
        if generator is None:
            raise CodegenError(f"Tipe node tidak didukung: {node.type.name}", node)

        return generator(node)

    # =========================================================================
    # Statement Generators
    # =========================================================================

    def _gen_program(self, node: ASTNode) -> str:
        lines = []
        for child in node.children:
            code = self._generate_node(child)
            if code:
                lines.append(code)
        return "\n\n".join(lines)

    def _gen_variable_decl(self, node: ASTNode) -> str:
        """punya name = expr → name = expr"""
        name = node.data["name"]
        if node.children and node.children[0].type == NodeType.FUNCTION_DECL and node.children[0].data.get("is_lambda"):
            # Lambda: generate with variable name
            func = node.children[0]
            params = func.data.get("params", [])
            param_str = ", ".join(p["name"] for p in params)
            if func.children and func.children[0].children:
                body_expr = self._generate_node(func.children[0].children[0])
                return f"{self._indent()}{name} = lambda {param_str}: {body_expr}"
            return f"{self._indent()}{name} = lambda {param_str}: None"
        value = self._generate_node(node.children[0]) if node.children else "None"
        return f"{self._indent()}{name} = {value}"

    def _gen_constant_decl(self, node: ASTNode) -> str:
        """konstanta NAME = expr → NAME = expr  (with comment)"""
        name = node.data["name"]
        value = self._generate_node(node.children[0]) if node.children else "None"
        return f"{self._indent()}# Konstanta\n{self._indent()}{name} = {value}"

    def _gen_assignment(self, node: ASTNode) -> str:
        """target op expr -> target op expr"""
        target = node.data["target"]
        operator = node.data["operator"]
        value = self._generate_node(node.children[0]) if node.children else "None"
        # Attribute assignment: obj.attr = value
        if target == "__attr__" and "attr_target" in node.data:
            target_str = self._generate_node(node.data["attr_target"])
            return f"{self._indent()}{target_str} {operator} {value}"
        # Index assignment: obj[idx] = value
        if target == "__index__" and "index_target" in node.data:
            target_str = self._generate_node(node.data["index_target"])
            return f"{self._indent()}{target_str} {operator} {value}"
        # Walrus operator needs parens: (name := value)
        if operator == ":=":
            return f"{self._indent()}({target} := {value})"
        return f"{self._indent()}{target} {operator} {value}"

    def _gen_function_decl(self, node: ASTNode) -> str:
        """aksi name(params): body → def name(params): body"""
        name = node.data["name"]
        params = node.data.get("params", [])
        is_lambda = node.data.get("is_lambda", False)
        decorators = node.data.get("decorators", [])

        if is_lambda:
            # Lambda: aksi(x): balikin expr → lambda x: expr
            param_parts = []
            for param in params:
                param_parts.append(param["name"])
            param_str = ", ".join(param_parts)
            # The body is a RETURN_STMT; extract the expression
            if node.children and node.children[0].children:
                body_expr = self._generate_node(node.children[0].children[0])
                return f"{self._indent()}{name} = lambda {param_str}: {body_expr}"
            return f"{self._indent()}{name} = lambda {param_str}: None"

        # Build parameter string
        param_parts = []
        for param in params:
            pname = param["name"]
            default = param.get("default")
            if default is not None:
                default_code = self._generate_node(default) if hasattr(default, "type") else repr(default)
                param_parts.append(f"{pname}={default_code}")
            else:
                param_parts.append(pname)
        param_str = ", ".join(param_parts)

        # Check if this is a generator (contains yield statements)
        is_generator = self._contains_yield(node.children)

        # Build function body
        self._indent_level += 1
        body_lines = []
        for child in node.children:
            code = self._generate_node(child)
            if code:
                body_lines.append(code)
        self._indent_level -= 1

        body = "\n".join(body_lines) if body_lines else f"{self._indent()}    pass"

        # Check if async
        is_async = node.data.get("is_async", False)
        func_keyword = "async def" if is_async else "def"

        # Generate decorators
        prefix = ""
        for deco in decorators:
            deco_code = self._generate_node(deco)
            prefix += f"{self._indent()}@{deco_code}\n"

        return f"{prefix}{self._indent()}{func_keyword} {name}({param_str}):\n{body}"

    def _gen_class_decl(self, node: ASTNode) -> str:
        """bentuk Name [dari Parent]: body → class Name(Parent): body"""
        name = node.data["name"]
        parent = node.data.get("parent")
        decorators = node.data.get("decorators", [])

        class_def = f"{self._indent()}class {name}({parent}):" if parent else f"{self._indent()}class {name}:"

        self._indent_level += 1
        body_lines = []
        for child in node.children:
            code = self._generate_node(child)
            if code:
                body_lines.append(code)
        self._indent_level -= 1

        body = "\n".join(body_lines) if body_lines else f"{self._indent()}    pass"

        # Generate decorators
        prefix = ""
        for deco in decorators:
            deco_code = self._generate_node(deco)
            prefix += f"{self._indent()}@{deco_code}\n"

        return f"{prefix}{class_def}\n{body}"

    def _gen_if_stmt(self, node: ASTNode) -> str:
        """kalo expr: body → if expr: body"""
        lines = []

        # First child is condition
        condition = self._generate_node(node.children[0])
        lines.append(f"{self._indent()}if {condition}:")

        # Generate body
        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            if child.type in (NodeType.ELIF_CLAUSE, NodeType.ELSE_CLAUSE):
                break
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        # Process elif/else
        for child in node.children[1:]:
            if child.type == NodeType.ELIF_CLAUSE:
                lines.append(self._gen_elif_clause(child))
            elif child.type == NodeType.ELSE_CLAUSE:
                lines.append(self._gen_else_clause(child))

        return "\n".join(lines)

    def _gen_elif_clause(self, node: ASTNode) -> str:
        """atau_kalo expr: body → elif expr: body"""
        lines = []
        condition = self._generate_node(node.children[0])
        lines.append(f"{self._indent()}elif {condition}:")

        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_else_clause(self, node: ASTNode) -> str:
        """kalo_gak: body → else: body"""
        lines = [f"{self._indent()}else:"]

        self._indent_level += 1
        body_started = False
        for child in node.children:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_for_loop(self, node: ASTNode) -> str:
        """ulang var dari start sampai end [step expr]: body → for var in range(start, end+1, step): body"""
        var_name = node.data["var_name"]

        start = self._generate_node(node.children[0])
        end = self._generate_node(node.children[1])

        # Check for step (3rd child if present and not a statement)
        step = None
        body_start = 2
        if len(node.children) > 2 and node.children[2].type in (
            NodeType.LITERAL, NodeType.IDENTIFIER, NodeType.BINARY_EXPR, NodeType.UNARY_EXPR,
        ):
            step = self._generate_node(node.children[2])
            body_start = 3

        # Build range: inclusive end → Python exclusive
        range_args = [start, f"({end}) + 1"]
        if step:
            range_args.append(step)

        lines = [f"{self._indent()}for {var_name} in range({', '.join(range_args)}):"]

        self._indent_level += 1
        body_started = False
        for child in node.children[body_start:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_while_loop(self, node: ASTNode) -> str:
        """ulang expr: body → while expr: body"""
        condition = self._generate_node(node.children[0])
        lines = [f"{self._indent()}while {condition}:"]

        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_foreach_loop(self, node: ASTNode) -> str:
        """setiap item dalam iterable: body → for item in iterable: body"""
        var_name = node.data["var_name"]
        iterable = self._generate_node(node.children[0])
        lines = [f"{self._indent()}for {var_name} in {iterable}:"]

        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_break(self, node: ASTNode) -> str:
        return f"{self._indent()}break"

    def _gen_continue(self, node: ASTNode) -> str:
        return f"{self._indent()}continue"

    def _gen_return(self, node: ASTNode) -> str:
        """balikin expr → return expr"""
        if node.children:
            value = self._generate_node(node.children[0])
            return f"{self._indent()}return {value}"
        return f"{self._indent()}return"

    # =========================================================================
    # Expression Generators
    # =========================================================================

    def _gen_binary_expr(self, node: ASTNode) -> str:
        """left op right → (left op right)"""
        operator = node.data["operator"]
        left = self._generate_node(node.children[0])
        right = self._generate_node(node.children[1])

        op_map = {"dan": "and", "atau": "or"}
        python_op = op_map.get(operator, operator)

        return f"({left} {python_op} {right})"

    def _gen_unary_expr(self, node: ASTNode) -> str:
        """-operand, bukan operand, atau await operand"""
        operator = node.data["operator"]
        operand = self._generate_node(node.children[0])
        if operator == "bukan":
            return f"not {operand}"
        if operator == "await":
            return f"await {operand}"
        return f"({operator}{operand})"

    def _gen_literal(self, node: ASTNode) -> str:
        value = node.data["value"]
        if value is None:
            return "None"
        if isinstance(value, bool):
            return "True" if value else "False"
        if isinstance(value, str):
            # Check for string interpolation: ${expr}
            if isinstance(value, str) and "${" in value:
                return self._gen_fstring(value)
            escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")
            return f'"{escaped}"'
        return repr(value)

    def _gen_fstring(self, value: str) -> str:
        import re
        def replace_expr(m):
            expr = m.group(1)
            # Replace NUSADATA builtins with Python equivalents
            for nds_name, py_name in BUILTIN_FUNCTIONS.items():
                expr = re.sub(r'\b' + nds_name + r'\b', py_name, expr)
            return '{' + expr + '}'
        fstr = re.sub(r'\$\{([^}]+)\}', replace_expr, value)
        return f'f"{fstr}"'

    def _gen_identifier(self, node: ASTNode) -> str:
        return node.data["name"]

    def _gen_function_call(self, node: ASTNode) -> str:
        """Function call with built-in mapping."""
        name = node.data["name"]

        # Generate arguments, handling keyword args properly
        arg_parts = []
        for child in node.children:
            if (
                child.type == NodeType.IDENTIFIER
                and child.data.get("is_keyword")
                and child.children
            ):
                # Keyword argument: name=value
                kw_name = child.data["name"]
                kw_value = self._generate_node(child.children[0])
                arg_parts.append(f"{kw_name}={kw_value}")
            else:
                arg_parts.append(self._generate_node(child))
        arg_str = ", ".join(arg_parts)

        # Map NUSADATA built-ins to Python
        python_name = BUILTIN_FUNCTIONS.get(name, name)

        # Special: print with separator support
        if name in ("tampilin", "print"):
            if len(arg_parts) == 1:
                return f"{self._indent()}print({arg_str})"
            # Multiple args → join with space
            return f"{self._indent()}print({arg_str}, sep=' ')"

        # V9.0.0 special functions
        if name in _V9_SPECIAL_FUNCS:
            return self._gen_v9_function(name, arg_parts)

        return f"{python_name}({arg_str})"

    def _gen_v9_function(self, name: str, args: list[str]) -> str:
        """Generate code for V9.0.0 special functions."""
        if name == "gabung_set":
            return f"{self._indent()}({args[0]} | {args[1]})" if len(args) == 2 else f"{self._indent()}set().union(*{args[0]})"
        if name == "iris_set":
            return f"{self._indent()}({args[0]} & {args[1]})" if len(args) == 2 else f"{self._indent()}set().intersection(*{args[0]})"
        if name == "selisih_set":
            return f"{self._indent()}({args[0]} - {args[1]})" if len(args) == 2 else f"{self._indent()}set().difference(*{args[0]})"
        if name == "pilih":
            return f"{self._indent()}list(map({args[1]}, {args[0]}))" if len(args) == 2 else f"{self._indent()}list(map({args[1]}, {args[0]}))"
        if name == "kurangi":
            init = args[2] if len(args) > 2 else "0"
            return f"{self._indent()}__import__('functools').reduce({args[1]}, {args[0]}, {init})"
        if name == "rata_kan":
            return f"{self._indent()}(sum({args[0]}) / len({args[0]}))" if len(args) == 1 else f"{self._indent()}sum({args[0]}) / len({args[0]})"
        if name == "peta_dari":
            return f"{self._indent()}dict(zip({args[0]}, {args[1]}))" if len(args) == 2 else f"{self._indent()}dict({args[0]})"
        if name == "kunci_dari":
            return f"{self._indent()}list({args[0]}.keys())"
        if name == "nilai_dari":
            return f"{self._indent()}list({args[0]}.values())"
        if name == "pasangan":
            return f"{self._indent()}list(zip({args[0]}, {args[1]}))"
        if name == "ganti_teks":
            return f"{self._indent()}{args[0]}.replace({args[1]}, {args[2]})"
        if name == "potong_teks":
            return f"{self._indent()}{args[0]}[{args[1]}:{args[2] if len(args) > 2 else ''}]"
        if name == "panjang_teks":
            return f"{self._indent()}len({args[0]})"
        if name == "huruf_besar":
            return f"{self._indent()}{args[0]}.upper()"
        if name == "huruf_kecil":
            return f"{self._indent()}{args[0]}.lower()"
        if name == "trim_teks":
            return f"{self._indent()}{args[0]}.strip()"
        if name == "mulai_dengan2":
            return f"{self._indent()}{args[0]}.startswith({args[1]})"
        if name == "akhiri_dengan2":
            return f"{self._indent()}{args[0]}.endswith({args[1]})"
        if name == "mengandung2":
            return f"{self._indent()}{args[1]} in {args[0]}"
        if name == "isi_ulang":
            return f"{self._indent()}({args[0]}.clear(), {args[0]})[-1]"
        if name == "salin":
            return f"{self._indent()}{args[0]}.copy()"
        if name == "tambah_ke":
            return f"{self._indent()}({args[0]}.append({args[1]}), {args[0]})[-1]"
        if name == "hapus_dari":
            return f"{self._indent()}({args[0]}.remove({args[1]}), {args[0]})[-1]"
        if name == "cari_indeks":
            return f"{self._indent()}{args[0]}.index({args[1]})"
        if name == "balikkan":
            return f"{self._indent()}list(reversed({args[0]}))"
        if name == "gandakan":
            return f"{self._indent()}{args[0]} * {args[1]}"
        # Fallback
        arg_str = ", ".join(args)
        return f"{self._indent()}{name}({arg_str})"

    def _gen_method_call(self, node: ASTNode) -> str:
        """obj.method(args) → obj.method(args) with mapping."""
        obj = self._generate_node(node.children[0])
        method = node.data["method"]

        args = [self._generate_node(child) for child in node.children[1:]]
        arg_str = ", ".join(args)

        # Map NUSADATA method names
        python_method = DF_METHODS.get(method, method)

        # Handle special cases — column access
        if method == "kolom":
            return f"{obj}[{arg_str}]"

        # Handle special cases — info & summary
        if method == "lima_baris_pertama":
            return f"{obj}.head()"
        if method == "info":
            return f"{obj}.info()"
        if method == "ringkasan":
            return f"{obj}.describe()"
        if method == "jumlah_baris":
            return f"len({obj})"
        if method == "jumlah_kolom":
            return f"len({obj}.columns)"
        if method == "yang_kosong":
            return f"{obj}.isnull().sum()"
        if method == "yang_duplikat":
            return f"{obj}.duplicated().sum()"
        if method == "tipe_data":
            return f"{obj}.dtypes"
        if method == "paling_banyak":
            return f"{obj}.mode().iloc[0] if not {obj}.mode().empty else None"
        if method == "korelasi":
            return f"{obj}.corr()"
        if method == "frekuensi":
            return f"{obj}.value_counts().to_dict()"
        if method == "frekuensi_silang":
            return f"{obj}.pd.crosstab({arg_str})" if arg_str else f"{obj}.corr()"
        if method == "persentase":
            return f"({obj}[{arg_str}].value_counts(normalize=True) * 100).to_dict()" if arg_str else f"{obj}.describe()"
        if method == "peta_korelasi":
            return f"{obj}.corr()"

        # Handle special cases — data operations: saring
        if method == "saring":
            # data.saring("harga", ">", 100000)
            parts = [self._generate_node(c) for c in node.children[1:]]
            if len(parts) == 3:
                col, op, val = parts
                op_map = {"==": "==", "!=": "!=", ">": ">", "<": "<", ">=": ">=", "<=": "<="}
                python_op = op_map.get(op.strip('"'), op)
                return f"{obj}[{obj}[{col}] {python_op} {val}]"
            elif len(parts) == 1:
                # boolean filter
                return f"{obj}[{parts[0]}]"
            return f"{obj}.query({arg_str})" if arg_str else f"{obj}"

        # Handle special cases — data operations: urutin
        if method == "urutin":
            parts = [self._generate_node(c) for c in node.children[1:]]
            if len(parts) >= 1:
                col = parts[0]
                ascending = "menurun" not in [p.strip('"') for p in parts[1:]] if len(parts) > 1 else True
                asc_str = "False" if not ascending else "True"
                return f"{obj}.sort_values({col}, ascending={asc_str})"
            return f"{obj}.sort_values()"

        # Handle special cases — data operations: kelompokin
        if method == "kelompokin":
            if arg_str:
                return f"{obj}.groupby({arg_str})"
            return f"{obj}.groupby"

        # Handle special cases — data operations: gabungin
        if method == "gabungin":
            if arg_str:
                return f"pd.merge({obj}, {arg_str})"
            return f"{obj}.merge()"

        # Handle special cases — data operations: bersihin
        if method == "bersihin":
            return f"{obj}.dropna()"

        # Handle special cases — data operations: buang_duplikat
        if method == "buang_duplikat":
            return f"{obj}.drop_duplicates()"

        # Handle special cases — data operations: ganti_nama
        if method == "ganti_nama":
            return f"{obj}.rename(columns={arg_str})" if arg_str else f"{obj}.rename()"

        # Handle special cases — data operations: buang_kolom
        if method == "buang_kolom":
            return f"{obj}.drop(columns={arg_str})" if arg_str else f"{obj}.dropna(axis=1)"

        # Handle special cases — data operations: ambil_kolom
        if method == "ambil_kolom":
            return f"{obj}[{arg_str}]" if arg_str else f"{obj}"

        # Handle special cases — data operations: rangkum
        if method == "rangkum":
            if arg_str:
                return f"{obj}.agg({arg_str})"
            return f"{obj}.agg('sum')"

        # Handle special cases — data operations: tambah_kolom
        if method == "tambah_kolom":
            # data.tambah_kolom "total" dari "harga" * "kuantitas"
            parts = [self._generate_node(c) for c in node.children[1:]]
            if len(parts) >= 2:
                col_name = parts[0]
                expr = " ".join(parts[1:])
                return f"{obj}[{col_name}] = {expr}"
            return f"{obj}[{arg_str}] = None" if arg_str else "pass"

        # Handle special cases — data operations: ganti_tipe
        if method == "ganti_tipe":
            return f"{obj}.astype({arg_str})" if arg_str else f"{obj}.astype('object')"

        # Handle special cases — data operations: cari_outlier
        if method == "cari_outlier":
            return f"{obj}[({obj}[{arg_str}] - {obj}[{arg_str}].mean()).abs() > 3 * {obj}[{arg_str}].std()]" if arg_str else f"{obj}.describe()"

        # Handle special cases — data operations: buang_outlier
        if method == "buang_outlier":
            if arg_str:
                return f"{obj}[({obj}[{arg_str}] - {obj}[{arg_str}].mean()).abs() <= 3 * {obj}[{arg_str}].std()]"
            return f"{obj}"

        # Handle special cases — data operations: kualitas
        if method == "kualitas":
            return f"{{'jumlah_baris': len({obj}), 'missing': {obj}.isnull().sum().to_dict(), 'duplikat': int({obj}.duplicated().sum()), 'tipe': {obj}.dtypes.astype(str).to_dict()}}"

        # Handle special cases — ML model operations
        if method == "latih":
            return f"{obj}.fit({arg_str})" if arg_str else f"{obj}.fit()"
        if method == "tebak":
            return f"{obj}.predict({arg_str})" if arg_str else f"{obj}.predict()"
        if method == "akurasi":
            return f"{obj}.score({arg_str})" if arg_str else f"{obj}.score()"
        if method == "label":
            return f"{obj}.labels_"
        if method == "pusat":
            return f"{obj}.cluster_centers_"

        # Default: use mapped method name
        # If method is in DF_METHODS (mapped), always call it with ()
        if method in DF_METHODS:
            if arg_str:
                return f"{obj}.{python_method}({arg_str})"
            return f"{obj}.{python_method}()"
        # METHOD_CALL always generates parentheses
        if arg_str:
            return f"{obj}.{python_method}({arg_str})"
        return f"{obj}.{python_method}()"

    def _gen_attribute_access(self, node: ASTNode) -> str:
        """obj.attr"""
        obj = self._generate_node(node.children[0])
        attr = node.data["attr"]

        # Check for special properties
        if attr == "jumlah_baris":
            return f"len({obj})"
        if attr == "jumlah_kolom":
            return f"len({obj}.columns)"

        return f"{obj}.{attr}"

    def _gen_index_access(self, node: ASTNode) -> str:
        """obj[index]"""
        obj = self._generate_node(node.children[0])
        index = self._generate_node(node.children[1])
        return f"{obj}[{index}]"

    def _gen_expression_stmt(self, node: ASTNode) -> str:
        if node.children:
            code = self._generate_node(node.children[0])
            if code.startswith(self._indent()):
                return code
            return f"{self._indent()}{code}"
        return ""

    def _gen_list_literal(self, node: ASTNode) -> str:
        elements = [self._generate_node(child) for child in node.children]
        return f"[{', '.join(elements)}]"

    def _gen_list_comp(self, node: ASTNode) -> str:
        # [expr untuk var dalam iterable] → [expr for var in iterable]
        # [expr untuk var dalam iterable kalau kondisi] → [expr for var in iterable if kondisi]
        var_name = node.data["var_name"]
        expr = self._generate_node(node.children[0])
        iterable = self._generate_node(node.children[1])
        if node.data.get("filter") and len(node.children) > 2:
            filter_code = self._generate_node(node.children[2])
            return f"[{expr} for {var_name} in {iterable} if {filter_code}]"
        return f"[{expr} for {var_name} in {iterable}]"

    def _gen_ternary(self, node: ASTNode) -> str:
        # kalo cond ? a : b -> a if cond else b
        cond = self._generate_node(node.children[0])
        true_val = self._generate_node(node.children[1])
        false_val = self._generate_node(node.children[2])
        return f"{true_val} if {cond} else {false_val}"

    def _gen_match_case(self, node: ASTNode) -> str:
        # cocokkan x: case1: ... case2: ...
        # -> match x:\n    case v1 if guard: ...\n    case v2: ...
        subject = self._generate_node(node.children[0])
        cases = node.data.get("cases", [])
        cur_indent = self._indent()
        lines = [f"{cur_indent}match {subject}:"]
        for case in cases:
            pattern = case["pattern"]
            body_stmts = case["body"]
            guard = case.get("guard")
            pattern_val = self._generate_node(pattern)
            case_indent = cur_indent + "    "
            body_indent = case_indent + "    "
            # Add guard if present
            if guard is not None:
                guard_val = self._generate_node(guard)
                lines.append(f"{case_indent}case {pattern_val} if {guard_val}:")
            else:
                lines.append(f"{case_indent}case {pattern_val}:")
            if isinstance(body_stmts, list):
                for stmt in body_stmts:
                    body_code = self._generate_node(stmt)
                    lines.append(f"{body_indent}{body_code}")
            elif body_stmts is not None:
                body_code = self._generate_node(body_stmts)
                lines.append(f"{body_indent}{body_code}")
        return "\n".join(lines)

    def _gen_dict_literal(self, node: ASTNode) -> str:
        pairs = []
        for i in range(0, len(node.children), 2):
            key = self._generate_node(node.children[i])
            val = self._generate_node(node.children[i + 1])
            pairs.append(f"{key}: {val}")
        return "{" + ", ".join(pairs) + "}"

    def _gen_tuple_literal(self, node: ASTNode) -> str:
        elements = [self._generate_node(child) for child in node.children]
        if len(elements) == 1:
            return f"({elements[0]},)"
        return f"({', '.join(elements)})"

    # =========================================================================
    # Data Operation Generators
    # =========================================================================

    def _gen_data_import(self, node: ASTNode) -> str:
        """masukin name dari source → name = pd.read_csv(source)"""
        name = node.data.get("name", "<inline>")
        source_type = node.data.get("source_type", "csv")
        source = self._generate_node(node.children[0]) if node.children else '""'

        self._needs_pandas = True

        if source_type == "csv":
            return f"{self._indent()}{name} = pd.read_csv({source})"
        elif source_type == "excel":
            return f"{self._indent()}{name} = pd.read_excel({source})"
        elif source_type == "json":
            return f"{self._indent()}{name} = pd.read_json({source})"
        else:
            return f"{self._indent()}{name} = pd.read_csv({source})"

    def _gen_data_export(self, node: ASTNode) -> str:
        """keluarin expr dari dest → expr.to_csv(dest, index=False)"""
        data = self._generate_node(node.children[0]) if node.children else "data"
        dest = self._generate_node(node.children[1]) if len(node.children) > 1 else '"output.csv"'

        self._needs_pandas = True

        return (
            f"{self._indent()}if hasattr({data}, 'to_csv'):\n"
            f"{self._indent()}    {data}.to_csv({dest}, index=False)\n"
            f"{self._indent()}else:\n"
            f"{self._indent()}    print({data})"
        )

    def _gen_visualization(self, node: ASTNode) -> str:
        """gambarrin data pakai "chart_type" → matplotlib code"""
        data = self._generate_node(node.children[0]) if node.children else "data"
        chart_type = node.data.get("chart_type", "batang")

        self._needs_matplotlib = True

        x_col = None
        y_col = None
        if len(node.children) > 1:
            x_col = self._generate_node(node.children[1])
        if len(node.children) > 2:
            y_col = self._generate_node(node.children[2])

        lines = [f"{self._indent()}fig, ax = plt.subplots()"]

        if chart_type == "batang" and x_col and y_col:
            lines.append(f"{self._indent()}ax.bar({data}[{x_col}], {data}[{y_col}])")
        elif chart_type == "garis" and x_col and y_col:
            lines.append(f"{self._indent()}ax.plot({data}[{x_col}], {data}[{y_col}])")
        elif chart_type == "lingkaran":
            pie_data = y_col or x_col
            if x_col and y_col:
                lines.append(f"{self._indent()}ax.pie({data}[{y_col}], labels={data}[{x_col}])")
            elif pie_data:
                lines.append(f"{self._indent()}ax.pie({data}[{pie_data}])")
        elif chart_type == "titik" and x_col and y_col:
            lines.append(f"{self._indent()}ax.scatter({data}[{x_col}], {data}[{y_col}])")
        elif chart_type == "histogram" and x_col:
            lines.append(f"{self._indent()}ax.hist({data}[{x_col}])")
        elif chart_type == "kotak" and x_col:
            lines.append(f"{self._indent()}ax.boxplot({data}[{x_col}])")
        else:
            lines.append(f"{self._indent()}# Chart type: {chart_type}")

        lines.append(f"{self._indent()}plt.tight_layout()")
        lines.append(f"{self._indent()}plt.show()")

        return "\n".join(lines)

    def _gen_try_stmt(self, node: ASTNode) -> str:
        """coba: body → try: body (with multiple catch support)"""
        lines = [f"{self._indent()}try:"]

        self._indent_level += 1
        body_started = False
        catch_clauses = []
        finally_clause = None

        for child in node.children:
            if child.type == NodeType.ELIF_CLAUSE:
                catch_clauses.append(child)
            elif child.type == NodeType.ELSE_CLAUSE:
                finally_clause = child
            else:
                code = self._generate_node(child)
                if code:
                    lines.append(code)
                    body_started = True

        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        # Multiple catch clauses
        for catch_clause in catch_clauses:
            catch_var = catch_clause.data.get("catch_var", "e")
            is_catch_all = catch_clause.data.get("is_catch_all", False)
            catch_condition = catch_clause.data.get("catch_condition")

            if is_catch_all:
                # Catch-all: except:
                lines.append(f"{self._indent()}except:")
            elif catch_condition:
                # Conditional catch: except ExceptionType as e if condition
                cond_code = self._generate_node(catch_condition)
                lines.append(f"{self._indent()}except Exception as {catch_var}:")
                self._indent_level += 1
                lines.append(f"{self._indent()}if not ({cond_code}): raise")
                self._indent_level -= 1
            else:
                # Regular catch: except ExceptionType as e
                lines.append(f"{self._indent()}except Exception as {catch_var}:")

            self._indent_level += 1
            catch_started = False
            for child in catch_clause.children:
                code = self._generate_node(child)
                if code:
                    lines.append(code)
                    catch_started = True
            if not catch_started:
                lines.append(f"{self._indent()}pass")
            self._indent_level -= 1

        # Finally clause
        if finally_clause:
            lines.append(f"{self._indent()}finally:")
            self._indent_level += 1
            for child in finally_clause.children:
                code = self._generate_node(child)
                if code:
                    lines.append(code)
            self._indent_level -= 1

        return "\n".join(lines)

    # =========================================================================
    # Import & Module Generators
    # =========================================================================

    def _gen_import_module(self, node: ASTNode) -> str:
        name = node.data["name"]
        alias = node.data.get("alias")
        is_from_import = node.data.get("is_from_import", False)
        imports = node.data.get("imports", None)

        module_map = {
            "nusadata.data": "import pandas as pd",
            "nusadata.stats": "import scipy.stats as stats",
            "nusadata.chart": "import matplotlib.pyplot as plt",
            "nusadata.ml": "import sklearn",
            "nusadata.clean": "import pandas as pd",
            "nusadata.db": "import sqlalchemy",
        }

        # Handle from import: pake name dari package
        if is_from_import and imports:
            imports_str = ", ".join(imports)
            return f"{self._indent()}from {name} import {imports_str}"

        if name in module_map:
            self._imports.append(module_map[name])
            return f"{self._indent()}# {name} imported"

        if alias:
            return f"{self._indent()}import {name} as {alias}"
        return f"{self._indent()}import {name}"

    def _gen_import_python(self, node: ASTNode) -> str:
        name = node.data["name"]
        alias = node.data.get("alias")
        if alias:
            return f"{self._indent()}import {name} as {alias}"
        return f"{self._indent()}import {name}"

    # =========================================================================
    # Database Generators
    # =========================================================================

    def _gen_database_connect(self, node: ASTNode) -> str:
        url = self._generate_node(node.children[0]) if node.children else '""'
        self._imports.append("from sqlalchemy import create_engine")
        return (
            f"{self._indent()}__db_engine = create_engine({url})\n"
            f"{self._indent()}__db_conn = __db_engine.connect()"
        )

    def _gen_database_query(self, node: ASTNode) -> str:
        query = self._generate_node(node.children[0]) if node.children else '""'
        self._needs_pandas = True
        self._imports.append("from sqlalchemy import text")
        return f"{self._indent()}pd.read_sql(text({query}), __db_engine)"

    def _gen_database_disconnect(self, node: ASTNode) -> str:
        return (
            f"{self._indent()}if '__db_conn' in dir():\n"
            f"{self._indent()}    __db_conn.close()\n"
            f"{self._indent()}if '__db_engine' in dir():\n"
            f"{self._indent()}    __db_engine.dispose()"
        )

    # =========================================================================
    # API / Web Generators
    # =========================================================================

    def _gen_api_fetch(self, node: ASTNode) -> str:
        """ambil dari URL → requests.get(url).json()"""
        url = self._generate_node(node.children[0]) if node.children else '""'
        self._imports.append("import httpx")
        options = self._generate_node(node.children[1]) if len(node.children) > 1 else None
        if options:
            return (
                f"{self._indent()}__api_client = httpx.Client(timeout=30.0)\n"
                f"{self._indent()}__api_resp = __api_client.get({url}, headers={options})\n"
                f"{self._indent()}__api_resp.raise_for_status()\n"
                f"{self._indent()}__api_data = __api_resp.json() if 'json' in __api_resp.headers.get('content-type', '') else __api_resp.text\n"
                f"{self._indent()}__api_client.close()"
            )
        return (
            f"{self._indent()}__api_client = httpx.Client(timeout=30.0)\n"
            f"{self._indent()}__api_resp = __api_client.get({url})\n"
            f"{self._indent()}__api_resp.raise_for_status()\n"
            f"{self._indent()}__api_data = __api_resp.json() if 'json' in __api_resp.headers.get('content-type', '') else __api_resp.text\n"
            f"{self._indent()}__api_client.close()"
        )

    def _gen_api_send(self, node: ASTNode) -> str:
        """kirim ke URL dengan body → requests.post(url, json=body)"""
        url = self._generate_node(node.children[0]) if node.children else '""'
        method = node.data.get("method", "POST")
        self._imports.append("import httpx")
        body = self._generate_node(node.children[1]) if len(node.children) > 1 else None
        if body:
            return (
                f"{self._indent()}__api_client = httpx.Client(timeout=30.0)\n"
                f"{self._indent()}__api_resp = __api_client.{method.lower()}({url}, json={body})\n"
                f"{self._indent()}__api_resp.raise_for_status()\n"
                f"{self._indent()}__api_data = __api_resp.json() if 'json' in __api_resp.headers.get('content-type', '') else __api_resp.text\n"
                f"{self._indent()}__api_client.close()"
            )
        return (
            f"{self._indent()}__api_client = httpx.Client(timeout=30.0)\n"
            f"{self._indent()}__api_resp = __api_client.{method.lower()}({url})\n"
            f"{self._indent()}__api_resp.raise_for_status()\n"
            f"{self._indent()}__api_data = __api_resp.json() if 'json' in __api_resp.headers.get('content-type', '') else __api_resp.text\n"
            f"{self._indent()}__api_client.close()"
        )

    def _gen_web_scrape(self, node: ASTNode) -> str:
        """ambil dari web URL → scrape web page"""
        url = self._generate_node(node.children[0]) if node.children else '""'
        self._imports.append("import httpx")
        self._imports.append("from bs4 import BeautifulSoup")
        options = self._generate_node(node.children[1]) if len(node.children) > 1 else None
        lines = [
            f"{self._indent()}__web_client = httpx.Client(timeout=30.0)",
            f"{self._indent()}__web_resp = __web_client.get({url})",
            f"{self._indent()}__web_resp.raise_for_status()",
            f"{self._indent()}__web_soup = BeautifulSoup(__web_resp.text, 'html.parser')",
            f"{self._indent()}__web_client.close()",
        ]
        if options:
            lines.append(f"{self._indent()}__web_data = __web_soup.select({options})")
        else:
            lines.append(f"{self._indent()}__web_data = __web_resp.text")
        return "\n".join(lines)

    # =========================================================================
    # V3 Feature Generators
    # =========================================================================

    def _contains_yield(self, children: list[ASTNode]) -> bool:
        """Check if any child node is a yield statement."""
        for child in children:
            if hasattr(child, 'type') and child.type == NodeType.YIELD_STMT:
                return True
        return False

    def _gen_yield(self, node: ASTNode) -> str:
        """hasilkan expr → yield expr"""
        if node.children:
            value = self._generate_node(node.children[0])
            return f"{self._indent()}yield {value}"
        return f"{self._indent()}yield"

    def _gen_yield_from(self, node: ASTNode) -> str:
        """hasilkan_dari iterable → yield from iterable"""
        iterable = self._generate_node(node.children[0]) if node.children else "[]"
        return f"{self._indent()}yield from {iterable}"

    def _gen_context_manager(self, node: ASTNode) -> str:
        """pakai expr sebagai var: body → with expr as var: body"""
        ctx_expr = self._generate_node(node.children[0])
        var_name = node.data.get("var_name")

        if var_name:
            lines = [f"{self._indent()}with {ctx_expr} as {var_name}:"]
        else:
            lines = [f"{self._indent()}with {ctx_expr}:"]

        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_enum_decl(self, node: ASTNode) -> str:
        """jenis MyEnum: ... → class MyEnum(Enum): ..."""
        name = node.data["name"]
        members = node.data.get("members", [])
        decorators = node.data.get("decorators", [])

        self._imports.append("from enum import Enum")

        # Generate decorators
        prefix = ""
        for deco in decorators:
            deco_code = self._generate_node(deco)
            prefix += f"{self._indent()}@{deco_code}\n"

        lines = [f"{prefix}{self._indent()}class {name}(Enum):"]

        self._indent_level += 1
        if members:
            for member in members:
                member_name = member["name"]
                if member["value"] is not None:
                    member_val = self._generate_node(member["value"])
                    lines.append(f"{self._indent()}{member_name} = {member_val}")
                else:
                    lines.append(f"{self._indent()}{member_name} = auto()")
            # Add auto import if any member has no value
            if any(m["value"] is None for m in members):
                self._imports.append("from enum import auto")
        else:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_tuple_unpack(self, node: ASTNode) -> str:
        """punya (a, b) = expr → a, b = expr
        punya a, b = expr → a, b = expr"""
        names = node.data["names"]
        value = self._generate_node(node.children[0]) if node.children else "None"
        names_str = ", ".join(names)
        return f"{self._indent()}{names_str} = {value}"

    # =========================================================================
    # V3.0.0 Feature Generators
    # =========================================================================

    def _gen_raise(self, node: ASTNode) -> str:
        """lempar expr [dari cause] → raise expr [from cause]"""
        if node.children:
            value = self._generate_node(node.children[0])
            cause = node.data.get("cause")
            if cause:
                cause_code = self._generate_node(cause)
                return f"{self._indent()}raise {value} from {cause_code}"
            return f"{self._indent()}raise {value}"
        return f"{self._indent()}raise"

    def _gen_dict_comp(self, node: ASTNode) -> str:
        """{k: v untuk k, v dalam iterable} → {k: v for k, v in iterable}"""
        var_names = node.data.get("var_names", [])
        var_str = ", ".join(var_names) if len(var_names) > 1 else (var_names[0] if var_names else "_")
        key_expr = self._generate_node(node.children[0])
        val_expr = self._generate_node(node.children[1])
        iterable = self._generate_node(node.children[2])
        if node.data.get("filter") and len(node.children) > 3:
            filter_code = self._generate_node(node.children[3])
            return f"{{{key_expr}: {val_expr} for {var_str} in {iterable} if {filter_code}}}"
        return f"{{{key_expr}: {val_expr} for {var_str} in {iterable}}}"

    def _gen_set_comp(self, node: ASTNode) -> str:
        """{expr untuk var dalam iterable} → {expr for var in iterable}"""
        var_name = node.data["var_name"]
        expr = self._generate_node(node.children[0])
        iterable = self._generate_node(node.children[1])
        if node.data.get("filter") and len(node.children) > 2:
            filter_code = self._generate_node(node.children[2])
            return f"{{{expr} for {var_name} in {iterable} if {filter_code}}}"
        return f"{{{expr} for {var_name} in {iterable}}}"

    def _gen_do_while(self, node: ASTNode) -> str:
        """ulang: body kalau condition → while True: body; if not condition: break"""
        condition = self._generate_node(node.children[0])
        lines = [f"{self._indent()}while True:"]

        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")

        # Add condition check
        lines.append(f"{self._indent()}if not ({condition}):")
        self._indent_level += 1
        lines.append(f"{self._indent()}break")
        self._indent_level -= 1
        self._indent_level -= 1

        return "\n".join(lines)

    def _gen_global(self, node: ASTNode) -> str:
        """global variabel → global variabel"""
        names = node.data["names"]
        return f"{self._indent()}global {', '.join(names)}"

    def _gen_nonlocal(self, node: ASTNode) -> str:
        """nonlokal variabel → nonlocal variabel"""
        names = node.data["names"]
        return f"{self._indent()}nonlocal {', '.join(names)}"

    def _gen_slice(self, node: ASTNode) -> str:
        """obj[start:end:step] → obj[start:end:step]"""
        obj = self._generate_node(node.children[0])
        parts = []
        for child in node.children[1:]:
            if child is None:
                parts.append("")
            elif child.type == NodeType.LITERAL and child.data.get("value") is None:
                parts.append("")  # Empty slice part
            else:
                parts.append(self._generate_node(child))
        slice_str = ":".join(parts)
        return f"{obj}[{slice_str}]"

    # =========================================================================
    # V4.0.0 Feature Generators
    # =========================================================================

    def _gen_sleep(self, node: ASTNode) -> str:
        """tunggu N → time.sleep(N)"""
        self._imports.append("import time")
        value = self._generate_node(node.children[0]) if node.children else "0"
        return f"{self._indent()}time.sleep({value})"

    def _gen_exit(self, node: ASTNode) -> str:
        """keluar [code] → sys.exit(code)"""
        self._imports.append("import sys")
        if node.children:
            code = self._generate_node(node.children[0])
            return f"{self._indent()}sys.exit({code})"
        return f"{self._indent()}sys.exit()"

    def _gen_swap(self, node: ASTNode) -> str:
        """tukar a dan b → a, b = b, a"""
        names = node.data["names"]
        swapped = ", ".join(reversed(names))
        return f"{self._indent()}{', '.join(names)} = {swapped}"

    def _gen_repeat_n(self, node: ASTNode) -> str:
        """ulang N kali: body → for _ in range(N): body"""
        count = self._generate_node(node.children[0])
        lines = [f"{self._indent()}for _ in range({count}):"]
        self._indent_level += 1
        body_started = False
        for child in node.children[1:]:
            code = self._generate_node(child)
            if code:
                lines.append(code)
                body_started = True
        if not body_started:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1
        return "\n".join(lines)

    def _gen_check_type(self, node: ASTNode) -> str:
        """cek tipe expr → type(expr).__name__"""
        expr = self._generate_node(node.children[0]) if node.children else "None"
        return f"type({expr}).__name__"

    def _gen_nusantara_literal(self, node: ASTNode) -> str:
        """Nusantara built-in functions"""
        func = node.data["func"]

        if func == "terbilang":
            if node.children:
                expr = self._generate_node(node.children[0])
                return f"__terbilang({expr})"
            return "__terbilang"

        if func == "rupiah":
            if node.children:
                expr = self._generate_node(node.children[0])
                return f"__format_rupiah({expr})"
            return "__format_rupiah"

        if func == "tanggal_sekarang":
            self._imports.append("import datetime")
            return "datetime.datetime.now().strftime('%d %B %Y')"

        if func == "hari_ini":
            self._imports.append("import datetime")
            return "['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'][datetime.datetime.now().weekday()]"

        if func == "bulan_ini":
            self._imports.append("import datetime")
            return "['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'][datetime.datetime.now().month - 1]"

        if func == "waktu_sekarang":
            self._imports.append("import datetime")
            return "datetime.datetime.now().strftime('%H:%M:%S')"

        if func == "sapaan":
            self._imports.append("import datetime")
            return "('Selamat pagi' if datetime.datetime.now().hour < 11 else 'Selamat siang' if datetime.datetime.now().hour < 15 else 'Selamat sore' if datetime.datetime.now().hour < 18 else 'Selamat malam')"

        if func == "acak":
            self._imports.append("import random")
            if node.children:
                args = [self._generate_node(c) for c in node.children]
                if len(args) == 1:
                    return f"random.randint(1, {args[0]})"
                return f"random.randint({', '.join(args)})"
            return "random.random()"

        if func == "provinsi":
            return (
                "['Aceh','Sumatera Utara','Sumatera Barat','Riau','Jambi','Sumatera Selatan',"
                "'Bengkulu','Lampung','Kep. Bangka Belitung','Kep. Riau','DKI Jakarta',"
                "'Jawa Barat','Jawa Tengah','DI Yogyakarta','Jawa Timur','Banten',"
                "'Bali','Nusa Tenggara Barat','Nusa Tenggara Timur','Kalimantan Barat',"
                "'Kalimantan Tengah','Kalimantan Selatan','Kalimantan Timur','Kalimantan Utara',"
                "'Sulawesi Utara','Sulawesi Tengah','Sulawesi Selatan','Sulawesi Tenggara',"
                "'Gorontalo','Sulawesi Barat','Maluku','Maluku Utara','Papua Barat','Papua']"
            )

        return f"{func}()"

    def _gen_str_join(self, node: ASTNode) -> str:
        """gabung_teks(list, sep) → sep.join(list)"""
        args = [self._generate_node(c) for c in node.children]
        if len(args) == 2:
            return f"{args[1]}.join({args[0]})"
        if len(args) == 1:
            return f"''.join({args[0]})"
        return "''.join([])"

    def _gen_str_split(self, node: ASTNode) -> str:
        """pisah_teks(teks, delimiter) → teks.split(delimiter)"""
        args = [self._generate_node(c) for c in node.children]
        if len(args) == 2:
            return f"{args[0]}.split({args[1]})"
        if len(args) == 1:
            return f"{args[0]}.split()"
        return ""

    # =========================================================================
    # V5.0.0 Feature Generators
    # =========================================================================

    def _gen_jika_maka(self, node: ASTNode) -> str:
        """jika expr maka stmt → if expr: stmt"""
        condition = self._generate_node(node.children[0])
        lines = [f"{self._indent()}if {condition}:"]
        self._indent_level += 1
        if len(node.children) > 1:
            code = self._generate_node(node.children[1])
            lines.append(code)
        else:
            lines.append(f"{self._indent()}pass")
        self._indent_level -= 1
        return "\n".join(lines)

    def _gen_tidak_expr(self, node: ASTNode) -> str:
        """tidak expr → not expr"""
        expr = self._generate_node(node.children[0])
        return f"not {expr}"

    def _gen_string_op(self, node: ASTNode) -> str:
        """String operation functions"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]

        if func == "pencarian" and len(args) == 2:
            # pencarian(teks, pola) → teks.find(pola)
            return f"{args[0]}.find({args[1]})"
        if func == "hitung_jumlah" and len(args) == 2:
            # hitung(teks, sub) → teks.count(sub)
            return f"{args[0]}.count({args[1]})"
        if func == "gabung_list" and len(args) == 2:
            # gabung(list1, list2) → list1 + list2
            return f"{args[0]} + {args[1]}"
        if func == "balik" and len(args) == 1:
            # balik(list) → list[::-1] or reversed(list)
            return f"{args[0]}[::-1]"
        if func == "potong_teks" and len(args) >= 1:
            # potong(teks) → teks.strip()
            if len(args) == 1:
                return f"{args[0]}.strip()"
            return f"{args[0]}.strip({args[1]})"
        if func == "ubah_teks" and len(args) == 3:
            # ubah(teks, lama, baru) → teks.replace(lama, baru)
            return f"{args[0]}.replace({args[1]}, {args[2]})"
        if func == "mengandung" and len(args) == 2:
            # mengandung(teks, sub) → sub in teks
            return f"{args[1]} in {args[0]}"
        if func == "dimulai_dengan" and len(args) == 2:
            # dimulai(teks, prefix) → teks.startswith(prefix)
            return f"{args[0]}.startswith({args[1]})"
        if func == "diakhiri_dengan" and len(args) == 2:
            # diakhiri(teks, suffix) → teks.endswith(suffix)
            return f"{args[0]}.endswith({args[1]})"
        if func == "kecilkan" and len(args) == 1:
            # kecilkan(teks) → teks.lower()
            return f"{args[0]}.lower()"
        if func == "besarkan" and len(args) == 1:
            # besarkan(teks) → teks.upper()
            return f"{args[0]}.upper()"
        return f"{func}({', '.join(args)})"

    def _gen_nusantara_data(self, node: ASTNode) -> str:
        """Nusantara data functions"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]

        if func == "hari_libur":
            return (
                "{'1 Januari': 'Tahun Baru', '17 Agustus': 'Hari Kemerdekaan', '25 Desember': 'Natal', "
                "'1 Mei': 'Hari Buruh', '1 Juni': 'Hari Lahir Pancasila', '15 Agustus': 'Isra Miraj', "
                "'22 Desember': 'Maulid Nabi', '25 Januari': 'Tahun Baru Imlek', '29 Maret': 'Nyepi', "
                "'10 April': 'Waisak', '1 Mei': 'Kenaikan Isa Almasih', '29 Juni': 'Idul Adha', "
                "'30 Juni': 'Tahun Baru Islam', '17 Agustus': 'HUT RI'}"
            )
        if func == "provinsi_detail":
            return (
                "{'Aceh': {'ibu_kota': 'Banda Aceh', 'populasi': 5.3}, "
                "'Sumatera Utara': {'ibu_kota': 'Medan', 'populasi': 14.8}, "
                "'Sumatera Barat': {'ibu_kota': 'Padang', 'populasi': 5.5}, "
                "'Riau': {'ibu_kota': 'Pekanbaru', 'populasi': 6.8}, "
                "'Jambi': {'ibu_kota': 'Jambi', 'populasi': 3.6}, "
                "'Sumatera Selatan': {'ibu_kota': 'Palembang', 'populasi': 8.4}, "
                "'Bengkulu': {'ibu_kota': 'Bengkulu', 'populasi': 2.0}, "
                "'Lampung': {'ibu_kota': 'Bandar Lampung', 'populasi': 9.0}, "
                "'Kep. Bangka Belitung': {'ibu_kota': 'Pangkal Pinang', 'populasi': 1.5}, "
                "'Kep. Riau': {'ibu_kota': 'Tanjung Pinang', 'populasi': 2.1}, "
                "'DKI Jakarta': {'ibu_kota': 'Jakarta', 'populasi': 11.2}, "
                "'Jawa Barat': {'ibu_kota': 'Bandung', 'populasi': 49.9}, "
                "'Jawa Tengah': {'ibu_kota': 'Semarang', 'populasi': 37.0}, "
                "'DI Yogyakarta': {'ibu_kota': 'Yogyakarta', 'populasi': 3.8}, "
                "'Jawa Timur': {'ibu_kota': 'Surabaya', 'populasi': 40.7}, "
                "'Banten': {'ibu_kota': 'Serang', 'populasi': 12.7}, "
                "'Bali': {'ibu_kota': 'Denpasar', 'populasi': 4.3}, "
                "'Nusa Tenggara Barat': {'ibu_kota': 'Mataram', 'populasi': 5.3}, "
                "'Nusa Tenggara Timur': {'ibu_kota': 'Kupang', 'populasi': 5.6}, "
                "'Kalimantan Barat': {'ibu_kota': 'Pontianak', 'populasi': 5.4}, "
                "'Kalimantan Tengah': {'ibu_kota': 'Palangkaraya', 'populasi': 2.7}, "
                "'Kalimantan Selatan': {'ibu_kota': 'Banjarmasin', 'populasi': 4.1}, "
                "'Kalimantan Timur': {'ibu_kota': 'Samarinda', 'populasi': 3.8}, "
                "'Kalimantan Utara': {'ibu_kota': 'Tanjung Selor', 'populasi': 0.7}, "
                "'Sulawesi Utara': {'ibu_kota': 'Manado', 'populasi': 2.6}, "
                "'Sulawesi Tengah': {'ibu_kota': 'Palu', 'populasi': 2.9}, "
                "'Sulawesi Selatan': {'ibu_kota': 'Makassar', 'populasi': 9.1}, "
                "'Sulawesi Tenggara': {'ibu_kota': 'Kendari', 'populasi': 2.6}, "
                "'Gorontalo': {'ibu_kota': 'Gorontalo', 'populasi': 1.2}, "
                "'Sulawesi Barat': {'ibu_kota': 'Mamuju', 'populasi': 1.4}, "
                "'Maluku': {'ibu_kota': 'Ambon', 'populasi': 1.9}, "
                "'Maluku Utara': {'ibu_kota': 'Sofifi', 'populasi': 1.3}, "
                "'Papua Barat': {'ibu_kota': 'Manokwari', 'populasi': 1.1}, "
                "'Papua': {'ibu_kota': 'Jayapura', 'populasi': 4.3}}"
            )
        if func == "format_indo" and args:
            # format_indo(angka) → format angka gaya Indonesia (titik)
            return f"f'{{int({args[0]}):,}}'.replace(',', '.')"
        if func == "bulan_indo":
            return "['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember']"
        if func == "hari_indo":
            return "['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu']"
        if func == "angka_romawi" and args:
            # angka_romawi(angka) → Roman numerals
            return f"__angka_romawi({args[0]})"
        # V6: Nusantara culture data
        if func == "pulau":
            return "['Sumatera','Jawa','Kalimantan','Sulawesi','Papua','Bali','Nusa Tenggara','Maluku']"
        if func == "suku":
            return "['Jawa','Sunda','Madura','Minangkabau','Batak','Bugis','Aceh','Balinese','Papuan','Dayak','Banjar','Sasak','Makassar','Cirebon','Betawi']"
        if func == "bahasa_daerah":
            return "['Jawa','Sunda','Madura','Minangkabau','Batak','Bugis','Aceh','Balinese','Papuan','Dayak','Banjar','Sasak','Makassar','Cirebon','Betawi','Manado','Ambon','Toraja','Rejang','Melayu']"
        if func == "makanan_khas":
            return "{'Jawa': 'Rendang', 'Sunda': 'Nasi Timbel', 'Bali': 'Babi Guling', 'Padang': 'Rendang', 'Makassar': 'Coto Makassar', 'Manado': 'Tinutuan', 'Palembang': 'Pempek', 'Medan': 'Bika Ambon', 'Betawi': 'Kerak Telor', 'Solo': 'Selat Solo'}"
        if func == "senjata":
            return "['Keris (Jawa)', 'Rencong (Aceh)', 'Kujang (Sunda)', 'Badik (Bugis/Makassar)', 'Mandau (Dayak)', 'Kalewang (Toraja)', 'Sumpit (Dayak)']"
        if func == "tarian":
            return "['Tari Kecak (Bali)', 'Tari Saman (Aceh)', 'Tari Tor-Tor (Batak)', 'Tari Piring (Minang)', 'Tari Jaipong (Sunda)', 'Tari Gambyong (Jawa)', 'Tari Legong (Bali)', 'Tari Ratoh Jaroe (Aceh)', 'Tari Kolintang (Manado)']"
        if func == "budaya":
            return "{'Upacara': ['Tabuh Rah (Bali)', 'Rambu Solo (Toraja)', 'Etnis Kubu'], 'Arsitektur': ['Rumah Joglo (Jawa)', 'Rumah Gadang (Minang)', 'Tongkonan (Toraja)'], 'Seni': ['Batik (Jawa)', 'Tenun Ikat (NTT)', 'Songket (Sumatera)']}"
        if func == "lagu_daerah":
            return "{'Jawa': ['Gambang Kromong', 'Cublak-cublak Suweng'], 'Sunda': ['Es Lilin', 'Ampar-ampar Pisang'], 'Bali': ['Bunga Sandat', 'Janger'], 'Aceh': ['Bungong Seulanga', 'Peumulia Jamee'], 'Minang': ['Anak Daro', 'Pileuleuyang'], 'Batak': ['Anak Medan', 'Sigulempong']}"
        return f"{func}()"

    # =========================================================================
    # V6.0.0 Feature Generators
    # =========================================================================

    def _gen_end(self, node: ASTNode) -> str:
        """selesai → sys.exit()"""
        self._imports.append("import sys")
        return f"{self._indent()}sys.exit()"

    def _gen_begin(self, node: ASTNode) -> str:
        """mulai → pass (section marker)"""
        return f"{self._indent()}pass  # mulai"

    def _gen_input(self, node: ASTNode) -> str:
        """masukan "prompt" → input("prompt")"""
        if node.children:
            prompt = self._generate_node(node.children[0])
            return f"input({prompt})"
        return "input()"

    def _gen_assert_v6(self, node: ASTNode) -> str:
        """apa_benar expr [msg] → assert expr [msg]"""
        expr = self._generate_node(node.children[0])
        if len(node.children) > 1:
            msg = self._generate_node(node.children[1])
            return f"{self._indent()}assert {expr}, {msg}"
        return f"{self._indent()}assert {expr}"

    def _gen_nusantara_math(self, node: ASTNode) -> str:
        """Math operations"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "pangkat" and len(args) == 2:
            return f"{args[0]} ** {args[1]}"
        if func == "akar" and args:
            self._imports.append("import math")
            return f"math.sqrt({args[0]})"
        if func == "modulo" and len(args) == 2:
            return f"{args[0]} % {args[1]}"
        if func == "mutlak" and args:
            self._imports.append("import math")
            return f"abs({args[0]})"
        if func == "bulatkan" and args:
            if len(args) == 2:
                return f"round({args[0]}, {args[1]})"
            return f"round({args[0]})"
        if func == "maksimum" and args:
            return f"max({', '.join(args)})"
        if func == "minimum" and args:
            return f"min({', '.join(args)})"
        return f"{func}({', '.join(args)})"

    def _gen_nusantara_list_op(self, node: ASTNode) -> str:
        """List operations"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "urutkan" and args:
            if len(args) == 2:
                return f"sorted({args[0]}, key=lambda x: x[{args[1]}])"
            return f"sorted({args[0]})"
        if func == "acak_acakan" and args:
            self._imports.append("import random")
            return f"__acak_acakan({args[0]})"
        if func == "hapus_duplikat" and args:
            return f"list(dict.fromkeys({args[0]}))"
        if func == "gabungkan" and len(args) >= 2:
            return f"[item for sublist in {args[0]} for item in sublist]"
        if func == "sisipkan" and len(args) == 3:
            return f"{args[0]}.insert({args[1]}, {args[2]})"
        if func == "hitung_elemen" and args:
            return f"len({args[0]})"
        return f"{func}({', '.join(args)})"

    def _gen_nusantara_str_op2(self, node: ASTNode) -> str:
        """String operations V6"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "potongan" and len(args) == 3:
            return f"{args[0]}[{args[1]}:{args[2]}]"
        if func == "potongan" and len(args) == 2:
            return f"{args[0]}[{args[1]}:]"
        if func == "ganti_semua" and len(args) == 3:
            return f"{args[0]}.replace({args[1]}, {args[2]})"
        if func == "mulai_dengan" and len(args) == 2:
            return f"{args[0]}.startswith({args[1]})"
        if func == "akhiri_dengan" and len(args) == 2:
            return f"{args[0]}.endswith({args[1]})"
        return f"{func}({', '.join(args)})"

    # =========================================================================
    # V7.0.0 Generators
    # =========================================================================

    def _gen_pipe_expr(self, node: ASTNode) -> str:
        """Pipe operator: expr |> func(args) → func(expr, args)"""
        left = self._generate_node(node.children[0])
        right = node.children[1]
        if right.type == NodeType.FUNCTION_CALL:
            # Insert left as first argument
            func_name = right.data["name"]
            args = [self._generate_node(c) for c in right.children]
            all_args = [left] + args
            return f"{func_name}({', '.join(all_args)})"
        elif right.type == NodeType.NUKE_LIST_OP:
            # List op like urutkan(), acak_acakan() — insert left as first arg
            func = right.data["func"]
            func_map = {"urutkan": "sorted", "acak_acakan": "__acak_acakan",
                        "hapus_duplikat": "list", "hitung_elemen": "len"}
            py_func = func_map.get(func, func)
            if func == "hapus_duplikat":
                return f"list(dict.fromkeys({left}))"
            if func == "hitung_elemen":
                return f"len({left})"
            return f"{py_func}({left})"
        elif right.type == NodeType.METHOD_CALL:
            # left |> obj.method(args) → obj.method(left, args)
            obj = self._generate_node(right.children[0]) if right.children else right.data.get("obj", "")
            method = right.data["method"]
            args = [self._generate_node(c) for c in right.children[1:]] if len(right.children) > 1 else []
            all_args = [left] + args
            return f"{obj}.{method}({', '.join(all_args)})"
        else:
            # Simple pipe: left |> right → right(left)
            right_code = self._generate_node(right)
            return f"{right_code}({left})"

    def _gen_for_range(self, node: ASTNode) -> str:
        """untuk i dari start sampai end [step s]: body → for i in range(start, end[, s]): body"""
        var_name = node.data["var_name"]
        has_step = node.data.get("has_step", False)
        start = self._generate_node(node.children[0])
        end = self._generate_node(node.children[1])
        body_start = 3 if has_step else 2
        step = self._generate_node(node.children[2]) if has_step else None
        body = node.children[body_start:] if body_start < len(node.children) else []

        if step:
            range_str = f"range({start}, {end}, {step})"
        else:
            range_str = f"range({start}, {end})"

        self._indent_level += 1
        body_lines = []
        for child in body:
            code = self._generate_node(child)
            if code:
                body_lines.append(code)
        self._indent_level -= 1

        indent = self._indent()
        body_code = chr(10).join(body_lines) if body_lines else f"{indent}    pass"
        return f"{indent}for {var_name} in {range_str}:{chr(10)}{body_code}"

    def _gen_guard(self, node: ASTNode) -> str:
        """kalau tidak kondisi lanjutkan → if not cond: continue"""
        cond = self._generate_node(node.children[0])
        return f"{self._indent()}if not ({cond}): continue"

    def _gen_nusantara_v7(self, node: ASTNode) -> str:
        """Nusantara V7+ data: mata_uang/pahlawan/etc + V8 data processing"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "mata_uang":
            return "{'IDR': 'Rupiah', 'USD': 'Dollar', 'EUR': 'Euro', 'GBP': 'Pound Sterling', 'JPY': 'Yen', 'SGD': 'Dollar Singapura', 'MYR': 'Ringgit Malaysia', 'AUD': 'Dollar Australia', 'CNY': 'Yuan', 'KRW': 'Won', 'SAR': 'Riyal Saudi', 'AED': 'Dirham Uni Emirat'}"
        if func == "pahlawan":
            return "['Soekarno', 'Mohammad Hatta', 'Diponegoro', 'Tuanku Imam Bonjol', 'Frans Kaisiepo', 'R.A. Kartini', 'Bung Tomo', 'Cut Nyak Dien', 'Sisingamangaraja XII', 'Martha Christina Tiahahu', 'Imam Bonjol', 'Pattimura', 'Sultan Ageng Tirtayasa', 'Ki Hajar Dewantara', 'Jenderal Soedirman']"
        if func == "tokoh_bangsa":
            return "{'Penemu': 'Ki Hajar Dewantara', 'Pendidikan': 'R.A. Kartini', 'Kepahlawanan': 'Jenderal Soedirman', 'Sastrawan': 'Pramoedya Ananta Toer', 'Musik': 'Ismail Marzuki', 'Sains': 'BJ Habibie', 'Olahraga': 'Toni Kroos', 'Film': 'Garin Nugroho', 'Teknologi': 'Onno W. Purbo'}"
        if func == "bahasa_pemrograman":
            return "{'NUSADATA': 'Bahasa Data Nusantara', 'Python': 'Diciptakan oleh Guido van Rossum', 'JavaScript': 'Diciptakan oleh Brendan Eich', 'Java': 'Diciptakan oleh James Gosling', 'C': 'Diciptakan oleh Dennis Ritchie', 'Go': 'Diciptakan oleh Google', 'Rust': 'Diciptakan oleh Mozilla', 'Swift': 'Diciptakan oleh Apple', 'Kotlin': 'Diciptakan oleh JetBrains', 'TypeScript': 'Diciptakan oleh Microsoft'}"
        if func == "pulau_nusantara":
            return "{'Sumatera': 580000, 'Jawa': 128000, 'Kalimantan': 743000, 'Sulawesi': 189000, 'Papua': 420000, 'Bali': 5600, 'Nusa Tenggara': 48000, 'Maluku': 74000}"
        if func == "provinsi_lengkap":
            return "{'Aceh': {'ibu_kota': 'Banda Aceh', 'pulau': 'Sumatera'}, 'Sumatera Utara': {'ibu_kota': 'Medan', 'pulau': 'Sumatera'}, 'Sumatera Barat': {'ibu_kota': 'Padang', 'pulau': 'Sumatera'}, 'Riau': {'ibu_kota': 'Pekanbaru', 'pulau': 'Sumatera'}, 'Jambi': {'ibu_kota': 'Jambi', 'pulau': 'Sumatera'}, 'Sumatera Selatan': {'ibu_kota': 'Palembang', 'pulau': 'Sumatera'}, 'Bengkulu': {'ibu_kota': 'Bengkulu', 'pulau': 'Sumatera'}, 'Lampung': {'ibu_kota': 'Bandar Lampung', 'pulau': 'Sumatera'}, 'DKI Jakarta': {'ibu_kota': 'Jakarta', 'pulau': 'Jawa'}, 'Jawa Barat': {'ibu_kota': 'Bandung', 'pulau': 'Jawa'}, 'Jawa Tengah': {'ibu_kota': 'Semarang', 'pulau': 'Jawa'}, 'DI Yogyakarta': {'ibu_kota': 'Yogyakarta', 'pulau': 'Jawa'}, 'Jawa Timur': {'ibu_kota': 'Surabaya', 'pulau': 'Jawa'}, 'Banten': {'ibu_kota': 'Serang', 'pulau': 'Jawa'}, 'Bali': {'ibu_kota': 'Denpasar', 'pulau': 'Bali'}, 'NTB': {'ibu_kota': 'Mataram', 'pulau': 'Nusa Tenggara'}, 'NTT': {'ibu_kota': 'Kupang', 'pulau': 'Nusa Tenggara'}, 'Papua Barat': {'ibu_kota': 'Manokwari', 'pulau': 'Papua'}, 'Papua': {'ibu_kota': 'Jayapura', 'pulau': 'Papua'}}"
        if func == "suku_bangsa":
            return "{'Jawa': 40, 'Sunda': 15, 'Madura': 7, 'Minangkabau': 4, 'Batak': 4, 'Bugis': 3, 'Aceh': 3, 'Balinese': 3, 'Papuan': 3, 'Dayak': 3, 'Banjar': 2, 'Sasak': 2, 'Makassar': 2, 'Cirebon': 1, 'Betawi': 1}"
        if func == "tarian_tradisional":
            return "{'Tari Kecak': 'Bali', 'Tari Saman': 'Aceh', 'Tari Tor-Tor': 'Batak', 'Tari Piring': 'Minang', 'Tari Jaipong': 'Sunda', 'Tari Gambyong': 'Jawa', 'Tari Legong': 'Bali', 'Tari Ratoh Jaroe': 'Aceh', 'Tari Kolintang': 'Manado', 'Tari Merak': 'Sunda', 'Tari Gending Sriwijaya': 'Palembang'}"
        if func == "makanan_nusantara":
            return "{'Rendang': 'Padang', 'Nasi Goreng': 'Jawa', 'Sate': 'Jawa', 'Gudeg': 'Yogyakarta', 'Pempek': 'Palembang', 'Coto Makassar': 'Makassar', 'Tinutuan': 'Manado', 'Babi Guling': 'Bali', 'Ayam Betutu': 'Bali', 'Kerak Telor': 'Jakarta', 'Bika Ambon': 'Medan', 'Papeda': 'Papua/Maluku', 'Lontong Balap': 'Surabaya', 'Rawon': 'Surabaya', 'Martabak': 'Betawi'}"
        # === V8: Comprehensive Nusantara Data ===
        if func == "gunung":
            return "[{'nama': 'Puncak Jaya', 'tinggi': 4884, 'pulau': 'Papua'}, {'nama': 'Kerinci', 'tinggi': 3805, 'pulau': 'Sumatera'}, {'nama': 'Rinjani', 'tinggi': 3726, 'pulau': 'Lombok'}, {'nama': 'Semeru', 'tinggi': 3676, 'pulau': 'Jawa'}, {'nama': 'Sukarno', 'tinggi': 3025, 'pulau': 'Sulawesi'}, {'nama': 'Merbabu', 'tinggi': 3145, 'pulau': 'Jawa'}, {'nama': 'Arjuno', 'tinggi': 3339, 'pulau': 'Jawa'}, {'nama': 'Slamet', 'tinggi': 3428, 'pulau': 'Jawa'}, {'nama': 'Lawu', 'tinggi': 3265, 'pulau': 'Jawa'}, {'nama': 'Dempo', 'tinggi': 3173, 'pulau': 'Sumatera'}, {'nama': 'Bukit Raya', 'tinggi': 2278, 'pulau': 'Kalimantan'}, {'nama': 'Binaiya', 'tinggi': 3027, 'pulau': 'Maluku'}, {'nama': 'Tambora', 'tinggi': 2850, 'pulau': 'Sumbawa'}, {'nama': 'Tangkuban Parahu', 'tinggi': 2084, 'pulau': 'Jawa'}, {'nama': 'Kelimutu', 'tinggi': 1639, 'pulau': 'Flores'}]"
        if func == "sungai":
            return "[{'nama': 'Kapuas', 'panjang': 1143, 'pulau': 'Kalimantan'}, {'nama': 'Mahakam', 'panjang': 920, 'pulau': 'Kalimantan'}, {'nama': 'Barito', 'panjang': 900, 'pulau': 'Kalimantan'}, {'nama': 'Musi', 'panjang': 750, 'pulau': 'Sumatera'}, {'nama': 'Batanghari', 'panjang': 800, 'pulau': 'Sumatera'}, {'nama': 'Solo', 'panjang': 600, 'pulau': 'Jawa'}, {'nama': 'Brantas', 'panjang': 320, 'pulau': 'Jawa'}, {'nama': 'Progo', 'panjang': 200, 'pulau': 'Jawa'}, {'nama': 'Mamberamo', 'panjang': 670, 'pulau': 'Papua'}, {'nama': 'Rajang', 'panjang': 563, 'pulau': 'Sulawesi'}]"
        if func == "danau":
            return "[{'nama': 'Toba', 'luas': 1130, 'pulau': 'Sumatera'}, {'nama': 'Matano', 'luas': 160, 'pulau': 'Sulawesi'}, {'nama': 'Poso', 'luas': 150, 'pulau': 'Sulawesi'}, {'nama': 'Sentani', 'luas': 104, 'pulau': 'Papua'}, {'nama': 'Towuti', 'luas': 56, 'pulau': 'Sulawesi'}, {'nama': 'Singkarak', 'luas': 108, 'pulau': 'Sumatera'}, {'nama': 'Maninjau', 'luas': 100, 'pulau': 'Sumatera'}, {'nama': 'Batur', 'luas': 16, 'pulau': 'Bali'}, {'nama': 'Kerinci', 'luas': 7, 'pulau': 'Jambi'}, {'nama': 'Segara Anak', 'luas': 10, 'pulau': 'Lombok'}]"
        if func == "pantai":
            return "[{'nama': 'Kuta', 'lokasi': 'Bali', 'terkenal': 'Selancar'}, {'nama': 'Nusa Dua', 'lokasi': 'Bali', 'terkenal': 'Resort'}, {'nama': 'Tanah Lot', 'lokasi': 'Bali', 'terkenal': 'Pura Laut'}, {'nama': 'Parangtritis', 'lokasi': 'Yogyakarta', 'terkenal': 'Mitos Ratu Kidul'}, {'nama': 'Carita', 'lokasi': 'Banten', 'terkenal': 'Snorkeling'}, {'nama': 'Pandawa', 'lokasi': 'Bali', 'terkenal': 'Karang'}, {'nama': 'Sanur', 'lokasi': 'Bali', 'terkenal': 'Sunrise'}, {'nama': 'Ora', 'lokasi': 'Maluku', 'terkenal': 'Air Jernih'}, {'nama': 'Nihiwatu', 'lokasi': 'NTT', 'terkenal': 'Selancar Ekstrem'}, {'nama': 'Klayar', 'lokasi': 'Jawa Timur', 'terkenal': 'Seruling Laut'}, {'nama': 'Benteng', 'lokasi': 'Makassar', 'terkenal': 'Benteng Penjuru'}, {'nama': 'Losari', 'lokasi': 'Makassar', 'terkenal': 'Sunset'}, {'nama': 'Ancol', 'lokasi': 'Jakarta', 'terkenal': 'Taman Hiburan'}, {'nama': 'Pelabuhan Ratu', 'lokasi': 'Jawa Barat', 'terkenal': 'Selancar'}, {'nama': 'Tabuhan', 'lokasi': 'Banyuwangi', 'terkenal': 'Pulau Kecil'}]"
        if func == "taman_nasional":
            return "[{'nama': 'Komodo', 'lokasi': 'NTT', 'luas_km2': 1733}, {'nama': 'Leuser', 'lokasi': 'Aceh/Sumut', 'luas_km2': 9500}, {'nama': 'Ujung Kulon', 'lokasi': 'Banten', 'luas_km2': 1206}, {'nama': 'Bunaken', 'lokasi': 'Sulut', 'luas_km2': 890}, {'nama': 'Lorentz', 'lokasi': 'Papua', 'luas_km2': 25056}, {'nama': 'Rinjani', 'lokasi': 'NTB', 'luas_km2': 413}, {'nama': 'Bromo Tengger Semeru', 'lokasi': 'Jawa Timur', 'luas_km2': 503}, {'nama': 'Kerinci Seblat', 'lokasi': 'Sumatera', 'luas_km2': 13791}, {'nama': 'Baluran', 'lokasi': 'Jawa Timur', 'luas_km2': 250}, {'nama': 'Tanjung Puting', 'lokasi': 'Kalimantan', 'luas_km2': 4150}]"
        if func == "kerajaan":
            return "[{'nama': 'Sriwijaya', 'masa': '7-13 M', 'pusat': 'Palembang'}, {'nama': 'Majapahit', 'masa': '1293-1527', 'pusat': 'Trowulan'}, {'nama': 'Mataram Islam', 'masa': '1587-1755', 'pusat': 'Yogyakarta'}, {'nama': 'Demak', 'masa': '1475-1554', 'pusat': 'Demak'}, {'nama': 'Pajajaran', 'masa': '1333-1579', 'pusat': 'Bogor'}, {'nama': 'Singasari', 'masa': '1222-1292', 'pusat': 'Malang'}, {'nama': 'Kutai', 'masa': '400 M', 'pusat': 'Kalimantan'}, {'nama': 'Tarumanagara', 'masa': '358-669', 'pusat': 'Jawa Barat'}, {'nama': 'Gowa-Tallo', 'masa': '1300-1900', 'pusat': 'Makassar'}, {'nama': 'Aceh', 'masa': '1496-1903', 'pusat': 'Banda Aceh'}, {'nama': 'Ternate', 'masa': '1257-1914', 'pusat': 'Maluku'}, {'nama': 'Bone', 'masa': '1300-sekarang', 'pusat': 'Sulawesi Selatan'}]"
        if func == "universitas":
            return "[{'nama': 'UI', 'kota': 'Jakarta', 'didirikan': 1950}, {'nama': 'UGM', 'kota': 'Yogyakarta', 'didirikan': 1949}, {'nama': 'ITB', 'kota': 'Bandung', 'didirikan': 1920}, {'nama': 'IPB', 'kota': 'Bogor', 'didirikan': 1963}, {'nama': 'ITS', 'kota': 'Surabaya', 'didirikan': 1960}, {'nama': 'UGM', 'kota': 'Yogyakarta', 'didirikan': 1949}, {'nama': 'Unair', 'kota': 'Surabaya', 'didirikan': 1954}, {'nama': 'Undip', 'kota': 'Semarang', 'didirikan': 1957}, {'nama': 'Unhas', 'kota': 'Makassar', 'didirikan': 1956}, {'nama': 'Unpad', 'kota': 'Bandung', 'didirikan': 1957}]"
        if func == "liga":
            return "[{'nama': 'Persib', 'kota': 'Bandung', ' stadion': 'Gelora Bandung'}, {'nama': 'Arema', 'kota': 'Malang', 'stadion': 'Kanjuruhan'}, {'nama': 'Persebaya', 'kota': 'Surabaya', 'stadion': 'Gelora Bung Tomo'}, {'nama': 'Persija', 'kota': 'Jakarta', 'stadion': 'Gelora Bung Karno'}, {'nama': 'Bali United', 'kota': 'Bali', 'stadion': 'Kapten I Wayan Dipta'}, {'nama': 'Madura United', 'kota': 'Pamekasan', 'stadion': 'Ratu Pamelingan'}, {'nama': 'PSM', 'kota': 'Makassar', 'stadion': 'Andi Mattalatta'}, {'nama': 'Borneo FC', 'kota': 'Samarinda', 'stadion': 'Segiri'}, {'nama': 'Tira Persikabo', 'kota': 'Bogor', 'stadion': 'Pakansari'}, {'nama': 'Barito Putera', 'kota': 'Banjarmasin', 'stadion': 'Demang Lehman'}]"
        if func == "maskapai":
            return "[{'nama': 'Garuda Indonesia', 'kode': 'GA', 'didirikan': 1949}, {'nama': 'Lion Air', 'kode': 'JT', 'didirikan': 1999}, {'nama': 'Batik Air', 'kode': 'ID', 'didirikan': 2013}, {'nama': 'Sriwijaya Air', 'kode': 'SJ', 'didirikan': 2003}, {'nama': 'Super Air Jet', 'kode': 'SJ', 'didirikan': 2021}, {'nama': 'Citilink', 'kode': 'QG', 'didirikan': 2001}, {'nama': 'Nam Air', 'kode': 'IN', 'didirikan': 2013}, {'nama': 'Pelita Air', 'kode': 'IP', 'didirikan': 1963}, {'nama': 'TransNusa', 'kode': '8B', 'didirikan': 2005}, {'nama': 'Kalstar Aviation', 'kode': 'KS', 'didirikan': 1997}]"
        if func == "ekspor":
            return "[{'komoditas': 'CPO (Minyak Sawit)', 'nilai_miliar_usd': 18.6, 'pasar': 'India/China'}, {'komoditas': 'Batubara', 'nilai_miliar_usd': 32.7, 'pasar': 'China/India'}, {'komoditas': 'Nikel', 'nilai_miliar_usd': 4.3, 'pasar': 'China/Jepang'}, {'komoditas': 'Karet', 'nilai_miliar_usd': 4.0, 'pasar': 'China/Amerika'}, {'komoditas': 'Pupuk Urea', 'nilai_miliar_usd': 3.2, 'pasar': 'India/Bangladesh'}, {'komoditas': 'Timah', 'nilai_miliar_usd': 2.1, 'pasar': 'China/Eropa'}, {'komoditas': 'Kakao', 'nilai_miliar_usd': 1.2, 'pasar': 'Amerika/Eropa'}, {'komoditas': 'Kopi', 'nilai_miliar_usd': 1.0, 'pasar': 'Amerika/Eropa/Jepang'}, {'komoditas': 'Laut (Ikan)', 'nilai_miliar_usd': 5.6, 'pasar': 'Jepang/China/AS'}, {'komoditas': 'Kelapa', 'nilai_miliar_usd': 1.4, 'pasar': 'China/Philippines'}]"
        if func == "flora":
            return "[{'nama': 'Rafflesia Arnoldii', 'asal': 'Sumatera', 'kategori': 'Bunga terbesar'}, {'nama': 'Amorphophallus Titanum', 'asal': 'Sumatera', 'kategori': 'Bunga tertinggi'}, {'nama': 'Putri Malu', 'asal': 'Jawa', 'kategori': 'Tumbuhan sensitif'}, {'nama': 'Sengon', 'asal': 'Jawa', 'kategori': 'Pohon ekonomis'}, {'nama': 'Meranti', 'asal': 'Kalimantan', 'kategori': 'Kayu komersial'}, {'nama': 'Rotan', 'asal': 'Kalimantan', 'kategori': 'Tumbuhan serat'}, {'nama': 'Teh', 'asal': 'Jawa/Sumatera', 'kategori': 'Tanaman perkebunan'}, {'nama': 'Kopi', 'asal': 'Sumatera/Jawa', 'kategori': 'Tanaman perkebunan'}, {'nama': 'Cengkeh', 'asal': 'Maluku', 'kategori': 'Rempah'}, {'nama': 'Pala', 'asal': 'Maluku', 'kategori': 'Rempah'}, {'nama': 'Kemenyan', 'asal': 'Sumatera', 'kategori': 'Getah wangi'}, {'nama': 'Jati', 'asal': 'Jawa', 'kategori': 'Kayu berharga'}, {'nama': 'Bambu', 'asal': 'Seluruh Indonesia', 'kategori': 'Tumbuhan serbaguna'}, {'nama': 'Sagu', 'asal': 'Papua/Maluku', 'kategori': 'Sumber karbohidrat'}, {'nama': 'Durian', 'asal': 'Kalimantan/Sumatera', 'kategori': 'Buah eksotis'}]"
        if func == "fauna":
            return "[{'nama': 'Orangutan', 'asal': 'Kalimantan/Sumatera', 'status': 'Kritis'}, {'nama': 'Harimau Sumatera', 'asal': 'Sumatera', 'status': 'Kritis'}, {'nama': 'Badak Jawa', 'asal': 'Jawa', 'status': 'Kritis'}, {'nama': 'Komodo', 'asal': 'NTT', 'status': 'Rentan'}, {'nama': 'Anoa', 'asal': 'Sulawesi', 'status': 'Rentan'}, {'nama': 'Babirusa', 'asal': 'Sulawesi', 'status': 'Rentan'}, {'nama': 'Cendrawasih', 'asal': 'Papua', 'status': 'Am'}, {'nama': 'Jalak Bali', 'asal': 'Bali', 'status': 'Kritis'}, {'nama': 'Elang Jawa', 'asal': 'Jawa', 'status': 'Terancam'}, {'nama': 'Kuskus', 'asal': 'Papua', 'status': 'Am'}, {'nama': 'Tarsius', 'asal': 'Sulawesi', 'status': 'Am'}, {'nama': 'Bekantan', 'asal': 'Kalimantan', 'status': 'Rentan'}, {'nama': 'Pesut Mahakam', 'asal': 'Kalimantan', 'status': 'Kritis'}, {'nama': 'Penyu Hijau', 'asal': 'Jawa/Nusa Tenggara', 'status': 'Terancam'}, {'nama': 'Buaya Muara', 'asal': 'Kalimantan/Sumatera', 'status': 'Terancam'}]"
        if func == "penemuan":
            return "[{'nama': 'Kompas', 'penemu': 'Hadinoto', 'tahun': 'Abad ke-2'}, {'nama': 'Candi Borobudur', 'penemu': 'Dinasti Syailendra', 'tahun': '800 M'}, {'nama': 'Keris', 'penemu': 'Jawa Kuno', 'tahun': 'Abad ke-9'}, {'nama': 'Tari Kecak', 'penemu': 'I Wayan Limbak', 'tahun': 1930}, {'nama': 'Tari Saman', 'penemu': 'Syekh Saman', 'tahun': 'Abad ke-14'}, {'nama': 'Batik', 'penemu': 'Jawa', 'tahun': 'Abad ke-6'}, {'nama': 'Roket RI-X', 'penemu': 'LAPAN', 'tahun': 2007}, {'nama': 'Garuda Khatulistiwa', 'penemu': 'BPPT', 'tahun': 1996}]"
        # === V8.5: Extended Nusantara Data ===
        if func == "kota_besar":
            return "[{'nama': 'Jakarta', 'populasi': 11253, 'provinsi': 'DKI Jakarta'}, {'nama': 'Surabaya', 'populasi': 2874, 'provinsi': 'Jawa Timur'}, {'nama': 'Bandung', 'populasi': 2575, 'provinsi': 'Jawa Barat'}, {'nama': 'Medan', 'populasi': 2435, 'provinsi': 'Sumatera Utara'}, {'nama': 'Semarang', 'populasi': 1703, 'provinsi': 'Jawa Tengah'}, {'nama': 'Makassar', 'populasi': 1524, 'provinsi': 'Sulawesi Selatan'}, {'nama': 'Palembang', 'populasi': 1708, 'provinsi': 'Sumatera Selatan'}, {'nama': 'Tangerang', 'populasi': 1855, 'provinsi': 'Banten'}, {'nama': 'Depok', 'populasi': 2056, 'provinsi': 'Jawa Barat'}, {'nama': 'Yogyakarta', 'populasi': 423, 'provinsi': 'DI Yogyakarta'}, {'nama': 'Malang', 'populasi': 866, 'provinsi': 'Jawa Timur'}, {'nama': 'Bogor', 'populasi': 1138, 'provinsi': 'Jawa Barat'}, {'nama': 'Denpasar', 'populasi': 931, 'provinsi': 'Bali'}, {'nama': 'Manado', 'populasi': 451, 'provinsi': 'Sulawesi Utara'}, {'nama': 'Padang', 'populasi': 908, 'provinsi': 'Sumatera Barat'}, {'nama': 'Banjarmasin', 'populasi': 657, 'provinsi': 'Kalimantan Selatan'}, {'nama': 'Pontianak', 'populasi': 658, 'provinsi': 'Kalimantan Barat'}, {'nama': 'Samarinda', 'populasi': 842, 'provinsi': 'Kalimantan Timur'}, {'nama': 'Jayapura', 'populasi': 404, 'provinsi': 'Papua'}, {'nama': 'Bali (Denpasar)', 'populasi': 931, 'provinsi': 'Bali'}]"
        if func == "alat_musik":
            return "[{'nama': 'Gamelan', 'asal': 'Jawa', 'jenis': 'Perkusi'}, {'nama': 'Angklung', 'asal': 'Sunda', 'jenis': 'Bambu'}, {'nama': 'Sasando', 'asal': 'NTT', 'jenis': 'Petik'}, {'nama': 'Kolintang', 'asal': 'Manado', 'jenis': 'Perkusi'}, {'nama': 'Kecapi', 'asal': 'Sunda', 'jenis': 'Petik'}, {'nama': 'Suling', 'asal': 'Jawa', 'jenis': 'Tiup'}, {'nama': 'Rebab', 'asal': 'Jawa', 'jenis': 'Gesek'}, {'nama': 'Bonang', 'asal': 'Jawa', 'jenis': 'Perkusi'}, {'nama': 'Saron', 'asal': 'Jawa', 'jenis': 'Perkusi'}, {'nama': 'Gong', 'asal': 'Jawa', 'jenis': 'Perkusi'}, {'nama': 'Talempong', 'asal': 'Minang', 'jenis': 'Perkusi'}, {'nama': 'Hasapi', 'asal': 'Batak', 'jenis': 'Petik'}, {'nama': 'Serunai', 'asal': 'Aceh', 'jenis': 'Tiup'}, {'nama': 'Arumba', 'asal': 'Sunda', 'jenis': 'Perkusi'}, {'nama': 'Tifa', 'asal': 'Papua', 'jenis': 'Perkusi'}]"
        if func == "kain_tradisional":
            return "[{'nama': 'Batik', 'asal': 'Jawa', 'motif': 'Geometris/Flora'}, {'nama': 'Songket', 'asal': 'Sumatera', 'motif': 'Bunga Emas'}, {'nama': 'Tenun Ikat', 'asal': 'NTT', 'motif': 'Geometris'}, {'nama': 'Ulos', 'asal': 'Batak', 'motif': 'Simbol Adat'}, {'nama': 'Tenun Sutra', 'asal': 'Kalimantan', 'motif': 'Dayak'}, {'nama': 'Lurik', 'asal': 'Jawa', 'motif': 'Garis'}, {'nama': 'Gringsing', 'asal': 'Bali', 'motif': 'Catur'}, {'nama': 'Sasirangan', 'asal': 'Kalimantan', 'motif': 'Cuat/Warna'}, {'nama': 'Balendong', 'asal': 'NTB', 'motif': 'Pundi'}, {'nama': 'Motif Mega Mendung', 'asal': 'Cirebon', 'motif': 'Awan'}, {'nama': 'Batik Parang', 'asal': 'Yogyakarta', 'motif': 'Gelombang'}, {'nama': 'Batik Kawung', 'asal': 'Solo', 'motif': 'Buah'}, {'nama': 'Songket Palembang', 'asal': 'Sumatera', 'motif': 'Bunga'}, {'nama': 'Tenun Manggarai', 'asal': 'NTT', 'motif': 'Naga'}, {'nama': 'Biliki', 'asal': 'Kalimantan', 'motif': 'Kotak'}]"
        if func == "upacara_adat":
            return "[{'nama': 'Rambu Solo', 'asal': 'Toraja', 'tujuan': 'Pemakaman'}, {'nama': 'Tabuh Rah', 'asal': 'Bali', 'tujuan': 'Persembahan'}, {'nama': 'Pasola', 'asal': 'NTT', 'tujuan': 'Festival'}, {'nama': 'Karapan Sapi', 'asal': 'Madura', 'tujuan': 'Balapan'}, {'nama': 'Mappanretasi', 'asal': 'Toraja', 'tujuan': 'Pesta'}, {'nama': 'Mbegendus', 'asal': 'Yogyakarta', 'tujuan': 'Hujan'}, {'nama': 'Beras Kuning', 'asal': 'Jawa', 'tujuan': 'Selamatan'}, {'nama': 'Seren Taun', 'asal': 'Sunda', 'tujuan': 'Panen'}, {'nama': 'Grebeg', 'asal': 'Yogyakarta', 'tujuan': 'Nabawi'}, {'nama': 'Bata Bale', 'asal': 'Flores', 'tujuan': 'Gotong Royong'}, {'nama': 'Omed-omedan', 'asal': 'Bali', 'tujuan': 'Kesuburan'}, {'nama': 'Mapalus', 'asal': 'Minahasa', 'tujuan': 'Gotong Royong'}]"
        if func == "tokoh_pewayangan":
            return "[{'nama': 'Arjuna', 'peran': 'Ksatria', 'sifat': 'Pandai'}, {'nama': 'Bima', 'peran': 'Ksatria', 'sifat': 'Kuat'}, {'nama': 'Yudistira', 'peran': 'Raja', 'sifat': 'Adil'}, {'nama': 'Nakula', 'peran': 'Ksatria', 'sifat': 'Rajin'}, {'nama': 'Sadewa', 'peran': 'Ksatria', 'sifat': 'Sabar'}, {'nama': 'Srikandi', 'peran': 'Putri', 'sifat': 'Pemberani'}, {'nama': 'Draupadi', 'peran': 'Permaisuri', 'sifat': 'Setia'}, {'nama': 'Gatotkaca', 'peran': 'Ksatria', 'sifat': 'Sakti'}, {'nama': 'Hanoman', 'peran': 'Dewa', 'sifat': 'Setia'}, {'nama': 'Semar', 'peran': 'Punakawan', 'sifat': 'Bijaksana'}, {'nama': 'Gareng', 'peran': 'Punakawan', 'sifat': 'Lucu'}, {'nama': 'Petruk', 'peran': 'Punakawan', 'sifat': 'Jenaka'}, {'nama': 'Bagong', 'peran': 'Punakawan', 'sifat': 'Lugu'}, {'nama': 'Antasena', 'peran': 'Ksatria', 'sifat': 'Pemberani'}, {'nama': 'Abimanyu', 'peran': 'Ksatria', 'sifat': 'Muda'}, {'nama': 'Wirata', 'peran': 'Ksatria', 'sifat': 'Kuat'}, {'nama': 'Duryudana', 'peran': 'Raja', 'sifat': 'Tamak'}, {'nama': 'Karna', 'peran': 'Ksatria', 'sifat': 'Pemberani'}, {'nama': 'Drona', 'peran': 'Guru', 'sifat': 'Sakti'}, {'nama': 'Krishna', 'peran': 'Dewa', 'sifat': 'Bijaksana'}]"
        if func == "candi":
            return "[{'nama': 'Borobudur', 'lokasi': 'Magelang', 'abad': '800 M'}, {'nama': 'Prambanan', 'lokasi': 'Klaten', 'abad': '850 M'}, {'nama': 'Pawon', 'lokasi': 'Magelang', 'abad': '780 M'}, {'nama': 'Mendut', 'lokasi': 'Magelang', 'abad': '780 M'}, {'nama': 'Sewu', 'lokasi': 'Klaten', 'abad': '800 M'}, {'nama': 'Kalasan', 'lokasi': 'Sleman', 'abad': '778 M'}, {'nama': 'Sari', 'lokasi': 'Sleman', 'abad': '780 M'}, {'nama': 'Plaosan', 'lokasi': 'Klaten', 'abad': '850 M'}, {'nama': 'Ratu Boko', 'lokasi': 'Sleman', 'abad': '800 M'}, {'nama': 'Gunung Wukir', 'lokasi': 'Magelang', 'abad': '700 M'}, {'nama': 'Muara Takus', 'lokasi': 'Riau', 'abad': '1100 M'}, {'nama': 'Muaro Jambi', 'lokasi': 'Jambi', 'abad': '1100 M'}]"
        if func == "arsitektur":
            return "[{'nama': 'Rumah Joglo', 'asal': 'Jawa', 'bahan': 'Kayu Jati'}, {'nama': 'Rumah Gadang', 'asal': 'Minang', 'bahan': 'Bambu'}, {'nama': 'Tongkonan', 'asal': 'Toraja', 'bahan': 'Kayu'}, {'nama': 'Rumah Limas', 'asal': 'Palembang', 'bahan': 'Kayu'}, {'nama': 'Rumah Panggung', 'asal': 'Sumatera', 'bahan': 'Kayu'}, {'nama': 'Rumah Panjang', 'asal': 'Kalimantan', 'bahan': 'Kayu/Ulin'}, {'nama': 'Rumah Lumbung', 'asal': 'Sunda', 'bahan': 'Bambu'}, {'nama': 'Rumah Kasepuhan', 'asal': 'Cirebon', 'bahan': 'Kayu'}, {'nama': 'Rumah Balai Bawi', 'asal': 'NTB', 'bahan': 'Kayu'}, {'nama': 'Rumah Adat Melayu', 'asal': 'Riau', 'bahan': 'Kayu'}, {'nama': 'Rumah Boyangu', 'asal': 'NTT', 'bahan': 'Batu'}, {'nama': 'Rumah Honai', 'asal': 'Papua', 'bahan': 'Kayu'}]"
        if func == "tumbuhan_obat":
            return "[{'nama': 'Jahe', 'khasiat': 'Hangatkan tubuh'}, {'nama': 'Kunyit', 'khasiat': 'Anti inflamasi'}, {'nama': 'Lengkuas', 'khasiat': 'Pelancar pencernaan'}, {'nama': 'Sereh', 'khasiat': 'Penenang'}, {'nama': 'Temulawak', 'khasiat': 'Peningkat nafsu makan'}, {'nama': 'Kencur', 'khasiat': 'Obat batuk'}, {'nama': 'Kumis Kucing', 'khasiat': 'Obat saluran kemih'}, {'nama': 'Sirih', 'khasiat': 'Antiseptik'}, {'nama': 'Binahong', 'khasiat': 'Penyembuh luka'}, {'nama': 'Mahkota Dewa', 'khasiat': 'Obat diabetes'}, {'nama': 'Mengkudu', 'khasiat': 'Obat darah tinggi'}, {'nama': 'Daun Salam', 'khasiat': 'Pelancar darah'}, {'nama': 'Jeruk Nipis', 'khasiat': 'Obat batuk'}, {'nama': 'Kayu Manis', 'khasiat': 'Obat masuk angin'}, {'nama': 'Madu', 'khasiat': 'Obat batuk'}]"
        if func == "bunga":
            return "[{'nama': 'Melati', 'simbol': 'Nasional', 'warna': 'Putih'}, {'nama': 'Rafflesia', 'simbol': 'Bunga Terbesar', 'warna': 'Merah'}, {'nama': 'Anggrek', 'simbol': 'Keindahan', 'warna': 'Ungu'}, {'nama': 'Mawar', 'simbol': 'Cinta', 'warna': 'Merah'}, {'nama': 'Kenanga', 'simbol': 'Kesucian', 'warna': 'Kuning'}, {'nama': 'Cempaka', 'simbol': 'Keharuman', 'warna': 'Putih'}, {'nama': 'Tulip', 'simbol': 'Keindahan', 'warna': 'Merah'}, {'nama': 'Kamboja', 'simbol': 'Ketenangan', 'warna': 'Pink'}, {'nama': 'Sedap Malam', 'simbol': 'Keharuman', 'warna': 'Putih'}, {'nama': 'Teratai', 'simbol': 'Kesucian', 'warna': 'Putih'}, {'nama': 'Bunga Sepatu', 'simbol': 'Kecantikan', 'warna': 'Merah'}, {'nama': 'Kamboja Jepang', 'simbol': 'Keindahan', 'warna': 'Merah'}, {'nama': 'Lily', 'simbol': 'Kemurnian', 'warna': 'Putih'}, {'nama': 'Bunga Telang', 'simbol': 'Pewarna Alami', 'warna': 'Biru'}, {'nama': 'Bugenvil', 'simbol': 'Keindahan', 'warna': 'Merah'}]"
        if func == "buah":
            return "[{'nama': 'Durian', 'asal': 'Kalimantan', 'musim': 'Januari'}, {'nama': 'Mangga', 'asal': 'Jawa', 'musim': 'Oktober'}, {'nama': 'Rambutan', 'asal': 'Sumatera', 'musim': 'November'}, {'nama': 'Duku', 'asal': 'Sumatera', 'musim': 'Agustus'}, {'nama': 'Salak', 'asal': 'Jawa', 'musim': 'April'}, {'nama': 'Nangka', 'asal': 'Jawa', 'musim': 'Maret'}, {'nama': 'Manggis', 'asal': 'Kalimantan', 'musim': 'Februari'}, {'nama': 'Pisang', 'asal': 'Jawa', 'musim': 'Sepanjang Tahun'}, {'nama': 'Pepaya', 'asal': 'Jawa', 'musim': 'Sepanjang Tahun'}, {'nama': 'Jambu', 'asal': 'Jawa', 'musim': 'Agustus'}, {'nama': 'Jeruk', 'asal': 'Jawa', 'musim': 'Desember'}, {'nama': 'Sawo', 'asal': 'Jawa', 'musim': 'Maret'}, {'nama': 'Kelengkeng', 'asal': 'Jawa', 'musim': 'November'}, {'nama': 'Markisa', 'asal': 'Sumatera', 'musim': 'Mei'}, {'nama': 'Alpukat', 'asal': 'Jawa', 'musim': 'Sepanjang Tahun'}]"
        if func == "sayur":
            return "[{'nama': 'Kangkung', 'asal': 'Jawa', 'cara_masak': 'Tumis'}, {'nama': 'Bayam', 'asal': 'Jawa', 'cara_masak': 'Rebus'}, {'nama': 'Kangkung', 'asal': 'Kalimantan', 'cara_masak': 'Bening'}, {'nama': 'Labu Siam', 'asal': 'Jawa', 'cara_masak': 'Oseng'}, {'nama': 'Genjer', 'asal': 'Jawa', 'cara_masak': 'Tumis'}, {'nama': 'Kangkung', 'asal': 'Sumatera', 'cara_masak': 'Belacan'}, {'nama': 'Timun', 'asal': 'Jawa', 'cara_masak': 'Acar'}, {'nama': 'Wortel', 'asal': 'Jawa', 'cara_masak': 'Rebus'}, {'nama': 'Kol', 'asal': 'Jawa', 'cara_masak': 'Capcay'}, {'nama': 'Sawi', 'asal': 'Jawa', 'cara_masak': 'Tumis'}, {'nama': 'Daun Singkong', 'asal': 'Jawa', 'cara_masak': 'Gulai'}, {'nama': 'Jengkol', 'asal': 'Jawa', 'cara_masak': 'Rendang'}, {'nama': 'Petai', 'asal': 'Kalimantan', 'cara_masak': 'Tumis'}, {'nama': 'Leunca', 'asal': 'Jawa', 'cara_masak': 'Tumis'}, {'nama': 'Toge', 'asal': 'Jawa', 'cara_masak': 'Rebus'}]"
        if func == "ikan":
            return "[{'nama': 'Ikan Tuna', 'asal': 'Laut Indonesia', 'harga_kg': 80000}, {'nama': 'Ikan Tongkol', 'asal': 'Laut Indonesia', 'harga_kg': 35000}, {'nama': 'Ikan Cakalang', 'asal': 'Laut Indonesia', 'harga_kg': 30000}, {'nama': 'Ikan Gurame', 'asal': 'Sungai Jawa', 'harga_kg': 45000}, {'nama': 'Ikan Lele', 'asal': 'Sungai Jawa', 'harga_kg': 25000}, {'nama': 'Ikan Nila', 'asal': 'Sungai Jawa', 'harga_kg': 30000}, {'nama': 'Ikan Patin', 'asal': 'Sungai Sumatera', 'harga_kg': 35000}, {'nama': 'Ikan Kakap', 'asal': 'Laut Indonesia', 'harga_kg': 60000}, {'nama': 'Ikan Kerapu', 'asal': 'Laut Indonesia', 'harga_kg': 70000}, {'nama': 'Ikan Mas', 'asal': 'Sungai Jawa', 'harga_kg': 40000}, {'nama': 'Ikan贝斯 (Bass)', 'asal': 'Laut Indonesia', 'harga_kg': 50000}, {'nama': 'Ikan Selar', 'asal': 'Laut Indonesia', 'harga_kg': 20000}, {'nama': 'Ikan Teri', 'asal': 'Laut Indonesia', 'harga_kg': 40000}, {'nama': 'Ikan Bandeng', 'asal': 'Laut Jawa', 'harga_kg': 35000}, {'nama': 'Ikan Belida', 'asal': 'Sungai Sumatera', 'harga_kg': 50000}]"
        if func == "burung":
            return "[{'nama': 'Cendrawasih', 'asal': 'Papua', 'status': 'Protected'}, {'nama': 'Burung Hantu', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Elang Jawa', 'asal': 'Jawa', 'status': 'Endangered'}, {'nama': 'Jalak Bali', 'asal': 'Bali', 'status': 'Critically Endangered'}, {'nama': 'Beo Nias', 'asal': 'Sumatera', 'status': 'Endangered'}, {'nama': 'Kakatua Raja', 'asal': 'Maluku', 'status': 'Protected'}, {'nama': 'Merak', 'asal': 'Jawa', 'status': 'Protected'}, {'nama': 'Pleci', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Kacer', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Anis Merah', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Murai Batu', 'asal': 'Sumatera', 'status': 'Protected'}, {'nama': 'Tledekan', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Tengkek', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Kenari', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Lovebird', 'asal': 'Afrika', 'status': 'Am'}]"
        if func == "reptil":
            return "[{'nama': 'Komodo', 'asal': 'NTT', 'status': 'Endangered'}, {'nama': 'Buaya Muara', 'asal': 'Kalimantan', 'status': 'Vulnerable'}, {'nama': 'Ular Piton', 'asal': 'Kalimantan', 'status': 'Am'}, {'nama': 'Kadal', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Kura-kura', 'asal': 'Jawa', 'status': 'Protected'}, {'nama': 'Biawak', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Tokek', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Cicak', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Bunglon', 'asal': 'Kalimantan', 'status': 'Am'}, {'nama': 'Ular Sendok', 'asal': 'Kalimantan', 'status': 'Am'}, {'nama': 'Ular Kobra', 'asal': 'Jawa', 'status': 'Am'}, {'nama': 'Ular Tanah', 'asal': 'Jawa', 'status': 'Am'}]"
        if func == "serangga":
            return "[{'nama': 'Kupu-kupu', 'asal': 'Jawa', 'kategori': 'Pemakan nektar'}, {'nama': 'Lebah', 'asal': 'Jawa', 'kategori': 'Pembuat madu'}, {'nama': 'Belalang', 'asal': 'Jawa', 'kategori': 'Pemakan daun'}, {'nama': 'Kutu Air', 'asal': 'Jawa', 'kategori': 'Pakan ikan'}, {'nama': 'Jangkrik', 'asal': 'Jawa', 'kategori': 'Pakan burung'}, {'nama': 'Kecoak', 'asal': 'Jawa', 'kategori': 'Pemakan sisa'}, {'nama': 'Nyamuk', 'asal': 'Jawa', 'kategori': 'Penghisap darah'}, {'nama': 'Kumbang', 'asal': 'Jawa', 'kategori': 'Pemakan bunga'}, {'nama': 'Semut', 'asal': 'Jawa', 'kategori': 'Pengangkut'}, {'nama': 'Tawon', 'asal': 'Jawa', 'kategori': 'Pembuat sarang'}, {'nama': 'Ulat', 'asal': 'Jawa', 'kategori': 'Pemakan daun'}, {'nama': 'Capung', 'asal': 'Jawa', 'kategori': 'Pemakan nyamuk'}]"
        if func == "startup":
            return "[{'nama': 'Gojek', 'bidang': 'Transportasi', 'tahun': 2010}, {'nama': 'Tokopedia', 'bidang': 'E-commerce', 'tahun': 2009}, {'nama': 'Shopee Indonesia', 'bidang': 'E-commerce', 'tahun': 2015}, {'nama': 'Traveloka', 'bidang': 'Travel', 'tahun': 2012}, {'nama': 'Bukalapak', 'bidang': 'E-commerce', 'tahun': 2010}, {'nama': 'OVO', 'bidang': 'Fintech', 'tahun': 2017}, {'nama': 'Dana', 'bidang': 'Fintech', 'tahun': 2017}, {'nama': 'LinkAja', 'bidang': 'Fintech', 'tahun': 2019}, {'nama': 'Ruangguru', 'bidang': 'EdTech', 'tahun': 2014}, {'nama': 'Halodoc', 'bidang': 'HealthTech', 'tahun': 2016}, {'nama': 'PeduliLindungi', 'bidang': 'GovTech', 'tahun': 2020}, {'nama': 'Warung Pintar', 'bidang': 'RetailTech', 'tahun': 2016}]"
        if func == "bumn":
            return "[{'nama': 'Pertamina', 'sektor': 'Energi', 'didirikan': 1957}, {'nama': 'PLN', 'sektor': 'Ketenagalistrikan', 'didirikan': 1961}, {'nama': 'BRI', 'sektor': 'Perbankan', 'didirikan': 1895}, {'nama': 'Bank Mandiri', 'sektor': 'Perbankan', 'didirikan': 1998}, {'nama': 'Telkom Indonesia', 'sektor': 'Telekomunikasi', 'didirikan': 1965}, {'nama': 'Garuda Indonesia', 'sektor': 'Penerbangan', 'didirikan': 1949}, {'nama': 'Pelni', 'sektor': 'Pelayaran', 'didirikan': 1952}, {'nama': 'PT KAI', 'sektor': 'Perkeretaapian', 'didirikan': 1945}, {'nama': 'Pupuk Indonesia', 'sektor': 'Pertanian', 'didirikan': 1972}, {'nama': 'PT Inalum', 'sektor': 'Industri', 'didirikan': 1976}, {'nama': 'PT Timah', 'sektor': 'Pertambangan', 'didirikan': 1976}, {'nama': 'PT Freeport', 'sektor': 'Pertambangan', 'didirikan': 1967}]"
        if func == "merek":
            return "[{'nama': 'Indomie', 'bidang': 'Makanan', 'didirikan': 1972}, {'nama': 'Teh Botol Sosro', 'bidang': 'Minuman', 'didirikan': 1970}, {'nama': 'Bango', 'bidang': 'Bumbu', 'didirikan': 1928}, {'nama': 'Kecap ABC', 'bidang': 'Bumbu', 'didirikan': 1925}, {'nama': 'Royco', 'bidang': 'Bumbu', 'didirikan': 1976}, {'nama': 'Rinso', 'bidang': 'Deterjen', 'didirikan': 1973}, {'nama': 'Rexona', 'bidang': 'Deodoran', 'didirikan': 1960}, {'nama': 'Pocary Sweat', 'bidang': 'Minuman', 'didirikan': 1982}, {'nama': 'Wings', 'bidang': 'Deterjen', 'didirikan': 1948}, {'nama': 'Marimas', 'bidang': 'Minuman', 'didirikan': 1995}, {'nama': 'Torabika', 'bidang': 'Kopi', 'didirikan': 1930}, {'nama': 'Luwak', 'bidang': 'Kopi', 'didirikan': 1990}, {'nama': 'Energen', 'bidang': 'Sereal', 'didirikan': 1990}, {'nama': 'Pop Mie', 'bidang': 'Makanan', 'didirikan': 1994}, {'nama': 'Sedaap', 'bidang': 'Mie Instan', 'didirikan': 1990}]"
        if func == "film":
            return "[{'nama': 'Pengkhianatan G30S/PKI', 'sutradara': 'Arifin C. Noer', 'tahun': 1984}, {'nama': 'Laskar Pelangi', 'sutradara': 'Riri Riza', 'tahun': 2008}, {'nama': 'Ada Apa dengan Cinta', 'sutradara': 'Rudy Soedjarwo', 'tahun': 2002}, {'nama': 'Gie', 'sutradara': 'Riri Riza', 'tahun': 2005}, {'nama': 'Betina', 'sutradara': 'Hanung Bramantyo', 'tahun': 2006}, {'nama': 'Ayat-Ayat Cinta', 'sutradara': 'Hanung Bramantyo', 'tahun': 2008}, {'nama': 'Perahu Kertas', 'sutradara': 'Hanung Bramantyo', 'tahun': 2012}, {'nama': 'Habibie & Ainun', 'sutradara': 'Faozan Rizal', 'tahun': 2012}, {'nama': 'Battle of Surabaya', 'sutradara': 'Arnold Limery', 'tahun': 2015}, {'nama': 'Gundala', 'sutradara': 'Joko Anwar', 'tahun': 2019}, {'nama': 'Pengabdi Setan', 'sutradara': 'Joko Anwar', 'tahun': 2017}, {'nama': 'Marlina: Si Pembunuh dalam Empat Babak', 'sutradara': 'Mouly Surya', 'tahun': 2017}, {'nama': 'Kulari ke Pantai', 'sutradara': 'Mouly Surya', 'tahun': 2018}, {'nama': 'Photocopier', 'sutradara': 'Garin Nugroho', 'tahun': 2018}, {'nama': 'Mariposa', 'sutradara': 'Fajar Nugros', 'tahun': 2020}]"
        if func == "lagu_nasional":
            return "[{'nama': 'Indonesia Pusaka', 'pencipta': 'Ismail Marzuki', 'tahun': 1945}, {'nama': 'Rayuan Pulau Kelapa', 'pencipta': 'Ismail Marzuki', 'tahun': 1944}, {'nama': 'Bengawan Solo', 'pencipta': 'Gesang', 'tahun': 1940}, {'nama': 'Gugur Bunga', 'pencipta': 'Iskandar', 'tahun': 1945}, {'nama': 'Halo-Halo Bandung', 'pencipta': 'Ismail Marzuki', 'tahun': 1946}, {'nama': 'Bunga Anggrek', 'pencipta': 'Ismail Marzuki', 'tahun': 1942}, {'nama': 'Terpesona', 'pencipta': 'Ibu Sud', 'tahun': 1960}, {'nama': 'Berkibarlah Benderaku', 'pencipta': 'Ibu Sud', 'tahun': 1958}, {'nama': 'Bagimu Negeri', 'pencipta': 'R. Sudarsono', 'tahun': 1942}, {'nama': 'Ibu Kita Kartini', 'pencipta': 'W.R. Supratman', 'tahun': 1930}, {'nama': 'Mars Pendidikan', 'pencipta': 'Ki Hajar Dewantara', 'tahun': 1930}, {'nama': 'Satu Nusa Satu Bangsa', 'pencipta': 'L. Manik', 'tahun': 1980}, {'nama': 'Tanah Airku', 'pencipta': 'Ibu Sud', 'tahun': 1960}, {'nama': 'Kebyar-Kebyar', 'pencipta': 'Gombloh', 'tahun': 1980}, {'nama': 'Bendera', 'pencipta': 'Cokelat', 'tahun': 2002}]"
        if func == "puisi":
            return "[{'judul': 'Aku', 'pengarang': 'Chairil Anwar', 'tahun': 1943}, {'judul': 'Cinta', 'pengarang': 'Chairil Anwar', 'tahun': 1943}, {'judul': 'Senja di Pelabuhan Kecil', 'pengarang': 'Chairil Anwar', 'tahun': 1946}, {'judul': 'Krawang-Bekasi', 'pengarang': 'Hasan Aspahani', 'tahun': 1945}, {'judul': 'Surat Cinta', 'pengarang': 'Chairil Anwar', 'tahun': 1946}, {'judul': 'Diponegoro', 'pengarang': 'Chairil Anwar', 'tahun': 1945}, {'judul': 'Sajak Sebatang Lisong', 'pengarang': 'W.S. Rendra', 'tahun': 1960}, {'judul': 'Potret Buram', 'pengarang': 'W.S. Rendra', 'tahun': 1960}, {'judul': 'Ode Pagi', 'pengarang': 'W.S. Rendra', 'tahun': 1960}, {'judul': 'Nyanyian Angsa', 'pengarang': 'Taufiq Ismail', 'tahun': 1970}]"
        if func == "sastra":
            return "[{'judul': 'Bumi Manusia', 'pengarang': 'Pramoedya Ananta Toer', 'tahun': 1980}, {'judul': 'Cantik Itu Luka', 'pengarang': 'Eka Kurniawan', 'tahun': 2002}, {'judul': 'Laskar Pelangi', 'pengarang': 'Andrea Hirata', 'tahun': 2005}, {'judul': 'Bumi', 'pengarang': 'Tere Liye', 'tahun': 2014}, {'judul': 'Perahu Kertas', 'pengarang': 'Dewi Lestari', 'tahun': 2008}, {'judul': 'Gendanteng', 'pengarang': 'Dee Lestari', 'tahun': 2001}, {'judul': 'Filosofi Kopi', 'pengarang': 'Dee Lestari', 'tahun': 2004}, {'judul': 'Pulang', 'pengarang': 'Tere Liye', 'tahun': 2016}, {'judul': 'Hujan', 'pengarang': 'Tere Liye', 'tahun': 2016}, {'judul': 'Maryamah Karpov', 'pengarang': 'Andrea Hirata', 'tahun': 2008}, {'judul': 'Madre', 'pengarang': 'Tere Liye', 'tahun': 2017}, {'judul': 'Ronggeng Dukuh Paruk', 'pengarang': 'Ahmad Tohari', 'tahun': 1982}]"
        if func == "seni_rupa":
            return "[{'nama': 'Basuki Abdullah', 'bidang': 'Pelukis', 'karya': 'Potret'}, {'nama': 'S. Sudjojono', 'bidang': 'Pelukis', 'karya': 'Pahlawan'}, {'nama': 'Affandi', 'bidang': 'Pelukis', 'karya': 'Ekspresionis'}, {'nama': 'I Nyoman Nuarta', 'bidang': 'Pematung', 'karya': 'Patung Garuda'}, {'nama': 'Nyoman Masriadi', 'bidang': 'Pelukis', 'karya': 'Seniman'}, {'nama': 'Djoko Pekik', 'bidang': 'Pelukis', 'karya': 'Pertunjukan'}, {'nama': 'Agus Suwage', 'bidang': 'Seniman', 'karya': 'Instalasi'}, {'nama': 'Heri Dono', 'bidang': 'Seniman', 'karya': 'Lukisan'}, {'nama': 'Entang Widyasari', 'bidang': 'Fotografer', 'karya': 'Lanskap'}, {'nama': 'Eko Nugroho', 'bidang': 'Seniman', 'karya': 'Distro'}, {'nama': 'Raden Saleh', 'bidang': 'Pelukis', 'karya': 'Romantisisme'}, {'nama': 'Lee Man Fong', 'bidang': 'Pelukis', 'karya': 'Naturalisme'}]"
        if func == "musik_indo":
            return "[{'nama': 'Iwan Fals', 'genre': 'Rock', 'album': 'Mata Dewa'}, {'nama': 'Peterpan', 'genre': 'Pop', 'album': 'Bintang di Surga'}, {'nama': 'Noah', 'genre': 'Pop', 'album': 'Seperti Seharusnya'}, {'nama': 'Sheila on 7', 'genre': 'Pop', 'album': 'Dan'}, {'nama': 'Dewa 19', 'genre': 'Rock', 'album': 'Bintang Lima'}, {'nama': 'Ungu', 'genre': 'Pop', 'album': 'Masa Kecil'}, {'nama': 'Slank', 'genre': 'Rock', 'album': 'Jalanan'}, {'nama': 'Gigi', 'genre': 'Rock', 'album': '360'}, {'nama': 'Agnes Monica', 'genre': 'Pop', 'album': 'Wonderful'}, {'nama': 'Raisa', 'genre': 'Pop', 'album': 'All Because of Love'}, {'nama': 'Tulus', 'genre': 'Pop', 'album': 'Monokrom'}, {'nama': 'Kahitna', 'genre': 'Jazz', 'album': 'Cerita Cinta'}]"
        if func == "atlet":
            return "[{'nama': 'Susanto Susi', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Taufik Hidayat', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Gideon Danial', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Marcus Fernaldi', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Kevin Sanjaya', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Greysia Polii', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Apriyani Rahayu', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Ria Ebaningsih', 'olahraga': 'Bulutangkis', 'medali': 'Emas Olimpiade'}, {'nama': 'Citra Dewi', 'olahraga': 'Angkat Besi', 'medali': 'Emas Olimpiade'}, {'nama': 'Eko Yuli Irawan', 'olahraga': 'Angkat Besi', 'medali': 'Perak Olimpiade'}, {'nama': 'Sinta Dwi', 'olahraga': 'Kano', 'medali': 'Emas Olimpiade'}, {'nama': 'Lalu Muhammad Zohri', 'olahraga': 'Atletik', 'medali': 'Juara Dunia'}, {'nama': 'Hans Herwin', 'olahraga': 'Panjat Tebing', 'medali': 'Medali Dunia'}, {'nama': 'Raihan Deni', 'olahraga': 'Pencak Silat', 'medali': 'Emas Asian Games'}, {'nama': 'Twenty Kartika', 'olahraga': 'Pencak Silat', 'medali': 'Emas Asian Games'}]"
        if func == "medali":
            return "[{'tahun': 1988, 'peraih': 'Susanto Susi', 'olahraga': 'Tunggal Putra'}, {'tahun': 1992, 'peraih': 'Susi Susanti', 'olahraga': 'Tunggal Putri'}, {'tahun': 1992, 'peraih': 'Alan Budikusuma', 'olahraga': 'Tunggal Putra'}, {'tahun': 2000, 'peraih': 'Taufik Hidayat', 'olahraga': 'Tunggal Putra'}, {'tahun': 2004, 'peraih': 'Taufik Hidayat', 'olahraga': 'Tunggal Putra'}, {'tahun': 2008, 'peraih': 'Markis Kido/Hendra Setiawan', 'olahraga': 'Ganda Putra'}, {'tahun': 2012, 'peraih': 'Tontowi Ahmad/Liliyana Natsir', 'olahraga': 'Ganda Campuran'}, {'tahun': 2016, 'peraih': 'Tontowi Ahmad/Liliyana Natsir', 'olahraga': 'Ganda Campuran'}, {'tahun': 2020, 'peraih': 'Greysia Polii/Apriyani Rahayu', 'olahraga': 'Ganda Putri'}, {'tahun': 2020, 'peraih': 'Hendra Setiawan/Marcus Fernaldi', 'olahraga': 'Ganda Putra'}]"
        if func == "resep":
            return "[{'nama': 'Rendang', 'daerah': 'Padang', 'bahan': 'Daging+Santan'}, {'nama': 'Nasi Goreng', 'daerah': 'Jawa', 'bahan': 'Nasi+Kecap'}, {'nama': 'Sate Ayam', 'daerah': 'Jawa', 'bahan': 'Ayam+Kacang'}, {'nama': 'Gudeg', 'daerah': 'Yogyakarta', 'bahan': 'Nangka+Gula Jawa'}, {'nama': 'Pempek', 'daerah': 'Palembang', 'bahan': 'Ikan+Tepung'}, {'nama': 'Coto Makassar', 'daerah': 'Makassar', 'bahan': 'Daging Sapi+Kacang'}, {'nama': 'Ayam Penyet', 'daerah': 'Jawa Timur', 'bahan': 'Ayam+Cabai'}, {'nama': 'Bakso', 'daerah': 'Jawa', 'bahan': 'Daging Sapi+Tepung'}, {'nama': 'Mie Ayam', 'daerah': 'Jawa', 'bahan': 'Mie+Ayam'}, {'nama': 'Soto Ayam', 'daerah': 'Jawa', 'bahan': 'Ayam+Kuah'}]"
        if func == "bumbu":
            return "[{'nama': 'Cabai', 'warna': 'Merah', 'rasa': 'Pedas'}, {'nama': 'Bawang Merah', 'warna': 'Ungu', 'rasa': 'Manis'}, {'nama': 'Bawang Putih', 'warna': 'Putih', 'rasa': 'Pahit'}, {'nama': 'Kunyit', 'warna': 'Kuning', 'rasa': 'Pahit'}, {'nama': 'Jahe', 'warna': 'Kuning', 'rasa': 'Pedas'}, {'nama': 'Lengkuas', 'warna': 'Merah', 'rasa': 'Pedas'}, {'nama': 'Kemiri', 'warna': 'Putih', 'rasa': 'Gurih'}, {'nama': 'Ketumbar', 'warna': 'Cokelat', 'rasa': 'Aromatik'}, {'nama': 'Merica', 'warna': 'Hitam', 'rasa': 'Pedas'}, {'nama': 'Serai', 'warna': 'Putih', 'rasa': 'Aromatik'}, {'nama': 'Daun Salam', 'warna': 'Hijau', 'rasa': 'Aromatik'}, {'nama': 'Daun Jeruk', 'warna': 'Hijau', 'rasa': 'Aromatik'}, {'nama': 'Pala', 'warna': 'Cokelat', 'rasa': 'Manis'}, {'nama': 'Cengkeh', 'warna': 'Cokelat', 'rasa': 'Pahit'}, {'nama': 'Kayu Manis', 'warna': 'Cokelat', 'rasa': 'Manis'}]"
        if func == "minuman":
            return "[{'nama': 'Wedang Jahe', 'asal': 'Jawa', 'bahan': 'Jahe+Gula'}, {'nama': 'Es Cendol', 'asal': 'Jawa', 'bahan': 'Cendol+Santan'}, {'nama': 'Es Teler', 'asal': 'Jakarta', 'bahan': 'Kelapa+Alpukat'}, {'nama': 'Wedang Ronde', 'asal': 'Jawa', 'bahan': 'Ronde+Jahe'}, {'nama': 'Es Doger', 'asal': 'Jawa', 'bahan': 'Kelapa+Alpukat'}, {'nama': 'Bajigur', 'asal': 'Sunda', 'bahan': 'Santan+Gula Merah'}, {'nama': 'Bandrek', 'asal': 'Sunda', 'bahan': 'Jahe+Sereh'}, {'nama': 'Es Kepal Milo', 'asal': 'Jakarta', 'bahan': 'Milo+Susu'}, {'nama': 'Kopi Tubruk', 'asal': 'Jawa', 'bahan': 'Kopi+Gula'}, {'nama': 'Teh Tarik', 'asal': 'Sumatera', 'bahan': 'Teh+Susu'}, {'nama': 'Es Campur', 'asal': 'Jawa', 'bahan': 'Berkolom+Sirup'}, {'nama': 'Wedang Uwuh', 'asal': 'Jawa', 'bahan': 'Rempah+Gula Merah'}]"
        if func == "jajanan":
            return "[{'nama': 'Martabak Manis', 'daerah': 'Jawa', 'harga': 25000}, {'nama': 'Martabak Telor', 'daerah': 'Jawa', 'harga': 30000}, {'nama': 'Kue Cubit', 'daerah': 'Jakarta', 'harga': 10000}, {'nama': 'Serabi', 'daerah': 'Jawa', 'harga': 5000}, {'nama': 'Kue Ape', 'daerah': 'Jakarta', 'harga': 5000}, {'nama': 'Pisang Goreng', 'daerah': 'Jawa', 'harga': 10000}, {'nama': 'Bakwan', 'daerah': 'Jawa', 'harga': 2000}, {'nama': 'Gorengan', 'daerah': 'Jawa', 'harga': 1000}, {'nama': 'Sosis Bakar', 'daerah': 'Jawa', 'harga': 5000}, {'nama': 'Cilok', 'daerah': 'Sunda', 'harga': 3000}, {'nama': 'Cireng', 'daerah': 'Sunda', 'harga': 5000}, {'nama': 'Pentol', 'daerah': 'Jawa', 'harga': 3000}, {'nama': 'Batagor', 'daerah': 'Sunda', 'harga': 15000}, {'nama': 'Siomay', 'daerah': 'Sunda', 'harga': 10000}, {'nama': 'Telur Gulung', 'daerah': 'Jawa', 'harga': 2000}]"
        # === V8: Data Processing Functions ===
        if func == "filter_data" and len(args) >= 3:
            a = args[0]
            k = args[1]
            v = args[2]
            return f"[x for x in {a} if x.get({k}) == {v}]"
        if func == "sort_data" and len(args) >= 2:
            return f"sorted({args[0]}, key=lambda x: x.get({args[1]}, ''))"
        if func == "group_data" and len(args) >= 2:
            a = args[0]
            k = args[1]
            return f"dict((g, [x for x in {a} if x.get({k}) == g]) for g in dict.fromkeys(x.get({k}) for x in {a}))"
        if func == "statistik" and len(args) >= 1:
            a = args[0]
            return f"({{\"min\": min({a}), \"max\": max({a}), \"rata_rata\": sum({a}) / len({a}), \"jumlah\": sum({a}), \"banyak\": len({a})}} if {a} else {{}})"
        if func == "format_tabel" and len(args) >= 1:
            return f"chr(10).join([' | '.join(str(v) for v in d.values()) for d in {args[0]}])"
        if func == "cari_data" and len(args) >= 2:
            q = args[1]
            return f"[x for x in {args[0]} if {q}.lower() in str(x).lower()]"
        if func == "gabung_data" and len(args) >= 2:
            return f"{args[0]} + {args[1]}"
        # === V8.5: Advanced Data Processing ===
        if func == "pivot_data" and len(args) >= 3:
            a, k, v = args[0], args[1], args[2]
            return f"dict((x.get({k}), [y.get({v}) for y in {a} if y.get({k}) == x.get({k})]) for x in dict.fromkeys(str(x.get({k})) for x in {a}))"
        if func == "aggregate_data" and len(args) >= 3:
            a, k, fn = args[0], args[1], args[2]
            return f"{fn}([x.get({k}) for x in {a} if x.get({k}) is not None])"
        if func == "unique_data" and len(args) >= 2:
            return f"list(dict.fromkeys(x.get({args[1]}) for x in {args[0]}))"
        if func == "sample_data" and len(args) >= 2:
            self._imports.append("import random")
            return f"random.sample({args[0]}, min({args[1]}, len({args[0]})))"
        if func == "head_data" and len(args) >= 2:
            return f"{args[0]}[:{args[1]}]"
        if func == "tail_data" and len(args) >= 2:
            return f"{args[0]}[-{args[1]}:]"
        if func == "count_data" and len(args) >= 2:
            return f"sum(1 for x in {args[0]} if x.get({args[1]}) is not None)"
        if func == "sum_data" and len(args) >= 2:
            return f"sum(x.get({args[1]}, 0) for x in {args[0]})"
        if func == "avg_data" and len(args) >= 2:
            return f"sum(x.get({args[1]}, 0) for x in {args[0]}) / max(len([x for x in {args[0]} if x.get({args[1]}) is not None]), 1)"
        if func == "distinct_data" and len(args) >= 2:
            return f"list(set(x.get({args[1]}) for x in {args[0]} if x.get({args[1]}) is not None))"
        if func == "flatten_data" and len(args) >= 1:
            return f"[item for sublist in {args[0]} for item in (sublist if isinstance(sublist, list) else [sublist])]"
        if func == "zip_data" and len(args) >= 2:
            return f"list(zip({args[0]}, {args[1]}))"
        if func == "enumerate_data" and len(args) >= 1:
            return f"list(enumerate({args[0]}))"
        if func == "chunk_data" and len(args) >= 2:
            return f"[{args[0]}[i:i+{args[1]}] for i in range(0, len({args[0]}), {args[1]})]"
        if func == "search_data" and len(args) >= 2:
            return f"[x for x in {args[0]} if any({args[1].lower()} in str(v).lower() for v in x.values())]"
        return f"{func}()"

    def _gen_math_v7(self, node: ASTNode) -> str:
        """Math V7: logaritma/sin/cos/tan/tak_hingga"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "tak_hingga":
            return "float('inf')"
        if func == "logaritma":
            if len(args) == 1:
                return f"math.log({args[0]})"
            return f"math.log({args[0]}, {args[1]})"
        if func in ("sin", "cos", "tan"):
            return f"math.{func}({', '.join(args)})"
        return f"{func}({', '.join(args)})"

    def _gen_file_op(self, node: ASTNode) -> str:
        """File operations: baca_file/tulis_file"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "baca_file" and len(args) == 1:
            return f"open({args[0]}).read()"
        if func == "tulis_file" and len(args) == 2:
            return f"open({args[0]}, 'w').write({args[1]})"
        return f"{func}({', '.join(args)})"

    def _gen_regex_op(self, node: ASTNode) -> str:
        """Regex operations: cocok_reguler/cari_reguler"""
        func = node.data["func"]
        args = [self._generate_node(c) for c in node.children]
        if func == "cocok_reguler" and len(args) == 2:
            return f"bool(re.search({args[1]}, {args[0]}))"
        if func == "cari_reguler" and len(args) == 2:
            return f"re.findall({args[1]}, {args[0]})"
        return f"{func}({', '.join(args)})"

    # =========================================================================
    # V9.0.0 Code Generators
    # =========================================================================

    def _gen_optional_chain(self, node: ASTNode) -> str:
        """obj?.attr → obj.get('attr') if dict, else getattr(obj, 'attr', None)"""
        obj = self._generate_node(node.children[0])
        attr = node.data["attr"]
        return f"({obj}.get('{attr}') if isinstance({obj}, dict) else getattr({obj}, '{attr}', None))"

    def _gen_null_coalesce(self, node: ASTNode) -> str:
        """x ?? default → x if x is not None else default"""
        left = self._generate_node(node.children[0])
        right = self._generate_node(node.children[1])
        return f"({left} if {left} is not None else {right})"

    def _gen_set_literal(self, node: ASTNode) -> str:
        """{a, b, c} → {a, b, c}"""
        elements = [self._generate_node(c) for c in node.children]
        return "{" + ", ".join(elements) + "}"

    def _gen_arrow_func(self, node: ASTNode) -> str:
        """(x) => x * 2 → lambda x: x * 2"""
        params = node.data.get("params", [])
        param_str = ", ".join(p["name"] if isinstance(p, dict) else str(p) for p in params)
        body = self._generate_node(node.children[0]) if node.children else "None"
        return f"lambda {param_str}: {body}"

    def _gen_spread(self, node: ASTNode) -> str:
        """...args → *args"""
        expr = self._generate_node(node.children[0]) if node.children else ""
        return f"*{expr}"

    # =========================================================================
    # Helper: terbilang function
    # =========================================================================

    def _needs_terbilang(self) -> bool:
        return any("__terbilang" in line for line in self._generated_code)
