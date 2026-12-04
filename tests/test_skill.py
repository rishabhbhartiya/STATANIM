"""The Claude skill in skills/statanim stays in sync with the library."""
import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "statanim"
TEMPLATES = sorted((SKILL / "assets" / "templates").glob("quick_*.py"))


def test_skill_frontmatter_and_references():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m
    name = re.search(r"^name:\s*(\S+)", m.group(1), re.M).group(1)
    desc = re.search(r"^description:\s*(.+)$", m.group(1), re.M).group(1)
    assert name == SKILL.name == "statanim" and 0 < len(desc) <= 1024
    for ref in re.findall(r"`((?:references|assets)/[\w./-]+)`", text):
        if "*" not in ref and "..." not in ref:
            assert (SKILL / ref).exists(), ref
    assert len(text.splitlines()) < 500


def test_signature_reference_is_up_to_date(tmp_path):
    out = tmp_path / "sig.md"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "gen_skill_reference.py"), str(out)], check=True,
                   capture_output=True)
    assert out.read_text(encoding="utf-8") == (SKILL / "references" / "api-signatures.md").read_text(encoding="utf-8"), \
        "run: python scripts/gen_skill_reference.py skills/statanim/references/api-signatures.md"


@pytest.mark.parametrize("template", TEMPLATES, ids=lambda p: p.stem)
def test_quick_templates_build_a_video(template, tmp_path, monkeypatch):
    from statanim.quick import QuickVideo
    monkeypatch.chdir(tmp_path)
    ns = runpy.run_path(str(template))
    assert isinstance(ns["video"], QuickVideo)


def test_custom_story_template_defines_a_scene():
    from manim import Scene
    ns = runpy.run_path(str(SKILL / "assets" / "templates" / "custom_story.py"), run_name="tpl")
    assert any(isinstance(v, type) and issubclass(v, Scene) and v is not Scene for v in ns.values())


def test_from_csv_template_reads_groups(tmp_path):
    src = (SKILL / "assets" / "templates" / "from_csv.py").read_text(encoding="utf-8")
    csv_path = tmp_path / "data.csv"
    csv_path.write_text("group,value\n" + "\n".join(f"{g},{v}" for g, vs in {"a": [1, 2, 3, 2], "b": [4, 5, 6, 5]}.items() for v in vs))
    code = src.replace("/mnt/user-data/uploads/data.csv", str(csv_path))
    scope = {}
    exec(compile(code, "from_csv.py", "exec"), scope)
    assert scope["video"].slug.startswith("anova_2groups")


def test_setup_script_is_valid_bash():
    subprocess.run(["bash", "-n", str(SKILL / "scripts" / "setup.sh")], check=True)


def test_render_script_runs_a_template(tmp_path):
    import os
    env = dict(os.environ, PYTHONPATH=str(ROOT))      # the repo may not be pip-installed in the test environment
    r = subprocess.run([sys.executable, str(SKILL / "scripts" / "render.py"), str(SKILL / "assets" / "templates" / "quick_anova.py"),
                        "--frame", "--quality", "low", "--out", str(tmp_path)], capture_output=True, text=True, cwd=tmp_path, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert list(tmp_path.glob("*_frame.png")) and not (tmp_path / "media").exists()
