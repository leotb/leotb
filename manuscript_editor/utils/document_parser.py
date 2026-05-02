"""Load a manuscript from .txt, .md, or .docx into a plain string."""

import pathlib


def load_manuscript(path: str | pathlib.Path) -> str:
    """Return the full text of a manuscript file as a plain string.

    Supports .txt, .md (read as-is), and .docx (paragraph text extracted).
    """
    p = pathlib.Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Manuscript not found: {p}")

    suffix = p.suffix.lower()

    if suffix in (".txt", ".md"):
        return p.read_text(encoding="utf-8")

    if suffix == ".docx":
        return _load_docx(p)

    raise ValueError(f"Unsupported file type '{suffix}'. Use .txt, .md, or .docx.")


def _load_docx(path: pathlib.Path) -> str:
    try:
        from docx import Document  # python-docx
    except ImportError as exc:
        raise ImportError(
            "python-docx is required for .docx files: pip install python-docx"
        ) from exc

    doc = Document(str(path))
    paragraphs = [para.text for para in doc.paragraphs]
    return "\n".join(paragraphs)
