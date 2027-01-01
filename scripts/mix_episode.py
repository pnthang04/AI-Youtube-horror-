"""Mix narration with synthesised ambience and effects, no samples used.
mix_episode.py EPISODE LANG OUT.wav [CUES.json, default sound.json]   (run with .venv-tts, ffmpeg on PATH)"""
import json, os, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt, resample_poly

ep, lang, out = sys.argv[1:4]
cues = sys.argv[4] if len(sys.argv) > 4 else "sound.json"
SR = 48000
root = pathlib.Path("episodes") / ep
AUD = root / "audio" / os.environ.get("CUT", "")  # CUT=fb: the short cut in audio/fb
nar = json.loads((AUD / f"narration.{lang}.json").read_text(encoding="utf-8"))
cue = json.loads((root / "storyboard" / cues).read_text(encoding="utf-8"))
P, END = nar["paragraphs"], float(sys.argv[5]) if len(sys.argv) > 5 else cue.get("length", nar["duration"] + 3)  # length: the film in seconds, end card included
N, rng = int(END * SR), np.random.default_rng(3)
starts = [p["start"] for p in P] + [END]

def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def noise(sec):
    return rng.standard_normal(int(sec * SR))
def tt(sec):
    return np.arange(int(sec * SR)) / SR
def norm(x):
    return x / np.abs(x).max()
def splash():
    t = tt(1.5); return norm(band(noise(1.5), 400, 2600) * np.minimum(t / .03, 1) * np.exp(-3.6 * t) * (1 + .5 * np.sin(2 * np.pi * 9 * t)))
def swish():
    t = tt(1.6); return norm(band(noise(1.6), 150, 700) * np.sin(np.pi * t / 1.6) ** 2)
def hit():
    t = tt(3); return norm(np.sin(2 * np.pi * (38 * t - 4.3 * np.exp(-7 * t))) * np.exp(-1.8 * t) + .15 * band(noise(3), 60, 400) * np.exp(-9 * t))
def swell():
    t = tt(2.6); e = (t / 2.6) ** 2.5 * np.minimum((2.6 - t) / .08, 1); return norm((sum(np.sin(2 * np.pi * f * t) for f in (110, 116.5, 164.8, 174.6)) * .4 + band(noise(2.6), 300, 1500)) * e)
def heart():
    x = np.zeros(4 * SR)
    for b in np.arange(0, 3.6, .9):
        for d, g in ((0, 1), (.26, .7)):
            t = tt(.25); i = int((b + d) * SR); x[i:i + len(t)] += g * np.sin(2 * np.pi * 52 * t) * np.exp(-16 * t) * np.minimum(t / .008, 1)
    return norm(x)
def ring(x, modes):
    """Excite decaying resonances (Hz, decay per second, level): wood, not buzz."""
    k = tt(.25); return sum(g * fftconvolve(x, np.sin(2 * np.pi * f * k) * np.exp(-d * k))[:len(x)] for f, d, g in modes)
def creak():
    x, u = np.zeros(int(1.1 * SR)), .03
    while u < .95:   # wood sticks and slips: single ticks, faster in the middle
        x[int(u * SR)] = (.35 + .65 * rng.random()) * np.sin(np.pi * u / .98); u += (.018 + .04 * abs(u - .5)) * (.75 + .5 * rng.random())
    return norm(ring(x, ((310, 38, 1), (540, 45, .8), (910, 60, .5), (1480, 80, .25))))
def thud():
    x = np.zeros(int(.6 * SR)); x[:240] = noise(.005) * np.hanning(240); return norm(ring(x, ((88, 16, 1.6), (165, 24, 1), (290, 38, .5), (520, 60, .25))))
def chirp(f0, f1, sec):
    t = tt(sec); return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * sec))) * np.exp(-5 * t / sec) * np.minimum(t / .002, 1)
def drip():
    return norm(chirp(750, 1500, .11))
def bubbles():
    x = np.zeros(int(1.8 * SR))
    for u in np.sort(rng.random(16)) * 1.6:
        f = 260 + 420 * rng.random(); y = chirp(f, f * 1.7, .07 + .07 * rng.random()) * (.3 + .7 * rng.random()); i = int(u * SR); x[i:i + len(y)] += y
    return norm(x)
def snuff():
    t = tt(.9); return norm(band(noise(.9)[:len(t)], 500, 2200) * np.minimum(t / .06, 1) * np.exp(-5.5 * t))
def scratch():
    x = np.zeros(int(2.2 * SR))
    for b in (0, .45, .85, 1.3):
        t = tt(.42 + .3 * (b > 1)); y = band(noise(len(t) / SR + .001)[:len(t)], 1300, 4200) * (np.sin(2 * np.pi * 46 * t) > -.2) * np.sin(np.pi * t / t[-1]); i = int(b * SR); x[i:i + len(t)] += y[:len(x) - i]
    return norm(x)
def bell():
    # small bronze hand bell: partials that do not fit a scale, each a slightly split pair so it beats
    t = tt(4.5); x = sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-d * t) for f, d, g in ((742, .9, .7), (1480, 1.5, 1), (2215, 2.4, .55), (3340, 4, .35), (4710, 7, .2)) for k in (1, 1.0021))
    return norm(x * np.minimum(t / .002, 1))
def rattle():
    # the same bell shaken: a few soft strokes
    x = np.zeros(int(5.2 * SR)); b = bell()
    for u, g in ((0, .9), (.27, .6), (.52, .75), (.8, .45)):
        i = int(u * SR); y = b[:len(x) - i]; x[i:i + len(y)] += g * y
    return norm(x)
