"""Export the MEFAMM marimo notebook as slides and/or a handout.

  python tools/build.py slides --nb lectures/mefamm_aula_fem/mefamm_aula_fem.py
  python tools/build.py handout --nb lectures/mefamm_aula_fem/mefamm_aula_fem.py
  python tools/build.py all --nb lectures/mefamm_aula_fem/mefamm_aula_fem.py

slides : keeps the notebook's slides layout (layout_file) and scales the slide content by ZOOM_SLIDES.
handout   : drops layout_file (vertical page) and hides consecutive duplicate slide headers.

Both builds work on a temporary copy of the notebook, so the source file is never modified.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNIPPETS = ROOT / "tools" / "snippets"

# Scale of the slide content in the slides export. The marimo editor's full-screen slide view is
# ~1.5x larger than the served export at the same window size; this factor compensates for it.
ZOOM_SLIDES = 1.
HEAD_SLIDES = (
    f"<style>.mo-slide-content:not(:has(.capa)) "
    f"{{ zoom: {ZOOM_SLIDES}; }}</style>"
)
HEAD_HANDOUT = (SNIPPETS / "dedupe_head.html").read_text(encoding="utf-8")


def prepare(nb: Path, tmp: Path, keep_layout: bool) -> None:
    """Write the temporary notebook copy next to the original (so public/ and layouts/ still resolve)."""
    src = nb.read_text(encoding="utf-8")

    if not keep_layout:
        src, n = re.subn(r'\n\s*layout_file\s*=\s*"[^"]*"\s*,?', "", src)
        if n != 1:
            print("warning: no layout_file found in marimo.App(...); nothing to strip", file=sys.stderr)

    tmp.write_text(src, encoding="utf-8")


def export(tmp: Path, out: Path, inject: str) -> None:
    shutil.rmtree(out, ignore_errors=True)
    # Run from the notebook's folder so marimo resolves css_file and layout_file correctly.
    subprocess.run(
        [
            sys.executable,
            "-m",
            "marimo",
            "export",
            "html-wasm",
            tmp.name,
            "-o",
            str(out.resolve()),
            "--mode",
            "run",
        ],
        check=True, cwd=tmp.parent,
    )
    index = out / "index.html"
    html = index.read_text(encoding="utf-8")
    if "</head>" not in html:
        sys.exit(f"{index} has no </head>; cannot inject the head snippet")
    index.write_text(html.replace("</head>", inject + "\n</head>", 1), encoding="utf-8")


def build(target: str, nb: Path, out_root: Path) -> None:
    tmp = nb.with_name("_build_tmp.py")
    try:
        prepare(nb, tmp, keep_layout=(target == "slides"))
        export(tmp, out_root / nb.stem / target, HEAD_SLIDES if target == "slides" else HEAD_HANDOUT)
    finally:
        tmp.unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", choices=["slides", "handout", "all"])
    ap.add_argument("--nb", default=os.environ.get("NB"), help="notebook path (or set NB)")
    ap.add_argument("--out", default=str(ROOT / "docs"), help="output root (default: docs/)")
    args = ap.parse_args()
    if not args.nb:
        ap.error("pass --nb or set NB")
    nb = Path(args.nb).resolve()
    for t in ("slides", "handout") if args.target == "all" else (args.target,):
        build(t, nb, Path(args.out))


if __name__ == "__main__":
    main()
