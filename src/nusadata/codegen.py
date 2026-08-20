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
}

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

        # Add helper for format_rupiah if used
        if any("format_rupiah" in line for line in self._generated_code):
            all_code.append(
                "def __format_rupiah(value):\n"
                "    return f'Rp{int(value):,}'.replace(',', '.')"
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

        # Generate decorators
        prefix = ""
        for deco in decorators:
            deco_code = self._generate_node(deco)
            prefix += f"{self._indent()}@{deco_code}\n"

        return f"{prefix}{self._indent()}def {name}({param_str}):\n{body}"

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
        """-operand or bukan operand"""
        operator = node.data["operator"]
        operand = self._generate_node(node.children[0])
        if operator == "bukan":
            return f"not {operand}"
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

        args = [self._generate_node(child) for child in node.children]
        arg_str = ", ".join(args)

        # Map NUSADATA built-ins to Python
        python_name = BUILTIN_FUNCTIONS.get(name, name)

        # Special: print with separator support
        if name in ("tampilin", "print"):
            if len(args) == 1:
                return f"{self._indent()}print({arg_str})"
            # Multiple args → join with space
            return f"{self._indent()}print({arg_str}, sep=' ')"

        return f"{python_name}({arg_str})"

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
        # -> match x:\n    case v1: ...\n    case v2: ...
        subject = self._generate_node(node.children[0])
        cases = node.data.get("cases", [])
        cur_indent = self._indent()
        lines = [f"{cur_indent}match {subject}:"]
        for case in cases:
            pattern = case["pattern"]
            body_stmts = case["body"]
            pattern_val = self._generate_node(pattern)
            case_indent = cur_indent + "    "
            body_indent = case_indent + "    "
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
        """coba: body → try: body"""
        lines = [f"{self._indent()}try:"]

        self._indent_level += 1
        body_started = False
        catch_clause = None
        finally_clause = None

        for child in node.children:
            if child.type == NodeType.ELIF_CLAUSE:
                catch_clause = child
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

        # Catch clause
        if catch_clause:
            catch_var = catch_clause.data.get("catch_var", "e")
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
