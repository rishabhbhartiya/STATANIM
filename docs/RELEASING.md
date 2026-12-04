# Releasing statanim

## First release of this version line: 0.1.9 -> 0.2.0, step by step

**Which version?** `0.2.0`. It adds a lot (13 new topics, `statanim.quick`, optional LaTeX, Python 3.10 import fix),
renames duplicate classes and keyword arguments (the old names still work and emit a `DeprecationWarning`), and fixes
crashes. While the major version is 0, a minor bump (0.1 -> 0.2) is the convention for "new features plus some API
changes"; `0.1.10` would hide that. `pyproject.toml` already says `0.2.0`. A PyPI version can never be re-uploaded or
overwritten (not even after deleting it), so every upload below is final: that is why there is a test step first.

### A. Pre-flight (on your machine, in the repository)

```bash
pip install -e ".[dev]"
python scripts/gen_exports.py --check
pytest --run-render                       # ~3 min
sphinx-build -W -b html docs/source docs/_build/html
rm -rf dist build *.egg-info
python -m build                           # creates dist/statanim-0.2.0.tar.gz and ...-py3-none-any.whl
twine check dist/*                        # must say PASSED twice
```

### B. Test exactly what you will upload, in a clean environment

```bash
python -m venv /tmp/t
/tmp/t/bin/pip install dist/statanim-0.2.0-py3-none-any.whl        # Windows: C:\temp\t\Scripts\pip
mkdir /tmp/clean && cd /tmp/clean                                  # NOT inside the repository
/tmp/t/bin/python /path/to/STATANIM/scripts/smoke_test.py          # must end with: SMOKE TEST PASSED
```

`smoke_test.py` imports from the installed copy (not the source), checks the metadata, the top-level exports and
input validation, renders six real videos at low quality and one full animated video.

### C. Optional dress rehearsal on TestPyPI (recommended for this release)

TestPyPI is a separate copy of PyPI for practice. It checks the upload itself, the project page and the README.

1. Create an account at <https://test.pypi.org/account/register/> and an API token (Account settings -> API tokens).
2. Temporarily change `version` in `pyproject.toml` to `0.2.0rc1` (do not commit it) and rebuild:
   `rm -rf dist build *.egg-info && python -m build && twine check dist/*`
3. Upload (user name `__token__`, password = the token):
   `twine upload --repository testpypi dist/*`
4. Open <https://test.pypi.org/project/statanim/0.2.0rc1/>: check the description renders. (The GIFs only appear
   after the files exist on GitHub `main`, see D1.)
5. Install it in a **new** venv. Install the dependencies from the real PyPI first, then only statanim from TestPyPI
   (TestPyPI can contain unrelated packages with the same names as dependencies):
   ```bash
   python -m venv /tmp/tp
   /tmp/tp/bin/pip install manim scipy numpy colour
   /tmp/tp/bin/pip install --no-deps --index-url https://test.pypi.org/simple/ statanim==0.2.0rc1
   cd /tmp/clean && /tmp/tp/bin/python /path/to/STATANIM/scripts/smoke_test.py
   ```
6. If something is wrong: fix it, bump to `0.2.0rc2` and repeat (TestPyPI also never accepts the same file twice).
7. Put `version = "0.2.0"` back (`git checkout pyproject.toml`) before the real release.

### D. The real release

1. Update the heading in `CHANGELOG.md` (`## [0.2.0] - unreleased` -> `## [0.2.0] - YYYY-MM-DD`), commit and
   **push to GitHub first** (`git push origin main`). The README GIFs and links are loaded from GitHub at the time
   people open the PyPI page, and a PyPI description cannot be edited after upload.
2. `rm -rf dist build *.egg-info && python -m build && twine check dist/*`
3. `twine upload dist/*` (user name `__token__`, password = a PyPI API token; after the first upload create a token
   limited to the `statanim` project).
4. Wait a minute, then verify like a stranger would:
   ```bash
   python -m venv /tmp/final && /tmp/final/bin/pip install --no-cache-dir statanim==0.2.0
   cd /tmp/clean && /tmp/final/bin/python /path/to/STATANIM/scripts/smoke_test.py
   ```
   and open <https://pypi.org/project/statanim/0.2.0/> (README, images, links, "Requires: Python >=3.10").
