"""Terminal output. Plain ASCII box drawing so it survives any Windows codepage."""
from __future__ import annotations

import shutil
import textwrap

WIDTH = 74


def _term_width() -> int:
    return max(60, min(WIDTH, shutil.get_terminal_size((WIDTH, 24)).columns))


def rule(char: str = "-") -> str:
    return char * _term_width()


def hr(char: str = "-") -> None:
    print(rule(char))


def field(label: str, value: str, label_width: int = 12) -> None:
    """Label plus word-wrapped value, aligned under the first line.

    The label prefix is passed to textwrap as initial_indent so the first line
    wraps at the same column as the rest; wrapping the value alone leaves the
    first line label_width+3 characters too long.
    """
    prefix = f"  {label + ':':<{label_width}} "
    print(textwrap.fill(str(value) or "-", width=_term_width(),
                        initial_indent=prefix,
                        subsequent_indent=" " * len(prefix)))


def summary_card(
    *,
    author: str,
    company: str,
    role: str,
    subject: str,
    keywords: list[str],
    changes: str = "",
    pdf_path: str = "",
    tex_path: str = "",
    meta_path: str = "",
    coverage: float | None = None,
    missing_keywords: list[str] | None = None,
    guard_results: list = (),
    provider: str = "",
    model: str = "",
    tokens: tuple[int, int] | None = None,
) -> None:
    from .pdfmeta import build_title

    print()
    hr("=")
    print("  RESUME PIPELINE COMPLETE")
    hr("=")
    field("Title", build_title(author, company))
    field("Author", author)
    field("Role", role)
    field("Subject", subject)
    field("Keywords", ", ".join(keywords) if keywords else "-")
    field("Creator", author)

    if coverage is not None:
        note = f"{coverage}% of JD keywords present in the compiled PDF"
        if missing_keywords:
            note += f" | missing: {', '.join(missing_keywords)}"
        field("ATS score", note)

    if changes:
        hr()
        field("Changes", changes)

    if guard_results:
        hr()
        print("  Guards")
        for result in guard_results:
            mark = "PASS" if result.passed else ("FAIL" if result.blocking
                                                 else "WARN")
            print(f"    [{mark}] {result.name}")
            for problem in result.problems:
                print(textwrap.fill(problem, width=_term_width() - 12,
                                    initial_indent="           - ",
                                    subsequent_indent="             "))
            for note in result.notes:
                print(textwrap.fill(note, width=_term_width() - 12,
                                    initial_indent="           . ",
                                    subsequent_indent="             "))

    hr()
    if pdf_path:
        print(f"  PDF  -> {pdf_path}")
    if tex_path:
        print(f"  TEX  -> {tex_path}")
    if meta_path:
        print(f"  META -> {meta_path}")
    if provider:
        usage = ""
        if tokens:
            usage = f" | {tokens[0]} in / {tokens[1]} out tokens"
        print(f"  via {provider} {model}{usage}")
    hr("=")
    print()


def table(rows: list[dict], columns: list[tuple[str, str, int]]) -> None:
    """columns is a list of (key, heading, width). Width 0 means 'take the rest'."""
    if not rows:
        print("  (nothing to show)")
        return

    total = _term_width()
    fixed = sum(w for _, _, w in columns if w) + 2 * (len(columns) - 1)
    flex = max(12, total - fixed - 2)
    widths = [w if w else flex for _, _, w in columns]

    header = "  " + "  ".join(
        heading[:width].ljust(width)
        for (_, heading, _), width in zip(columns, widths))
    print(header)
    print("  " + "  ".join("-" * width for width in widths))

    for row in rows:
        cells = []
        for (key, _, _), width in zip(columns, widths):
            value = "" if row.get(key) is None else str(row.get(key))
            value = value.replace("\n", " ")
            if len(value) > width:
                value = value[: width - 1] + "." if width > 1 else value[:width]
            cells.append(value.ljust(width))
        print("  " + "  ".join(cells))
    print()


def step(index: int, total: int, message: str) -> None:
    print(f"  [{index}/{total}] {message}")


def ok(message: str) -> None:
    print(f"        + {message}")


def warn(message: str) -> None:
    print(f"        ! {message}")


def fail(message: str) -> None:
    print(f"        x {message}")
