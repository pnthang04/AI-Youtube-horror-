"""Create an empty episode: new_episode.py 002-kuchisake-onna "Working title" """
import json, pathlib, re, sys

name, title = sys.argv[1], sys.argv[2]
if not re.fullmatch(r"\d{3}-[a-z0-9]+(-[a-z0-9]+)*", name):
    sys.exit("Name must look like 002-kuchisake-onna")
ep = pathlib.Path(__file__).resolve().parent.parent / "episodes" / name
ep.mkdir()  # fails if it already exists, so nothing is overwritten
for d in ("research", "script", "storyboard", "assets", "audio", "render", "qa", "publishing/analytics"):
    (ep / d).mkdir(parents=True)
stages = ("competitor", "research", "script", "voice", "storyboard", "preview", "render", "qa", "publishing", "analytics")
(ep / "status.json").write_text(json.dumps({"id": name, "title": title, "stages": dict.fromkeys(stages, "todo"), "note": ""}, indent=1, ensure_ascii=False), encoding="utf-8")
(ep / "research/sources.md").write_text("# Sources\n| id | title | url | status |\n|---|---|---|---|\n", encoding="utf-8")
(ep / "research/claims.md").write_text("# Claims\n| id | claim | LEGEND/FACT/FICTION | sources |\n|---|---|---|---|\n", encoding="utf-8")
print("Created", ep)