5. Tag and publish the GitHub release with the skill attached:
   ```bash
   git tag v0.2.0 && git push --tags
   python scripts/build_skill.py          # creates dist/statanim.skill
   ```
   then GitHub -> Releases -> *Draft a new release* -> choose `v0.2.0`, paste the CHANGELOG section, attach
   `dist/statanim.skill`. (Or let `.github/workflows/release.yml` do this; see below.)

### If a published release turns out to be broken

You cannot delete-and-reupload a version. On pypi.org open the release -> *Manage* -> **Yank** (pip stops choosing
it unless pinned), fix the problem and publish `0.2.1`. The Claude skill bundles a wheel and pip skips a reinstall of
an equal version number, so after any fix bump the version and rebuild the skill (`python scripts/build_skill.py`).

---

Where each thing is published:

| What | Where | How |
|---|---|---|
| Library (`pip install statanim`) | PyPI | tag `vX.Y.Z` (automatic) or `python -m build && twine upload dist/*` |
| Source, issues, the skill source | GitHub `rishabhbhartiya/STATANIM` (this repo; the skill lives in `skills/statanim/`) | `git push` |
| `statanim.skill` (upload to Claude) | GitHub Releases, attached to the tag | built by `scripts/build_skill.py`, attached automatically |
| Documentation | Read the Docs (builds from this repo) | nothing to do after the first import |
| Demo GIFs / landing page | `videos/`, `index.html` (GitHub Pages) | `python scripts/make_gifs.py` when scenes change |

## Checklist for a release

1. `CHANGELOG.md`: rename `[X.Y.Z] - unreleased` to the date and fill in anything missing.
2. `pyproject.toml`: set `version`. (The bundled skill wheel and the PyPI package must not share a version number
   with different content, because pip skips a reinstall of an equal version.)
3. `python scripts/gen_exports.py && pytest --run-render` and `sphinx-build -W -b html docs/source docs/_build/html`.
4. `python scripts/build_skill.py` and try `dist/statanim.skill` once in Claude.
5. Commit, then `git tag vX.Y.Z && git push --tags`. The `Release` workflow builds everything, creates the GitHub
   release with the wheel, the sdist and `statanim.skill`, and publishes to PyPI.

## One-time setup

**PyPI trusted publishing** (optional; the manual `twine upload` above works without it. The `pypi` job in `release.yml`
stays off until you create the repository variable `PUBLISH_TO_PYPI` = `true`): on pypi.org open the project -> *Publishing* -> add a GitHub
publisher with owner `rishabhbhartiya`, repository `STATANIM`, workflow `release.yml`, environment `pypi`. Create
the matching environment (`pypi`) in the GitHub repository settings. Without it, upload manually with `twine`.

**Read the Docs**: import the repository once; `.readthedocs.yaml` is already in the repo.

## The Claude skill

`skills/statanim/` follows the open Agent Skills layout (`SKILL.md` + `scripts/`, `references/`, `assets/`).
Ways to use or share it:

- **Claude Code**: copy `skills/statanim/` to `~/.claude/skills/statanim/` (all projects) or `.claude/skills/statanim/`
  (one project).
- **claude.ai**: build or download `statanim.skill`, then Customize -> Skills -> `+` -> *Upload a skill*. On Team and
  Enterprise plans the skill can then be shared or published to the organisation from the same page.
- **Other agents** that support Agent Skills: point them at the `skills/statanim` folder of this repository.
- **A directory listing** (optional): a skill can be bundled into a plugin and submitted to Claude's plugin directory,
  where Anthropic reviews it before listing; see https://claude.com/docs/plugins/submit.md.

The skill installs statanim and Manim itself on first use (`scripts/setup.sh`), so the sandbox it runs in needs access
to PyPI (or the bundled wheel for statanim plus an existing Manim). After changing the library, regenerate the
signature reference with `python scripts/gen_skill_reference.py skills/statanim/references/api-signatures.md`
(a test fails when it is out of date).
