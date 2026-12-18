"""Shared helpers for the EzStudy scripts: templates, JSON embedding, file reading."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "assets" / "templates"


def embed_json(data: object) -> str:
    """JSON that is safe inside a <script> element (cannot close it or open a comment)."""
    blob = json.dumps(data, ensure_ascii=False)
    return blob.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def render_template(name: str, data: object) -> str:
    """Fill a template from assets/templates with the shared CSS and the page data."""
    template = (TEMPLATES / name).read_text(encoding="utf-8")
    for marker in ("/*EZSTUDY_BASE_CSS*/", "/*EZSTUDY_DATA*/"):
        if marker not in template:
            raise SystemExit(f"template {name} has no {marker} placeholder")
    base_css = (TEMPLATES / "base.css").read_text(encoding="utf-8")
    return template.replace("/*EZSTUDY_BASE_CSS*/", base_css).replace("/*EZSTUDY_DATA*/", embed_json(data))


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"ERROR: cannot read {path}: {exc}")


def md_cell(text: object) -> str:
    """Make a value safe for one Markdown table cell."""
    return str(text).replace("|", "\\|").replace("\n", "<br>")


def write_outputs(html: str | None, md: str, out: Path | None, md_out: Path | None) -> None:
    """Write the HTML page and the Markdown fallback; print the Markdown for chat."""
    if out and html is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print(f"wrote {out}")
    if md_out:
        md_out.parent.mkdir(parents=True, exist_ok=True)
        md_out.write_text(md, encoding="utf-8")
        print(f"wrote {md_out}")
    print(md)
