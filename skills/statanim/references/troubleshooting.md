# Troubleshooting

Run `python scripts/check_env.py` first. It shows the versions found and whether `statanim.quick` is available.

| Symptom | Cause and fix |
|---|---|
| `No module named 'manim'` / `'statanim'` | Run `bash scripts/setup.sh`. |
| `cannot import name 'quick'` | An old statanim (< 0.2) is installed. `bash scripts/setup.sh` replaces it with the bundled wheel. |
| `setup.sh` ends with "could not install" | Network blocked. pypi.org and github.com must be reachable (in Claude.ai: network settings). Without network only the bundled wheel works, and Manim itself still needs to download. |
| pip says "externally-managed-environment" | `setup.sh` retries with `--break-system-packages` automatically; run it again if you installed by hand. |
| pangocairo / pycairo build errors | System libraries missing: `apt-get install -y libcairo2-dev libpango1.0-dev pkg-config ffmpeg` (setup.sh does this when it can). |
| LaTeX / `dvisvgm` error | Do not pass `--latex`; the default Unicode mode needs no LaTeX. Only use `--latex` when `latex` and `dvisvgm` both exist. |
| `FileNotFoundError` for an input file | Relative paths resolve against the directory `render.py` was started from. Use an absolute path (uploads: `/mnt/user-data/uploads/...`). |
| `ValueError: ...` from a statanim class | Input validation. The message says what is wrong (e.g. counts negative, fewer than 2 groups, `y_true` without both classes). Fix the data. |
| `UserWarning: ... expected count < 5` | Chi-square cells too small; merge categories or say the test is unreliable. |
| A flat line instead of a curve | A 3-D class (`NormalCurve3D`) in a plain `Scene`; use `ThreeDScene` + camera orientation, or use `quick.normal`. |
| Empty frame after `self.add(obj)` | Layers are hidden until revealed: play the `show_*` steps or call `obj.show_all()`. |
| Curve clipped at the top of a plot | For `bayes_update` leave `y_max` unset (automatic). Other classes clip to the axis by design. |
| Render is slow | Use `--quality low`, fewer `trials`, fewer steps. Measured: high quality is about 5-7x slower than low. |
| Output file not found | `render.py` prints `OUTPUT: <path>`; with no `/mnt/user-data/outputs` it writes to `./statanim_out`. |
| `DeprecationWarning: ... was renamed to ...` | An old statanim class or keyword name. It still works; use the new name from the warning. |
| Squares instead of symbols in text | The system font lacks the glyph. Replace the symbol with words (e.g. "chi-square"). |
| Several videos in one script | `render.py` needs `--scene NAME` with the variable name when more than one `QuickVideo` exists. |
