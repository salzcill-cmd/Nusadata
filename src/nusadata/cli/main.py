"""
NUSADATA CLI — Main Entry Point

Command-line interface untuk NUSADATA.

Perintah yang tersedia:
    jalankan  - Jalankan file .nds
    mulai     - Mulai mode interaktif (REPL)
    buat      - Buat project baru
    kompile   - Compile ke Python
    versi     - Lihat versi
    test      - Jalankan test
    dokumentasi - Lihat dokumentasi
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import click
    from rich.console import Console
    from rich.panel import Panel
    from rich.syntax import Syntax
    from rich.table import Table
except ImportError:
    click = None  # type: ignore
    Console = None  # type: ignore


# Version
__version__ = "9.0.0"

# Block keywords that indicate a multi-line block is expected after colon
_BLOCK_STARTERS = frozenset({
    "kalo", "atau_kalo", "kalo_gak",
    "ulang", "setiap",
    "aksi", "bentuk",
    "coba", "tangkap", "akhirnya",
})


def _print_banner() -> None:
    """Tampilkan banner NUSADATA."""
    banner = (
        "╔══════════════════════════════════════════════════════╗\n"
        "║           NUSADATA — Bahasa Pemrograman Data         ║\n"
        "║           Versi {version}                              ║\n"
        "║           Data Kita, Bahasa Kita, Masa Depan Kita    ║\n"
        "╚══════════════════════════════════════════════════════╝"
    ).format(version=__version__)

    if Console:
        console = Console()
        console.print(Panel(banner.strip(), style="bold green"))
    else:
        print(banner)


def _show_python_code(console: Console, python_code: str, title: str = "Generated Python") -> None:
    """Tampilkan kode Python dengan syntax highlighting."""
    console.print()
    console.print(Panel(
        Syntax(python_code, "python", theme="monokai", line_numbers=True),
        title=title,
        border_style="cyan",
    ))


def _show_ast(console: Console, ast_dict: dict, title: str = "AST Tree") -> None:
    """Tampilkan AST dalam format tree."""
    import json
    ast_str = json.dumps(ast_dict, indent=2, ensure_ascii=False)
    console.print()
    console.print(Panel(
        Syntax(ast_str, "json", theme="monokai"),
        title=title,
        border_style="magenta",
    ))


def _show_error(console: Console, error: Exception) -> None:
    """Tampilkan error dengan format yang ramah."""
    error_type = type(error).__name__
    console.print()
    console.print(Panel(
        f"[bold red]❌ {error_type}[/bold red]\n\n{error}",
        title="Error",
        border_style="red",
    ))


if click:
    @click.group()
    @click.version_option(version=__version__, prog_name="NUSADATA")
    def cli() -> None:
        """NUSADATA — Bahasa Pemrograman Data Nusantara 🇮🇩"""
        pass

    @cli.command()
    @click.argument("filename")
    @click.option("--output", "-o", default=None, help="Simpan kode Python ke file")
    @click.option("--debug", is_flag=True, help="Tampilkan kode Python yang dihasilkan")
    @click.option("--show-ast", is_flag=True, help="Tampilkan AST tree")
    @click.option("--no-exec", is_flag=True, help="Jangan eksekusi, hanya generate kode")
    def jalankan(filename: str, output: str | None, debug: bool, show_ast: bool, no_exec: bool) -> None:
        """Jalankan file .nds"""
        path = Path(filename)
        if not path.exists():
            console = Console() if Console else None
            if console:
                _show_error(console, FileNotFoundError(f"File tidak ditemukan: {filename}"))
            else:
                click.echo(f"❌ File tidak ditemukan: {filename}", err=True)
            sys.exit(1)

        if path.suffix != ".nds":
            console = Console() if Console else None
            if console:
                _show_error(console, ValueError(f"File harus berekstensi .nds, dapat: {path.suffix}"))
            else:
                click.echo(f"❌ File harus berekstensi .nds, dapat: {path.suffix}", err=True)
            sys.exit(1)

        try:
            from nusadata.lexer import NusaLexer
            from nusadata.parser import NusaParser
            from nusadata.codegen import CodeGenerator

            source = path.read_text(encoding="utf-8")

            # Lexing
            lexer = NusaLexer()
            tokens = lexer.tokenize(source, filename=str(path))

            # Parsing
            parser = NusaParser()
            ast = parser.parse(tokens)

            # Show AST if requested
            if show_ast:
                console = Console() if Console else None
                if console:
                    _show_ast(console, ast.to_dict(), title=f"AST — {path.name}")

            # Code generation
            codegen = CodeGenerator()
            python_code = codegen.generate(ast)

            # Show generated code if requested
            if debug:
                console = Console() if Console else None
                if console:
                    _show_python_code(console, python_code, title=f"Generated Python — {path.name}")
                else:
                    click.echo("--- Generated Python ---")
                    click.echo(python_code)
                    click.echo("--- End ---")

            # Save to file if output specified
            if output:
                Path(output).write_text(python_code, encoding="utf-8")
                click.echo(f"✅ Kode Python tersimpan ke: {output}")
                return

            # Skip execution if requested
            if no_exec:
                click.echo(python_code)
                return

            # Execute the generated code with friendly error handling
            from nusadata.runtime import nusadata_safe_exec
            success, msg = nusadata_safe_exec(python_code)
            if not success:
                console = Console() if Console else None
                if console:
                    console.print(msg)
                else:
                    click.echo(msg, err=True)
                sys.exit(1)

        except Exception as e:
            # If it's a transpiler error (not runtime), show it directly
            from nusadata.runtime import get_friendly_error
            console = Console() if Console else None
            if console:
                console.print(get_friendly_error(e))
            else:
                click.echo(f"❌ Error: {e}", err=True)
            sys.exit(1)

    @cli.command()
    @click.option("--debug", is_flag=True, help="Tampilkan kode Python di setiap input")
    def mulai(debug: bool) -> None:
        """Mulai mode interaktif (REPL)"""
        _print_banner()

        console = Console() if Console else None
        if console:
            console.print("[bold cyan]Ketik[/bold cyan] [green]\"bantuan\"[/green] untuk bantuan, "
                          "[green]\"keluar\"[/green] untuk keluar.\n")
        else:
            click.echo('Ketik "bantuan" untuk bantuan, "keluar" untuk keluar.\n')

        from nusadata.lexer import NusaLexer
        from nusadata.parser import NusaParser
        from nusadata.codegen import CodeGenerator

        lexer = NusaLexer()
        parser = NusaParser()
        codegen = CodeGenerator()

        # Shared namespace for REPL — variables persist across lines
        exec_globals: dict = {"__name__": "__main__"}

        # Buffer for multi-line input
        buffer: list[str] = []
        indent_level = 0
        history: list[str] = []

        while True:
            try:
                if buffer:
                    # Continuing a block — show continuation prompt
                    prompt = "    " * indent_level + "... "
                else:
                    prompt = "nusadata> "

                line = input(prompt)
            except (EOFError, KeyboardInterrupt):
                if buffer:
                    # Cancel current block
                    buffer.clear()
                    indent_level = 0
                    if console:
                        console.print("\n[yellow]⚠ Input dibatalkan.[/yellow]")
                    else:
                        click.echo("\n⚠ Input dibatalkan.")
                    continue
                if console:
                    console.print("\n[bold green]Sampai jumpa! 👋[/bold green]")
                else:
                    click.echo("\nSampai jumpa! 👋")
                break

            stripped = line.strip()

            # Handle single-line commands
            if not buffer:
                if not stripped:
                    continue

                if stripped in ("keluar", "exit", "quit"):
                    if console:
                        console.print("[bold green]Sampai jumpa! 👋[/bold green]")
                    else:
                        click.echo("Sampai jumpa! 👋")
                    break

                if stripped == "bantuan":
                    help_text = """
