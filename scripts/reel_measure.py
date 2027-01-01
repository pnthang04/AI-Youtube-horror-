"""Cuts, words a minute and quiet share of reels.  python scripts/reel_measure.py A.mp4 B.mp4 ...  (reads A.*.vtt or A.srt beside it; writes the words to A.txt)"""
import re,subprocess,glob,sys,statistics as S,concurrent.futures as f
def run(v):
    n=v[:-4]; p=lambda a:subprocess.run(a,capture_output=True,text=True,encoding='utf8',errors='replace')
    d=float(p(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v]).stdout); wh=p(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',v]).stdout.strip()
    e=p(['ffmpeg','-hide_banner','-nostats','-threads','2','-i',v,'-vf',"scale=180:-2,select='gt(scene,0.22)',showinfo",'-an','-f','null','-']).stderr; c=[float(x) for x in re.findall(r'pts_time:([\d.]+)',e)]; c=[x for i,x in enumerate(c) if i==0 or x-c[i-1]>.25]
    q=[b-a for a,b in zip([0]+c,c+[d])]
    s=p(['ffmpeg','-hide_banner','-nostats','-i',v,'-vn','-af','silencedetect=n=-32dB:d=0.35','-f','null','-']).stderr; sil=sum(float(x) for x in re.findall(r'silence_duration: ([\d.]+)',s)); w=0; t=''
    for g in sorted(glob.glob(n+'.*.vtt')+glob.glob(n+'.srt')):
        seen=[]; 
        for l in open(g,encoding='utf8'):
            l=re.sub(r'<[^>]+>','',l).strip()
            if l and '-->' not in l and not re.match(r'^(WEBVTT|Kind|Language|\d+$)',l) and (not seen or seen[-1]!=l): seen.append(l)
        t=' '.join(seen); w=len(re.findall(r'\w+',t)); break
    return n,d,wh,len(q),S.median(q),max(q),w,t,c,sil
V=[v for v in (sys.argv[1:] or sorted(glob.glob('*.mp4')))]
with f.ThreadPoolExecutor(4) as p: R=list(p.map(run,V))
for n,d,wh,k,m,x,w,t,c,sil in R: print(f"{n:13s} {d:5.0f}s {wh:10s} cuts/shots {k:3d} median {m:4.1f} longest {x:4.1f} | words {w:4d} = {w/d*60:4.0f}/min | quiet {sil/d*100:3.0f}%")
for r in R: open(r[0]+'.txt','w',encoding='utf8').write(r[7]); 
