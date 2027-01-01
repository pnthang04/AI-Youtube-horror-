"""check_film.py VIDEO [SHEET.png]: size, length, black or frozen stretches, loudness, and a contact sheet with one picture every 8 seconds. Runs the checks side by side (about a minute for 10 minutes of film)."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
v, sheet = sys.argv[1], (sys.argv[2:] or [None])[0]
run = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,nb_frames,duration:format=duration,size", "-of", "json", v], capture_output=True, text=True).stdout)
print("file:", *[{k: s[k] for k in s} for s in p["streams"]], p["format"])
LEN = float(p["format"]["duration"]); CUT = 4  # the picture check runs on four stretches at once, 2 s of overlap
def look(k):
    a = max(0, LEN * k / CUT - 2); e = run("-threads", "2", "-ss", f"{a:.2f}", "-t", f"{LEN / CUT + 2:.2f}", "-i", v, "-an", "-vf", "scale=320:-1:flags=fast_bilinear,blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.0005:d=1.5", "-f", "null", "-")
    at = lambda tag: [round(a + float(x), 1) for x in re.findall(tag + r":\s*([\d.]+)", e)]
    return [*(f"black {x}-{y}" for x, y in zip(at("black_start"), at("black_end"))), *(f"frozen from {x}" for x in at("freeze_start"))]
def loud():
    e = run("-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")[-900:]
    return "sound: " + " ".join(re.findall(r"(?:I|LRA|Peak):\s+\S+ \S+", e))
def pictures():
    if sheet: run("-v", "error", "-y", "-skip_frame", "nokey", "-i", v, "-vf", "fps=1/8,scale=300:-1,tile=8x10", "-frames:v", "1", sheet)
    return "sheet: " + str(sheet)
with ThreadPoolExecutor(6) as x:
    parts, rest = [x.submit(look, k) for k in range(CUT)], [x.submit(loud), x.submit(pictures)]
    print("picture:", ", ".join(sum((f.result() for f in parts), [])) or "no black or frozen stretch"); print(*(f.result() for f in rest), sep="\n")