[bold cyan]Bantuan NUSADATA:[/bold cyan]

  [green]punya[/green] nama = "Budi"              → Deklarasi variabel
  [green]tampilin[/green] "Halo"                  → Cetak output
  [green]masukin[/green] data dari "f.csv"        → Baca CSV
  [green]gambarrin[/green] data pakai "batang"    → Visualisasi
  [green]aksi[/green] sapa(nama):                  → Definisi fungsi
  [green]kalo[/green] x > 5:                       → Kondisi
  [green]ulang[/green] i dari 1 sampai 5:          → Perulangan

  [bold]Perintah REPL:[/bold]
  [green]bantuan[/green]    → Tampilkan bantuan ini
  [green]keluar[/green]     → Keluar dari REPL
  [green]bersihkan[/green]  → Bersihkan layar
  [green]riwayat[/green]    → Lihat riwayat perintah
  [green]variabel[/green]   → Lihat semua variabel
"""
                    if console:
                        console.print(Panel(help_text.strip(), title="📖 Bantuan", border_style="cyan"))
                    else:
                        click.echo(help_text)
                    continue

                if stripped == "bersihkan":
                    import os
                    os.system("cls" if os.name == "nt" else "clear")
                    _print_banner()
                    continue

                if stripped == "riwayat":
                    if history:
                        if console:
                            for i, cmd in enumerate(history[-20:], 1):
                                console.print(f"  {i:3d}  {cmd}")
                        else:
                            for i, cmd in enumerate(history[-20:], 1):
                                click.echo(f"  {i:3d}  {cmd}")
                    else:
                        if console:
                            console.print("[dim]Belum ada riwayat.[/dim]")
                        else:
                            click.echo("Belum ada riwayat.")
                    continue

                if stripped == "variabel":
                    vars_dict = {k: v for k, v in exec_globals.items() if not k.startswith('_')}
                    if vars_dict:
                        if console:
                            table = Table(title="📋 Variabel", border_style="cyan")
                            table.add_column("Nama", style="green")
                            table.add_column("Tipe", style="yellow")
                            table.add_column("Nilai")
                            for k, v in vars_dict.items():
                                val_str = repr(v)
                                if len(val_str) > 40:
                                    val_str = val_str[:37] + "..."
                                table.add_row(k, type(v).__name__, val_str)
                            console.print(table)
                        else:
                            for k, v in vars_dict.items():
                                click.echo(f"  {k}: {type(v).__name__} = {repr(v)[:40]}")
                    else:
                        if console:
                            console.print("[dim]Belum ada variabel.[/dim]")
                        else:
                            click.echo("Belum ada variabel.")
                    continue

            # Accumulate lines into buffer
            buffer.append(line)

            # Check if we need more lines (block is not closed)
            current_stripped = stripped if stripped else (buffer[-2].strip() if len(buffer) > 1 else "")

            # Determine if block is expected after this line
            needs_more = False
            if stripped.endswith(":") and any(
                current_stripped.startswith(kw) for kw in _BLOCK_STARTERS
            ):
                needs_more = True
                indent_level = len(line) - len(line.lstrip()) + 4

            # If last line has content at same or lower indent, block might be done
            if not needs_more and buffer and stripped:
                current_indent = len(line) - len(line.lstrip())
                if current_indent < indent_level and indent_level > 0:
                    # Dedented — end of block, re-process the dedented line
                    dedented_line = buffer.pop()
                    full_code = "\n".join(buffer)
                    buffer.clear()
                    indent_level = 0

                    # Execute the block
                    _execute_repl_line(full_code, lexer, parser, codegen, exec_globals, console)

                    # Re-process the dedented line
                    buffer.append(dedented_line)
                    continue

            # If not in a block, execute immediately
            if not needs_more and indent_level == 0:
                full_code = "\n".join(buffer)
                buffer.clear()
                history.append(full_code.strip())
                _execute_repl_line(full_code, lexer, parser, codegen, exec_globals, console)

        # Execute any remaining buffer
        if buffer:
            full_code = "\n".join(buffer)
            _execute_repl_line(full_code, lexer, parser, codegen, exec_globals, console)


    def _execute_repl_line(
        code: str,
        lexer: "NusaLexer",
        parser: "NusaParser",
        codegen: "CodeGenerator",
        exec_globals: dict,
        console: "Console | None",
    ) -> None:
        """Parse, transpile, dan eksekusi satu blok kode di REPL."""
        try:
            tokens = lexer.tokenize(code)
            ast = parser.parse(tokens)
            python_code = codegen.generate(ast)
            from nusadata.runtime import nusadata_safe_exec
            success, msg = nusadata_safe_exec(python_code, exec_globals)
            if not success:
                if console:
                    console.print(msg)
                else:
                    click.echo(msg, err=True)
        except Exception as e:
            from nusadata.runtime import get_friendly_error
            if console:
                console.print(get_friendly_error(e))
            else:
                click.echo(f"❌ Error: {e}", err=True)

    @cli.command()
    @click.argument("project_name")
    def buat(project_name: str) -> None:
        """Buat project baru"""
        project_dir = Path(project_name)
        if project_dir.exists():
            click.echo(f"❌ Direktori '{project_name}' sudah ada.", err=True)
            sys.exit(1)

        project_dir.mkdir(parents=True)

        # Create project structure
        (project_dir / "src").mkdir()
        (project_dir / "tests").mkdir()
        (project_dir / "data").mkdir()
        (project_dir / "output").mkdir()

        # Create main.nds
        (project_dir / "main.nds").write_text(
            '// Selamat datang di NUSADATA!\n'
            '// Tulis kode kamu di sini\n\n'
            'tampilin "Halo, Dunia!"\n',
            encoding="utf-8",
        )

        # Create example.nds
        (project_dir / "example.nds").write_text(
            '// Contoh Program NUSADATA\n'
            '// ========================\n\n'
            '// 1. Variabel\n'
            'punya nama = "NUSADATA"\npunya versi = 1\n\n'
            '// 2. Tampilin\n'
            'tampilin "Halo dari " + nama + "!"\n\n'
            '// 3. Kondisi\n'
            'kalo versi >= 1:\n'
            '    tampilin "Versi stabil"\n\n'
            '// 4. Fungsi\n'
            'aksi tambah(a, b):\n'
            '    balikin a + b\n\n'
            'punya hasil = tambah(3, 4)\n'
            'tampilin "3 + 4 = " + teks(hasil)\n',
            encoding="utf-8",
        )

        # Create README
        (project_dir / "README.md").write_text(
            f"# {project_name}\n\n"
            "Project NUSADATA 🇮🇩\n\n"
            "## Cara menjalankan\n\n"
            "```bash\n"
            f"# Jalankan program utama\n"
            f"nusadata jalankan main.nds\n\n"
            f"# Lihat kode Python yang dihasilkan\n"
            f"nusadata jalankan main.nds --debug\n\n"
            f"# Mulai mode interaktif\n"
            f"nusadata mulai\n"
            "```\n",
            encoding="utf-8",
        )

        # Create .gitignore
        (project_dir / ".gitignore").write_text(
            "# NUSADATA\n"
            "__pycache__/\n"
            "*.pyc\n"
            ".pytest_cache/\n"
            "output/\n"
            "*.egg-info/\n"
            "dist/\n"
            "build/\n"
            ".venv/\n",
            encoding="utf-8",
        )

        console = Console() if Console else None
        if console:
            console.print(f"\n[bold green]✅ Project '{project_name}' berhasil dibuat! 🎉[/bold green]\n")
            table = Table(show_header=False, border_style="dim")
            table.add_column("Item", style="cyan")
            table.add_row(f"📁 {project_name}/")
            table.add_row("   ├── main.nds          ← Program utama")
            table.add_row("   ├── example.nds       ← Contoh program")
            table.add_row("   ├── README.md")
            table.add_row("   ├── .gitignore")
            table.add_row("   ├── src/")
            table.add_row("   ├── tests/")
            table.add_row("   ├── data/")
            table.add_row("   └── output/")
            console.print(table)
            console.print(f"\n[dim]Jalankan:[/dim] [bold]nusadata jalankan {project_name}/main.nds[/bold]\n")
        else:
            click.echo(f"✅ Project '{project_name}' berhasil dibuat! 🎉")
            click.echo(f"   📁 {project_name}/")
            click.echo(f"   ├── main.nds")
            click.echo(f"   ├── example.nds")
            click.echo(f"   ├── README.md")
            click.echo(f"   ├── .gitignore")
            click.echo(f"   ├── src/")
            click.echo(f"   ├── tests/")
            click.echo(f"   ├── data/")
            click.echo(f"   └── output/")

    @cli.command(name="install")
    @click.argument("package_name", required=False, default=None)
    @click.option("--list", "list_packages", is_flag=True, help="Lihat semua packages")
    @click.option("--no-deps", is_flag=True, help="Jangan install dependencies")
    def install_cmd(package_name: str | None, list_packages: bool, no_deps: bool) -> None:
        """Install package NUSADATA"""
        from nusadata.packages import PackageRegistry

        console = Console() if Console else None

        # Handle --list flag
        if list_packages:
            packages = PackageRegistry.get_available_packages()
            if console:
                table = Table(title="📦 Packages tersedia", border_style="cyan")
                table.add_column("Nama", style="green")
                table.add_column("Versi", style="yellow")
                table.add_column("Deskripsi")
                for name, info in packages.items():
                    table.add_row(name, info.get("version", "?"), info.get("description", ""))
                console.print()
                console.print(table)
                console.print()
            else:
                click.echo("📦 Packages tersedia:")
                for name, info in packages.items():
                    click.echo(f"  {name} ({info.get('version', '?')}) - {info.get('description', '')}")
            return

        if not package_name:
            if console:
                console.print("[yellow]⚠  Tentukan nama package. Gunakan 'nusadata install --list' untuk melihat semua packages.[/yellow]")
            else:
                click.echo("⚠  Tentukan nama package. Gunakan 'nusadata install --list' untuk melihat semua packages.")
            return

        # Check if package exists
        info = PackageRegistry.get_package_info(package_name)
        if not info:
            if console:
                _show_error(console, ValueError(f"Package '{package_name}' tidak ditemukan. Gunakan 'nusadata install --list' untuk melihat semua packages."))
            else:
                click.echo(f"❌ Package '{package_name}' tidak ditemukan.", err=True)
                click.echo("   Gunakan 'nusadata install --list' untuk melihat semua packages.", err=True)
            sys.exit(1)

        # Check if already installed
        installed = PackageRegistry.get_installed_packages()
        if package_name in installed:
            if console:
                console.print(f"[yellow]⚠️  Package '{package_name}' sudah terinstall.[/yellow]")
            else:
                click.echo(f"⚠️  Package '{package_name}' sudah terinstall.")
            return

        # Install
        if console:
            console.print(f"\n📦 Installing [green]{package_name}[/green]...")
        else:
            click.echo(f"📦 Installing {package_name}...")

        if not no_deps:
            deps = info.get("dependencies", [])
            if deps:
                if console:
                    console.print(f"   Dependencies: {', '.join(deps)}")
                else:
                    click.echo(f"   Dependencies: {', '.join(deps)}")

        success = PackageRegistry.install_package(package_name)

        if success:
            if console:
                console.print(f"\n[bold green]✅ Package '{package_name}' berhasil diinstall![/bold green]")
                console.print(f"   Versi: {info.get('version', '?')}")
                console.print(f"   Deskripsi: {info.get('description', '')}\n")
            else:
                click.echo(f"✅ Package '{package_name}' berhasil diinstall!")
        else:
            if console:
                _show_error(console, RuntimeError(f"Gagal install package '{package_name}'"))
            else:
                click.echo(f"❌ Gagal install package '{package_name}'", err=True)
            sys.exit(1)

    @cli.command()
    def packages() -> None:
        """Lihat semua packages yang tersedia"""
        from nusadata.packages import PackageRegistry

        console = Console() if Console else None
        packages = PackageRegistry.get_available_packages()
        installed = PackageRegistry.get_installed_packages()

        if console:
            table = Table(title="📦 NUSADATA Packages", border_style="cyan")
            table.add_column("Nama", style="green")
            table.add_column("Versi", style="yellow")
            table.add_column("Status")
            table.add_column("Deskripsi")
            for name, info in packages.items():
                status = "✅ Installed" if name in installed else "⬜ Available"
                table.add_row(name, info.get("version", "?"), status, info.get("description", ""))
            console.print()
            console.print(table)
            console.print(f"\n[dim]Total: {len(packages)} packages, {len(installed)} installed[/dim]\n")
        else:
            click.echo("📦 NUSADATA Packages:")
            for name, info in packages.items():
                status = "[installed]" if name in installed else ""
                click.echo(f"  {name} ({info.get('version', '?')}) {status} - {info.get('description', '')}")

    @cli.command()
    @click.argument("filename")
    @click.option("--output", "-o", default=None, help="Output Python file")
    def kompile(filename: str, output: str | None) -> None:
        """Compile file .nds ke Python"""
        path = Path(filename)
        if not path.exists():
            click.echo(f"❌ File tidak ditemukan: {filename}", err=True)
            sys.exit(1)

        if path.suffix != ".nds":
            click.echo(f"❌ File harus berekstensi .nds, dapat: {path.suffix}", err=True)
            sys.exit(1)

        output_path = output or str(path.with_suffix(".py"))

        try:
            from nusadata.lexer import NusaLexer
            from nusadata.parser import NusaParser
            from nusadata.codegen import CodeGenerator

            source = path.read_text(encoding="utf-8")

            lexer = NusaLexer()
            tokens = lexer.tokenize(source, filename=str(path))

            parser = NusaParser()
            ast = parser.parse(tokens)

            codegen = CodeGenerator()
            python_code = codegen.generate(ast)

            Path(output_path).write_text(python_code, encoding="utf-8")

            console = Console() if Console else None
            if console:
                console.print(f"\n[bold green]✅ Berhasil dikompilasi![/bold green]")
                console.print(f"   📄 {path.name} → [cyan]{output_path}[/cyan]")
                console.print(f"   📏 {len(python_code.splitlines())} baris Python\n")
            else:
                click.echo(f"✅ Berhasil dikompilasi ke: {output_path}")

        except Exception as e:
            console = Console() if Console else None
            if console:
                _show_error(console, e)
            else:
                click.echo(f"❌ Error: {e}", err=True)
            sys.exit(1)

    @cli.command()
    def versi() -> None:
        """Lihat versi NUSADATA"""
        console = Console() if Console else None
        if console:
            table = Table(show_header=False, border_style="cyan", padding=(0, 2))
            table.add_column("Key", style="bold")
            table.add_column("Value")
            table.add_row("Nama", "NUSADATA")
            table.add_row("Versi", __version__)
            table.add_row("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
            table.add_row("Ekstensi", ".nds (Nusadata)")
            console.print()
            console.print(Panel(table, title="🇮🇩 NUSADATA", border_style="green"))
            console.print()
        else:
            click.echo(f"NUSADATA v{__version__}")
            click.echo(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

    @cli.command()
    def test() -> None:
        """Jalankan test suite"""
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
            capture_output=False,
        )
        sys.exit(result.returncode)

    @cli.command()
    def dokumentasi() -> None:
        """Lihat dokumentasi"""
        console = Console() if Console else None
        if console:
            docs_table = Table(title="📚 Dokumentasi NUSADATA", border_style="cyan")
            docs_table.add_column("Link", style="cyan")
            docs_table.add_column("Deskripsi")
            docs_table.add_row("🌐 https://docs.nusadata.dev", "Dokumentasi utama")
            docs_table.add_row("📖 Tutorial", "https://docs.nusadata.dev/tutorial")
            docs_table.add_row("📋 API Reference", "https://docs.nusadata.dev/api")
            docs_table.add_row("📝 Cheat Sheet", "https://docs.nusadata.dev/cheat-sheet")
            docs_table.add_row("💬 Discord", "https://discord.gg/nusadata")
            console.print()
            console.print(docs_table)
            console.print()
        else:
            click.echo("📚 Dokumentasi NUSADATA:")
            click.echo("   🌐 https://docs.nusadata.dev")
            click.echo("   📖 Tutorial: https://docs.nusadata.dev/tutorial")
            click.echo("   📋 API Reference: https://docs.nusadata.dev/api")
            click.echo("   📝 Cheat Sheet: https://docs.nusadata.dev/cheat-sheet")

else:
    # Fallback if click not available
    def cli() -> None:
        """CLI fallback."""
        print(f"NUSADATA v{__version__}")
        print("Usage: nusadata <command> [args]")
        print("Commands: jalankan, mulai, buat, kompile, versi, test, dokumentasi")


if __name__ == "__main__":
    cli()
