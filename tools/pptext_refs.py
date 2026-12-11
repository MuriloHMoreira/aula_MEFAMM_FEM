"""Import citations (key + text) from a pptext JSON into a lecture's public/figures/refs.json.

  python tools/pptext_refs.py LECTURE_DIR lecture.json [--overwrite]

Existing keys are kept unless --overwrite is given. pptext reads the notes block
  [CITATIONS]
  key | reference text
  [/CITATIONS]
(the separator is " | ") into slides[].citations = [{"key": ..., "text": ...}].
"""
import json
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
overwrite = "--overwrite" in sys.argv
if len(args) != 2:
    sys.exit(__doc__)

lecture, source = args
data = json.loads(Path(source).read_text(encoding="utf-8"))
path = Path(lecture) / "public" / "figures" / "refs.json"
path.parent.mkdir(parents=True, exist_ok=True)
refs = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

changed = 0
for slide in data.get("slides", []):
    for c in slide.get("citations", []):
        key, text = c["key"], c["text"].strip()
        if key in refs and refs[key] != text and not overwrite:
            print(f'warning: key "{key}" already has a different text; keeping the existing one', file=sys.stderr)
            continue
        if refs.get(key) != text:
            changed += 1
        refs[key] = text
path.write_text(json.dumps(refs, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{changed} source(s) added/updated; {len(refs)} total in {path}")
