from rich.console import Console
from rich.table import Table
from rich.theme import Theme

from ..core.models import REG_NO

custom_theme = Theme({
    "info": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red bold",
    "header": "magenta bold",
    "subtle": "white",
    "accent": "blue bold",
    "highlight": "white on blue",
    "subsection": "bright_cyan",
})

console = Console(theme=custom_theme)


def print_header(title: str) -> None:
    console.rule(f"[header]REG_NO: {REG_NO}  |  {title}[/header]")


def print_section(title: str):
    console.print(f"\n[accent]▶ {title}[/accent]")


def print_subsection(title: str):
    console.print(f"  [subsection]{title}[/subsection]")


def print_kv(key: str, value: str, indent: int = 4):
    console.print(f"{' ' * indent}[info]{key}:[/info] {value}")


def print_success(msg: str):
    console.print(f"  [success]✓ {msg}[/success]")


def print_warning(msg: str):
    console.print(f"  [warning]⚠ {msg}[/warning]")


def print_error(msg: str):
    console.print(f"  [error]✗ {msg}[/error]")


def print_table(title: str, columns: list, rows: list) -> None:
    table = Table(title=title, show_header=True, header_style="header")
    for col in columns:
        table.add_column(col)
    for row in rows:
        table.add_row(*[str(r) for r in row])
    console.print(table)
