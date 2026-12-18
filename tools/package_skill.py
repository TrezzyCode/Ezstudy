#!/usr/bin/env python3
"""Build the release zip of the EzStudy skill.

The zip holds one top-level folder, ``ezstudy/``, with SKILL.md at its root. That is the
layout claude.ai / Cowork accept as an upload and other Agent Skills tools can unpack
into their skills folder.

    python tools/package_skill.py            # -> dist/ezstudy-v<version>.zip

Standard library only. Caches, compiled files and OS clutter are left out; the script
refuses to build if the skill folder holds anything that looks like a secret.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "ezstudy"
SKIP_DIRS = {"__pycache__", ".pytest_cache", "ezstudy-out", "node_modules"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}
SKIP_SUFFIXES = {".pyc", ".pyo"}
SECRET_NAMES = re.compile(r"(^\.env|\.pem$|\.key$|credentials|secret)", re.I)


def skill_version(skill: Path) -> str:
    front = skill.joinpath("SKILL.md").read_text(encoding="utf-8").split("---")[1]
    m = re.search(r'^\s*version:\s*"?([^"\n]+)"?', front, re.M)
    if not m:
        raise SystemExit("SKILL.md has no metadata.version")
    return m.group(1).strip()


def files_to_pack(skill: Path) -> list[Path]:
    out = []
    for f in sorted(skill.rglob("*")):
        rel = f.relative_to(skill)
        if any(part in SKIP_DIRS for part in rel.parts) or not f.is_file():
            continue
        if f.name in SKIP_FILES or f.suffix in SKIP_SUFFIXES:
            continue
        if SECRET_NAMES.search(f.name):
            raise SystemExit(f"refusing to package a file that looks like a secret: {rel}")
        out.append(f)
    return out


def build(skill: Path, dist: Path) -> Path:
    version = skill_version(skill)
    dist.mkdir(parents=True, exist_ok=True)
    out = dist / f"ezstudy-v{version}.zip"
    files = files_to_pack(skill)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            info = zipfile.ZipInfo(str(Path("ezstudy") / f.relative_to(skill)), date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if f.suffix in (".py", ".sh") else 0o644) << 16
            z.writestr(info, f.read_bytes())   # fixed timestamps: the same input gives the same zip
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dist", type=Path, default=ROOT / "dist")
    args = ap.parse_args(argv)
    try:
        from skills_ref.validator import validate   # optional: pip install skills-ref
        problems = validate(SKILL)
        if problems:
            print("skills-ref:", *problems, sep="\n  ")
            return 1
    except ImportError:
        print("note: skills-ref not installed; skipped the format check", file=sys.stderr)
    out = build(SKILL, args.dist)
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
    print(f"wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} ({len(names)} files, "
          f"{out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
