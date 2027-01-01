"""Public facts about YouTube videos, nothing downloaded: views, views per day, views per follower, and where people rewatch.
python scripts/reference_info.py VIDEO_ID_OR_URL ...      (needs yt-dlp on PATH)
'Most replayed' shows rewatching, not retention; the first seconds are always high, so they are left out of the peaks."""
import datetime, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

def info(v):
    url = v if v.startswith("http") else "https://youtu.be/" + v
    r = subprocess.run(["yt-dlp", "--no-warnings", "--skip-download", "-J", url], capture_output=True, timeout=60)
    return v, json.loads(r.stdout) if r.returncode == 0 and r.stdout else r.stderr.decode(errors="replace")[-200:]

with ThreadPoolExecutor(6) as ex:
    for v, d in ex.map(info, sys.argv[1:]):
        if isinstance(d, str):
            print(f"\n{v}: failed: {d}"); continue
        days = max(1, (datetime.date.today() - datetime.datetime.strptime(d["upload_date"], "%Y%m%d").date()).days)
        fans = d.get("channel_follower_count") or 0
        print(f"\n{d['title']} | {d['channel']} | {d['webpage_url']}\n  {d['view_count']:,} views, {d['view_count'] // days:,} a day, {d['view_count'] / fans if fans else 0:.1f} views per follower ({fans:,}), {d['duration']} s, captions {list(d.get('subtitles') or {})[:4]}")
        heat = sorted((d.get("heatmap") or [])[3:], key=lambda x: -x["value"])[:5]
        print("  most replayed:", ", ".join(f"{int(h['start_time']) // 60}:{int(h['start_time']) % 60:02} ({h['value']:.2f})" for h in heat) or "no data")
        print("  chapters:", ", ".join(f"{int(c['start_time']) // 60}:{int(c['start_time']) % 60:02} {c['title']}" for c in d.get("chapters") or []) or "none")
