#!/usr/bin/env python3
"""Render a statanim video (or preview frame) from a Python file.

    python scripts/render.py my_video.py                      # medium quality mp4
    python scripts/render.py my_video.py --frame              # fast PNG of the final frame (use this first)
    python scripts/render.py my_video.py --quality low --gif
    python scripts/render.py scenes.py --scene MyScene --quality high --out ./videos

The file may define either
  * a variable holding a ``statanim.quick`` video, e.g. ``video = quick.anova(...)``, or
  * ordinary Manim ``Scene`` classes (pick one with ``--scene`` when there are several).

Formulas use the Unicode fallback unless ``--latex`` is given, so no LaTeX install is needed.
Prints ``OUTPUT: <path>`` for every file it produced.
"""
from __future__ import annotations

import argparse
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QUALITY_FLAG = {"low": "l", "medium": "m", "high": "h", "4k": "k"}
HINTS = [
    ("No module named 'manim'", "manim is not installed -> run: bash scripts/setup.sh"),
    ("No module named 'statanim'", "statanim is not installed -> run: bash scripts/setup.sh"),
    ("cannot import name 'quick'", "installed statanim is too old for quick -> run: bash scripts/setup.sh"),
    ("dvisvgm", "LaTeX tools missing: leave --latex off (the default) to use the Unicode fallback"),
    ("latex error", "LaTeX failed: leave --latex off (the default) to use the Unicode fallback"),
    ("ffmpeg", "ffmpeg is missing -> run: bash scripts/setup.sh"),
    ("FileNotFoundError", "relative file paths resolve against the directory you ran render.py from; use an absolute path (uploads live in /mnt/user-data/uploads)"),
]


def fail(msg: str, detail: str = "") -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    tail = "\n".join(detail.strip().splitlines()[-25:])
    if tail:
        print(tail, file=sys.stderr)
        low = detail.lower()
        for needle, hint in HINTS:
            if needle.lower() in low:
                print(f"HINT: {hint}", file=sys.stderr)
                break
    sys.exit(1)


def default_out() -> Path:
    for cand in ("/mnt/user-data/outputs",):
        if Path(cand).is_dir():
            return Path(cand)
    return Path.cwd() / "statanim_out"


def to_gif(mp4: Path) -> Path:
    gif = mp4.with_suffix(".gif")
    pal = mp4.with_suffix(".palette.png")
    base = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4)]
    vf = "fps=15,scale=720:-1:flags=lanczos"
    r1 = subprocess.run(base + ["-vf", f"{vf},palettegen", str(pal)], capture_output=True, text=True)
    r2 = subprocess.run(base + ["-i", str(pal), "-lavfi", f"{vf}[x];[x][1:v]paletteuse", str(gif)], capture_output=True, text=True)
    pal.unlink(missing_ok=True)
    if r1.returncode or r2.returncode:
        fail("gif conversion failed", r1.stderr + r2.stderr)
    return gif


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--scene", help="scene class name, or the variable name of a quick video")
    ap.add_argument("--quality", default="medium", choices=sorted(QUALITY_FLAG))
    ap.add_argument("--frame", action="store_true", help="render only the final frame as a PNG (fast)")
    ap.add_argument("--gif", action="store_true", help="also produce a GIF")
    ap.add_argument("--out", help="output directory (default: /mnt/user-data/outputs if it exists, else ./statanim_out)")
    ap.add_argument("--name", help="output file name without extension")
    ap.add_argument("--latex", action="store_true", help="use real LaTeX for formulas (needs latex + dvisvgm)")
    a = ap.parse_args()

    script = Path(a.script).resolve()
    if not script.is_file():
        fail(f"{script} not found")
    os.environ["STATANIM_NO_LATEX"] = "0" if a.latex else "1"
    out = Path(a.out) if a.out else default_out()
    out.mkdir(parents=True, exist_ok=True)

    try:
        from manim import Scene, config
        from statanim.quick import QuickVideo
    except Exception as exc:
        fail(f"{type(exc).__name__}: {exc}", str(exc))

    scratch = tempfile.mkdtemp(prefix="statanim_media_")
    config.media_dir = scratch          # Manim's text/SVG cache and renders stay out of the working directory

    try:
        ns = runpy.run_path(str(script), run_name="statanim_user_script")
    except SystemExit:
        raise
    except BaseException as exc:
        import traceback
        fail(f"your script raised {type(exc).__name__}: {exc}", traceback.format_exc())

    videos = {k: v for k, v in ns.items() if isinstance(v, QuickVideo)}
    scenes = {k: v for k, v in ns.items() if isinstance(v, type) and issubclass(v, Scene) and v is not Scene
              and v.__module__ == "statanim_user_script"}
    produced: list[Path] = []

    tmp = scratch
    if True:
        if videos and (not a.scene or a.scene in videos):
            if len(videos) > 1 and not a.scene:
                fail(f"several quick videos found ({', '.join(videos)}); choose one with --scene NAME")
            name, video = next(iter(videos.items())) if not a.scene else (a.scene, videos[a.scene])
            try:
                path = video.render(quality=a.quality, media_dir=tmp, last_frame=a.frame, output=a.name or None)
            except Exception as exc:
                import traceback
                fail(f"render failed: {type(exc).__name__}: {exc}", traceback.format_exc())
            dest = out / (f"{a.name or video.slug}{'_frame.png' if a.frame else path.suffix}")
            shutil.copy(path, dest)
            produced.append(dest)
            if a.gif and not a.frame:
                produced.append(to_gif(dest))
        elif scenes or a.scene:
            if len(scenes) > 1 and not a.scene:
                fail(f"several scenes found ({', '.join(scenes)}); choose one with --scene NAME")
            scene = a.scene or next(iter(scenes))
            cmd = [sys.executable, "-m", "manim", f"-q{QUALITY_FLAG[a.quality]}", "--disable_caching", "--progress_bar", "none",
                   "--media_dir", tmp, str(script), scene]
            if a.frame:
                cmd.insert(3, "-s")
            r = subprocess.run(cmd, capture_output=True, text=True, env=os.environ.copy())
            if r.returncode:
                fail(f"manim failed for scene {scene}", r.stdout + "\n" + r.stderr)
            files = sorted(Path(tmp).rglob("*.png" if a.frame else "*.mp4"), key=lambda p: p.stat().st_mtime)
            files = [f for f in files if "partial_movie_files" not in f.parts]
            if not files:
                fail("manim produced no output", r.stdout + r.stderr)
            dest = out / (f"{a.name or scene}{'_frame.png' if a.frame else '.mp4'}")
            shutil.copy(files[-1], dest)
            produced.append(dest)
            if a.gif and not a.frame:
                produced.append(to_gif(dest))
        else:
            fail("found neither a quick video variable (e.g. `video = quick.anova(...)`) nor a Manim Scene class in the script")

    shutil.rmtree(scratch, ignore_errors=True)
    for p in produced:
        print(f"OUTPUT: {p}  ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