def paper(up=True):
    # dry paper moved by a breath: tiny crackles over a faint air noise
    L = 1.5; t = tt(L); e = np.sin(np.pi * t / L) ** 1.5; x = band(noise(L), 350, 1400) * e * .18
    for u in np.sort(rng.beta(2, 2, 60)) * (L - .05):
        n = int((.002 + .006 * rng.random()) * SR); i = int(u * SR); x[i:i + n] += noise(n / SR + .001)[:n] * np.hanning(n) * (.2 + .8 * rng.random() ** 2)
    return norm(band(x, 300, 5200))
def pluck(f=110):
    # low string, guqin-like: Karplus-Strong with a small slide at the start
    L = 5; n = int(SR / f); y = band(noise(n / SR + .002), 60, 2200)[:n]; out = np.zeros(int(L * SR)); buf = y / np.abs(y).max()
    for k in range(len(out) // n):
        out[k * n:(k + 1) * n] = buf; buf = .996 * (.5 * buf + .5 * np.roll(buf, 1))
    t = tt(L)[:len(out)]; return norm(out * np.exp(-.7 * t) * np.minimum((L - t) / .3, 1))
def step():
    t = tt(.3); return norm(ring(np.r_[noise(.004) * np.hanning(int(.004 * SR)), np.zeros(int(.3 * SR))], ((70, 26, 1.4), (130, 40, .6))) + .12 * np.r_[band(noise(.12), 500, 1800) * np.exp(-30 * tt(.12)), np.zeros(int(.004 * SR) + int(.3 * SR) - int(.12 * SR))])
def tick():
    # two chopsticks laid on wood
    x = np.zeros(int(.5 * SR)); 
    for u, g in ((0, 1), (.09, .7)):
        i = int(u * SR); x[i:i + 90] += noise(.003)[:90] * np.hanning(90) * g
    return norm(ring(x, ((1150, 60, 1), (1900, 80, .7), (420, 40, .6), (2900, 110, .3))))
SFX = dict(bell=bell, rattle=rattle, paper=paper, pluck=pluck, plucklow=lambda: pluck(73.4), pluckhigh=lambda: pluck(130.8), step=step, tick=tick, splash=splash, swish=swish, hit=hit, swell=swell, heart=heart, creak=creak, scratch=scratch, thud=thud, drip=drip, bubbles=bubbles, snuff=snuff)
GAIN = dict(bell=.11, rattle=.09, paper=.10, pluck=.13, plucklow=.16, pluckhigh=.10, step=.16, tick=.14, splash=.20, swish=.18, hit=.55, swell=.16, heart=.42, creak=.10, scratch=.16, thud=.30, drip=.05, bubbles=.07, snuff=.05)

def envelope(level):
    """Paragraph levels -> smooth curve (0.6 s fades)."""
    x = np.zeros(int(END * 100) + 1)
    for i in range(len(P)):
        x[int(starts[i] * 100):int(starts[i + 1] * 100) + 1] = level(i)
    k = np.hanning(61); x = np.convolve(np.pad(x, 30, "edge"), k / k.sum(), "valid")
    return np.interp(np.arange(N) / SR, np.arange(len(x)) / 100, x)

v, sr = sf.read(AUD / f"narration.{lang}.wav", dtype="float32")
v = resample_poly(v, SR, sr) if sr != SR else v
voice = np.zeros(N); n = min(N, len(v)); voice[:n] = v[:n]
active = np.abs(voice) > .02
voice *= .1 / np.sqrt(np.mean(voice[active] ** 2))
t = np.arange(N) / SR
brown = norm(sosfilt(butter(1, 90, "low", fs=SR, output="sos"), noise(END + .01)[:N]))
def beds(name, value, other=0):
    s = set(cue["beds"][name]); return envelope(lambda i: value if i in s else other)
bed = band(brown, 90, 520) * (.75 + .25 * np.sin(2 * np.pi * .35 * t)); bed = bed / bed.std() * .011
under = band(brown, 40, 190) * (.7 + .3 * np.sin(2 * np.pi * .13 * t)); under = under / under.std() * .022
low, high = set(cue["drone"]["low"]), set(cue["drone"]["high"])
drone = np.sin(2 * np.pi * 46 * t) * (.6 + .4 * np.sin(2 * np.pi * .11 * t)) + .45 * np.sin(2 * np.pi * 69.5 * t) * (.5 + .5 * np.sin(2 * np.pi * .07 * t)) + .12 * np.sin(2 * np.pi * 138.3 * t) * (.5 + .5 * np.sin(2 * np.pi * .19 * t))
mix = voice + bed * beds("water", 1, .12) + under * beds("under", 1) + drone * envelope(lambda i: .034 if i in high else .017 if i in low else .004)
def add(at, kind, g):
    x = SFX[kind]() * GAIN[kind] * g; i = int(at * SR); x = x[:N - i]; mix[i:i + len(x)] += x
for i, u, kind, g in cue["events"]:
    if isinstance(u, str):   # "+1.25" = seconds after the paragraph starts
        add(starts[i] + float(u), kind, g); continue
    # a negative position means seconds before the paragraph's shot ends
    add(starts[i + 1] + u if u < 0 else starts[i] + u * (starts[i + 1] - starts[i]), kind, g)
add(P[cue.get("end_hit_at", -1)]["start"] + cue["end_hit"], "hit", 1)
mix *= np.clip((END - t) / .8, 0, 1)
tmp = pathlib.Path(out).with_suffix(".raw.wav")
sf.write(tmp, (mix * .8 / max(1, np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=160,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", out], check=True)
tmp.unlink()
