#!/usr/bin/env python
"""Build ``dist/statanim.skill`` (the ZIP you upload to Claude) from ``skills/statanim``.

    python scripts/build_skill.py

Steps: copy the skill, build the current statanim wheel into ``assets/wheels`` (the offline fallback used by
``scripts/setup.sh``), regenerate ``references/api-signatures.md`` from the code, check the frontmatter, and zip
the folder so that ``statanim/SKILL.md`` is at the top level of the archive (what Claude expects).
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_SRC = ROOT / "skills" / "statanim"
SKIP_DIRS = {"evals", "__pycache__", "media"}


def check_frontmatter(skill_dir: Path) -> None:
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, "SKILL.md must start with YAML frontmatter"
    name = re.search(r"^name:\s*(\S+)\s*$", m.group(1), re.M).group(1)
    desc = re.search(r"^description:\s*(.+)$", m.group(1), re.M).group(1)
    assert name == skill_dir.name, f"name '{name}' must match the folder '{skill_dir.name}'"
    assert re.fullmatch(r"[a-z0-9-]{1,64}", name), "name: lowercase letters, digits, hyphens, max 64 chars"
    assert 0 < len(desc) <= 1024, f"description is {len(desc)} characters (limit 1024)"
    for ref in re.findall(r"`((?:references|assets|scripts)/[\w./-]+)`", text):
        assert (skill_dir / ref).exists() or "*" in ref or "<" in ref or "..." in ref, f"SKILL.md mentions missing file {ref}"
    print(f"frontmatter ok (name={name}, description {len(desc)} chars)")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        skill = tmp / "statanim"
        shutil.copytree(SKILL_SRC, skill, ignore=shutil.ignore_patterns(*SKIP_DIRS))

        src = tmp / "src"                                       # build from a clean copy: no build/ dirs in the repo
        shutil.copytree(ROOT, src, ignore=shutil.ignore_patterns(".git", "videos", "docs", "notebooks", "skills", "dist",
                                                                 "build", "*.egg-info", "__pycache__", "media", ".pytest_cache"))
        wheels = skill / "assets" / "wheels"
        for old in wheels.glob("*.whl"):
            old.unlink()
        subprocess.run([sys.executable, "-m", "build", "--wheel", "--outdir", str(wheels), str(src)], check=True,
                       stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "gen_skill_reference.py"), str(skill / "references" / "api-signatures.md")],
                       check=True, stdout=subprocess.DEVNULL)
        (wheels / "README.md").unlink(missing_ok=True)
        check_frontmatter(skill)

        out = ROOT / "dist" / "statanim.skill"
        out.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(skill.rglob("*")):
                if f.is_file():
                    z.write(f, Path("statanim") / f.relative_to(skill))
        names = zipfile.ZipFile(out).namelist()
        assert all(n.startswith("statanim/") for n in names) and "statanim/SKILL.md" in names
        print(f"wrote {out} ({out.stat().st_size // 1024} KB, {len(names)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
