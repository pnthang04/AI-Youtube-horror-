"""Local narration, paragraph by paragraph (cached, resumable).
Optional direction.json beside the output: {"pause_after": {paragraph: seconds}, "ghost": {paragraph: ffmpeg filter},
"pace": {lang: 1.08} (shorter pauses inside lines and a little faster, ghost lines left alone), "line_pause": {lang: seconds},
"temperature": {"vi": 1.0}}. PART=0/2 and PART=1/2 in the environment: two runs at once that only fill the cache; then run once without PART.
narrate_local.py vi|en SCRIPT.md OUT_BASENAME VOICE     vi = VieNeu-TTS, en = Kokoro. Run with .venv-tts."""
import hashlib, json, os, pathlib, re, subprocess, sys, time
import numpy as np
import soundfile as sf
from tighten import tighten

LINE_PAUSE, SECTION_PAUSE = 0.45, 1.2

def engine(lang, voice, temp=None):
    if lang == "vi":
        from vieneu import Vieneu
        tts = Vieneu()
        return lambda t: (np.asarray(tts.infer(t, voice=voice, **({"temperature": temp} if temp else {})), dtype=np.float32).reshape(-1), 48000)
    from kokoro_onnx import Kokoro
    tts = Kokoro("models/kokoro/kokoro-v1.0.onnx", "models/kokoro/voices-v1.0.bin")
    return lambda t: tts.create(t, voice=voice, speed=0.9, lang="en-us")

def stamp(t):
    ms = round(t * 1000)
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"

def split_cues(text, start, dur):
    """Sentence cues; timing inside a paragraph is estimated from text length."""
    parts = re.findall(r".+?(?:[.?!…]+[\"”]?(?=\s|$)|$)", text)
    total = sum(map(len, parts))
    for p in parts:
        d = dur * len(p) / total
        yield start, start + d, p.strip()
        start += d

lang, script, out, voice = sys.argv[1:]
out = pathlib.Path(out)
cache = out.parent / "parts"
cache.mkdir(parents=True, exist_ok=True)
sections = re.split(r"^## .*$", pathlib.Path(script).read_text(encoding="utf-8"), flags=re.M)[1:]
lines = []
for s in sections:
    ls = [l.strip() for l in s.splitlines() if l.strip()]
    lines += [(l, SECTION_PAUSE if i == len(ls) - 1 else LINE_PAUSE) for i, l in enumerate(ls)]

d = out.parent / "direction.json"
direction = json.loads(d.read_text(encoding="utf-8")) if d.exists() else {}
pace, LINE = direction.get("pace", {}).get(lang), direction.get("line_pause", {}).get(lang, LINE_PAUSE)
temp = direction.get("temperature", {}).get(lang)
key = lambda text: cache / f"{lang}-{hashlib.sha1((voice + (f'|t{temp}|' if temp else '') + text).encode()).hexdigest()[:12]}.wav"
if os.environ.get("PART"):
    k, of = map(int, os.environ["PART"].split("/")); texts = list(dict.fromkeys(l[0] for l in lines)); speak = None
    for text in [t for t in texts[k::of] if not key(t).exists()]:
        speak = speak or engine(lang, voice, temp); wav, rate = speak(text); tmp = key(text).with_suffix(".tmp.wav"); sf.write(tmp, wav, rate); tmp.replace(key(text))
    sys.exit(print(f"part {k} done"))
say, audio, cues, paras, t0, sr = None, [], [], [], 0.0, None
for n, (text, pause) in enumerate(lines, 1):
    f = key(text)
    if not f.exists():
        say = say or engine(lang, voice, temp)
        t = time.time()
        wav, rate = say(text)
        tmp = f.with_suffix(".tmp.wav")
        sf.write(tmp, wav, rate)
        tmp.replace(f)
        print(f"{n}/{len(lines)} {len(wav)/rate:.1f}s in {time.time()-t:.1f}s", flush=True)
    fx = direction.get("ghost", {}).get(str(n - 1))
    if fx:
        g = f.with_name(f"{f.stem}-{hashlib.sha1(fx.encode()).hexdigest()[:6]}.wav")
        if not g.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", fx, "-ar", str(sf.info(f).samplerate), str(g)], check=True)
        f = g
    elif pace:
        g = f.with_name(f"{f.stem}-p{pace}.wav")
        if not g.exists():
            w, r = sf.read(f, dtype="float32"); tmp = f.with_name(f.stem + ".tmp.wav"); sf.write(tmp, tighten(w, r), r)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"rubberband=tempo={pace}:formant=preserved:pitchq=quality", "-ar", str(r), str(g)], check=True); tmp.unlink()
        f = g
    pause = LINE if pause == LINE_PAUSE else pause
    pause += direction.get("pause_after", {}).get(str(n - 1), 0)
    wav, sr = sf.read(f, dtype="float32")
    paras.append({"start": round(t0, 3), "end": round(t0 + len(wav) / sr, 3), "text": text})
    cues += split_cues(text, t0, len(wav) / sr)
    audio += [wav, np.zeros(int(pause * sr), dtype=np.float32)]
    t0 += len(wav) / sr + int(pause * sr) / sr
sf.write(out.with_name(out.name + ".wav"), np.concatenate(audio), sr)
out.with_name(out.name + ".srt").write_text(
    "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1)), encoding="utf-8")
out.with_name(out.name + ".json").write_text(json.dumps({"duration": round(t0, 3), "paragraphs": paras}, ensure_ascii=False, indent=0), encoding="utf-8")
print(f"{out.name}.wav: {len(lines)} paragraphs, {t0:.1f}s, {len(cues)} cues")
