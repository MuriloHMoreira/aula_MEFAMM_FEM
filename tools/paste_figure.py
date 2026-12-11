"""Save the clipboard image (or an image file) to a lecture's public/figures and register its source.

  python tools/paste_figure.py LECTURE_DIR NAME [KEY ["reference text"]] [--from file.png]

LECTURE_DIR : lecture folder, e.g. lectures/mefamm_aula_fem
NAME       : file name without extension; then use figura("NAME.png", fonte="KEY") in the notebook
KEY        : source key in public/figures/refs.json (e.g. bookBeer)
text       : required only if KEY does not exist yet
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageGrab

args = sys.argv[1:]
source = None
if "--from" in args:
    i = args.index("--from")
    source = args[i + 1]
    del args[i:i + 2]
if len(args) < 2:
    sys.exit(__doc__)
lecture, name, key, text = (args + [None, None])[:4]

folder = Path(lecture) / "public" / "figures"
folder.mkdir(parents=True, exist_ok=True)
target = folder / f"{name}.png"
if target.exists():
    sys.exit(f"{target} already exists, pick another name.")

img = Image.open(source) if source else ImageGrab.grabclipboard()
if not isinstance(img, Image.Image):
    sys.exit("No image on the clipboard (on Linux, xclip or wl-paste is required).")

refs_path = folder / "refs.json"
refs = json.loads(refs_path.read_text(encoding="utf-8")) if refs_path.exists() else {}
if key and key not in refs and not text:
    sys.exit(f'Key "{key}" does not exist; pass the reference text as the 4th argument.')

img.save(target)
if key and text:
    refs[key] = text
    refs_path.write_text(json.dumps(refs, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"ok: {target}" + (f'  ->  figura("{name}.png", fonte="{key}")' if key else ""))
