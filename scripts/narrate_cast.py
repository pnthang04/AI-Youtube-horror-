"""A scene with several voices (VieNeu, or Kokoro when the voice is "kokoro:NAME"; local).  narrate_cast.py CAST.json OUT_BASENAME     run with .venv-tts
CAST.json: [["voice", "line", silence after in seconds, speed (optional, 1 = as read), ffmpeg filter (optional)], ...]. Lines are cached in parts/; writes .wav .json .srt like narrate_local.py."""
import hashlib, json, pathlib, subprocess, sys
import numpy as np, soundfile as sf
lines = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")); out = pathlib.Path(sys.argv[2]); cache = out.parent / "parts"; cache.mkdir(parents=True, exist_ok=True); SR = 48000; tts = None
key = lambda v, t: cache / f"cast-{hashlib.sha1((v + '|' + t).encode()).hexdigest()[:12]}.wav"
kok = None
for v, t, _, *sp in lines:
    if not key(v, t).exists():
        if v.startswith("kokoro:"):
            if kok is None:
                from kokoro_onnx import Kokoro
                kok = Kokoro("models/kokoro/kokoro-v1.0.onnx", "models/kokoro/voices-v1.0.bin")
            n = v[7:]; x, r = kok.create(t, voice=n, speed=sp[0] if sp else .95, lang="en-gb" if n[0] == "b" else "en-us"); x = np.asarray(x, dtype=np.float32).reshape(-1)
        else:
            if tts is None:
                from vieneu import Vieneu
                tts = Vieneu()
            x, r = np.asarray(tts.infer(t, voice=v, temperature=1.0), dtype=np.float32).reshape(-1), SR
        a = np.flatnonzero(np.abs(x) > .012); x = x[max(0, a[0] - r // 40):a[-1] + r // 13]; x = x * .09 / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); sf.write(key(v, t), x, r); print(v, t[:60], round(len(x) / r, 2), flush=True)
buf, para, t0 = [], [], 0.0
for v, t, gap, *sp in lines:
    f = key(v, t)
    fx = ",".join(([f"atempo={sp[0]}"] if sp and sp[0] != 1 and not v.startswith("kokoro:") else []) + sp[1:2])
    if fx or sf.info(f).samplerate != SR:
        g = f.with_name(f"{f.stem}-{hashlib.sha1(fx.encode()).hexdigest()[:6]}.wav"); g.exists() or subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", fx or "anull", "-ar", str(SR), str(g)], check=True); f = g
    x, _ = sf.read(f, dtype="float32"); d = len(x) / SR; para.append({"start": round(t0, 3), "end": round(t0 + d, 3), "text": t, "voice": v}); buf += [x, np.zeros(int(gap * SR), np.float32)]; t0 += d + int(gap * SR) / SR
sf.write(f"{out}.wav", np.concatenate(buf), SR); pathlib.Path(f"{out}.json").write_text(json.dumps({"duration": round(t0, 3), "paragraphs": para}, ensure_ascii=False, indent=1), encoding="utf-8")
st = lambda s: f"{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s) % 60:02d},{int(s * 1000) % 1000:03d}"
pathlib.Path(f"{out}.srt").write_text("\n\n".join(f"{i + 1}\n{st(p['start'])} --> {st(p['end'])}\n{p['text']}" for i, p in enumerate(para)), encoding="utf-8"); print("total", round(t0, 2), [(p["start"], p["end"]) for p in para])
