"""publish_kit.py EPISODE: chapters.txt + description.md per language from publishing/<lang>/{title.txt,intro.md,marks.json}."""
import json, pathlib, sys
root = pathlib.Path("episodes") / sys.argv[1]
for lang in ("en", "vi"):
    d = root / "publishing" / lang
    f = root / f"audio/narration.multi-{lang}.json"  # one video with two audio tracks, if it was made
    P = json.loads((f if f.exists() else root / f"audio/narration.{lang}.json").read_text(encoding="utf-8"))["paragraphs"]
    ch = "\n".join(f"{int(P[int(i)]['start'])//60}:{int(P[int(i)]['start'])%60:02d} {t}" for i, t in json.loads((d / "marks.json").read_text(encoding="utf-8")).items())
    (d / "chapters.txt").write_text(ch + "\n", encoding="utf-8")
    (d / "description.md").write_text((d / "intro.md").read_text(encoding="utf-8").replace("{{chapters}}", ch), encoding="utf-8")
    print(ch, "\n")
