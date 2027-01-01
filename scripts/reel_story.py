"""What is said when, from YouTube's -orig captions.  python scripts/reel_story.py FILE.vtt [seconds per line, default 5]"""
import re,sys
step=int(sys.argv[2]) if len(sys.argv)>2 else 5; b={}
add=lambda t,w: w and b.setdefault(int(t//step)*step,[]).append(w)
clean=lambda s: re.sub('<[^>]+>','',s).replace('&gt;&gt;','-').strip()
for c in open(sys.argv[1],encoding='utf8').read().split('\n\n'):
    m=re.search(r'(\d+):(\d+):([\d.]+) -->',c)
    if not m: continue
    for l in c.split('\n')[1:]:
        if '<' not in l: continue
        p=re.split(r'<(\d+:\d+:[\d.]+)>',l); add(int(m[1])*3600+int(m[2])*60+float(m[3]),clean(p[0]))
        for a,w in zip(p[1::2],p[2::2]): h,i,s=a.split(':'); add(int(h)*3600+int(i)*60+float(s),clean(w))
for k in sorted(b): print(f'{k:4d}s',' '.join(b[k]))
