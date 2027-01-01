"""shared_timeline.py EPISODE: one picture for both languages (YouTube: one video, two audio tracks).
Keeps the English pace; where the Vietnamese sentence is longer, the picture waits for it. Writes audio/narration.multi-{en,vi}.{wav,json,srt}."""
import json, pathlib, re, sys
import numpy as np, soundfile as sf
root = pathlib.Path("episodes") / sys.argv[1] / "audio"; GAP = .3
D = {l: json.loads((root / f"narration.{l}.json").read_text(encoding="utf-8")) for l in ("en", "vi")}; E, V = D["en"]["paragraphs"], D["vi"]["paragraphs"]; assert len(E) == len(V)
t, starts, extra = E[0]["start"], [], []
for i, (e, v) in enumerate(zip(E, V)):
    starts.append(t); slot = (E[i + 1]["start"] if i + 1 < len(E) else D["en"]["duration"]) - e["start"]; need = v["end"] - v["start"] + GAP; extra.append(max(0, need - slot)); t += max(slot, need)
sec = lambda s: sum(float(x.replace(",", ".")) * k for x, k in zip(s.split(":"), (3600, 60, 1)))
def stamp(s): ms = round(s * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
for l, d in D.items():
    x, sr = sf.read(root / f"narration.{l}.wav", dtype="float32"); P = d["paragraphs"]; y = np.zeros(int((t + .05) * sr), "float32")
    for i, p in enumerate(P):
        # take the quiet tail (echo) too, but never the next sentence
        b = min(P[i + 1]["start"] if i + 1 < len(P) else len(x) / sr, p["end"] + .6, p["start"] + (starts[i + 1] if i + 1 < len(P) else t) - starts[i]); s = x[int(p["start"] * sr):int(b * sr)].copy(); k = min(len(s), int(.02 * sr)); s[-k:] *= np.linspace(1, 0, k); a = int(starts[i] * sr); y[a:a + len(s)] += s[:len(y) - a]
    sf.write(root / f"narration.multi-{l}.wav", y, sr); new = [{**p, "start": round(starts[i], 3), "end": round(starts[i] + p["end"] - p["start"], 3)} for i, p in enumerate(P)]
    (root / f"narration.multi-{l}.json").write_text(json.dumps({**d, "duration": round(t, 3), "paragraphs": new}, ensure_ascii=False, indent=1), encoding="utf-8"); out = []
    for c in re.split(r"\r?\n\r?\n", (root / f"narration.{l}.srt").read_text(encoding="utf-8").strip()):
        n, tm, *txt = c.splitlines(); a, b = map(sec, tm.split(" --> ")); i = max(k for k, p in enumerate(P) if p["start"] <= a + .02); o = starts[i] - P[i]["start"]; out.append("\n".join([n, f"{stamp(a + o)} --> {stamp(b + o)}", *txt]))
    (root / f"narration.multi-{l}.srt").write_text("\n\n".join(out) + "\n", encoding="utf-8")
print(f"{t:.1f} s; picture waits {sum(extra):.1f} s in {sum(e > 0 for e in extra)} places, longest:", sorted(((round(e, 1), i) for i, e in enumerate(extra)), reverse=True)[:6])
