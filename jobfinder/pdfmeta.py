"""ATS metadata, injected in two places for two different reasons.

The master prompt only did the post-hoc pypdf pass. That is not enough here.
The master .tex already hardcodes pdftitle and pdfauthor inside \\hypersetup,
and hyperref writes both the /Info dictionary and (depending on the build) an
XMP packet. pypdf's add_metadata rewrites /Info only, so a post-hoc-only
approach can leave /Info saying "Amazon" while XMP still carries the generic
title, and some parsers read XMP.

So:
  inject_hypersetup()  before compiling — hyperref emits consistent /Info + XMP
  write_info()         after compiling  — adds Creator/Producer/ModDate, which
                                          hyperref does not control
"""
from __future__ import annotations

import re
from datetime import datetime

from .latex import _match_group, latex_escape

# Windows-reserved characters plus the punctuation that shows up in real
# company names: "J.P. Morgan Chase & Co."
_FILENAME_BAD = re.compile(r'[<>:"/\\|?*&,\.\']+')
_FILENAME_WS = re.compile(r"[\s_]+")


def safe_filename(*parts: str) -> str:
    """Build a filesystem-safe basename from name / company / role fragments."""
    cleaned: list[str] = []
    for part in parts:
        if not part:
            continue
        text = _FILENAME_BAD.sub(" ", part)
        text = text.replace("-", " ")
        text = _FILENAME_WS.sub("_", text.strip())
        text = re.sub(r"_+", "_", text).strip("_")
        if text:
            cleaned.append(text)
    name = "_".join(cleaned)
    # Windows also rejects trailing dots/spaces and a few device names.
    name = name.rstrip(". ")
    if name.split("_")[0].upper() in {
        "CON", "PRN", "AUX", "NUL", "COM1", "COM2", "LPT1", "LPT2",
    }:
        name = "file_" + name
    return name or "resume"


def build_title(author: str, company: str = "") -> str:
    return f"{author} - Resume ({company})" if company else f"{author} - Resume"


# ── Pre-compile: rewrite the \hypersetup block ───────────────────────────────
_PDF_KEYS = ("pdftitle", "pdfauthor", "pdfsubject", "pdfkeywords", "pdfcreator",
             "pdfproducer")


def _find_hypersetup(tex: str) -> tuple[int, int] | None:
    """(start, end) span of the whole \\hypersetup{...} call, or None."""
    idx = tex.find(r"\hypersetup")
    if idx == -1:
        return None
    brace = tex.find("{", idx)
    if brace == -1:
        return None
    close = _match_group(tex, brace)
    if close == -1:
        return None
    return idx, close


def _split_top_level(body: str) -> list[str]:
    """Split a hypersetup body on commas that are not inside braces."""
    out, depth, current = [], 0, []
    i, n = 0, len(body)
    while i < n:
        ch = body[i]
        if ch == "\\" and i + 1 < n:
            current.append(body[i : i + 2])
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(current))
            current = []
        else:
            current.append(ch)
        i += 1
    if current:
        out.append("".join(current))
    return out


def inject_hypersetup(
    tex: str,
    title: str,
    author: str,
    subject: str,
    keywords: list[str],
) -> str:
    """Replace the pdf* entries in \\hypersetup, preserving every other option.

    Idempotent: applying twice gives the same result as applying once.
    """
    fields = {
        "pdftitle": title,
        "pdfauthor": author,
        "pdfsubject": subject,
        "pdfkeywords": ", ".join(keywords),
        "pdfcreator": author,
        "pdfproducer": author,
    }
    new_entries = [f"  {key}={{{latex_escape(value)}}}"
                   for key, value in fields.items() if value]

    span = _find_hypersetup(tex)
    if span is None:
        # No hypersetup to amend. Add one immediately before \begin{document}
        # so it still lands after \usepackage{hyperref}.
        block = "\\hypersetup{\n" + ",\n".join(new_entries) + ",\n}\n\n"
        marker = r"\begin{document}"
        if marker in tex:
            return tex.replace(marker, block + marker, 1)
        return tex + "\n" + block

    start, end = span
    body = tex[tex.find("{", start) + 1 : end - 1]
    kept = [
        entry for entry in _split_top_level(body)
        if entry.strip()
        and not any(re.match(rf"\s*{key}\s*=", entry) for key in _PDF_KEYS)
    ]
    entries = [entry.strip() for entry in kept] + [e.strip() for e in new_entries]
    rebuilt = "\\hypersetup{\n" + ",\n".join(f"  {e}" for e in entries) + ",\n}"
    return tex[:start] + rebuilt + tex[end:]


# ── Post-compile: the /Info dictionary ───────────────────────────────────────
def write_info(
    pdf_path: str,
    author: str,
    company: str,
    subject: str,
    keywords: list[str],
    title: str | None = None,
) -> str:
    """Add the fields hyperref does not control. Rewrites the file in place."""
    from pypdf import PdfReader, PdfWriter

    reader = PdfReader(pdf_path)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)

    existing = reader.metadata or {}
    merged = {key: value for key, value in existing.items()
              if isinstance(key, str) and key.startswith("/")}
    merged.update({
        "/Title": title or build_title(author, company),
        "/Author": author,
        "/Subject": subject,
        "/Keywords": ", ".join(keywords),
        "/Creator": author,
        "/Producer": author,
        "/ModDate": datetime.now().strftime("D:%Y%m%d%H%M%S"),
    })
    writer.add_metadata(merged)

    with open(pdf_path, "wb") as handle:
        writer.write(handle)
    return pdf_path


def read_info(pdf_path: str) -> dict[str, str]:
    from pypdf import PdfReader

    meta = PdfReader(pdf_path).metadata or {}
    return {str(k): str(v) for k, v in meta.items()}


def pdf_text(pdf_path: str) -> str:
    """Extracted text, used to score keyword coverage on the real artifact
    rather than on the source we hope compiled."""
    from pypdf import PdfReader

    return "\n".join((page.extract_text() or "")
                     for page in PdfReader(pdf_path).pages)


def page_count(pdf_path: str) -> int:
    from pypdf import PdfReader

    return len(PdfReader(pdf_path).pages)
