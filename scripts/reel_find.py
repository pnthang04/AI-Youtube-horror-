"""Public YouTube Shorts with view counts, most viewed first.  python scripts/reel_find.py ["query" ...]  (no download, no login)"""
import re,sys,json,urllib.request,urllib.parse,concurrent.futures as f
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36','Accept-Language':'en-US,en'}
Q="truyện ma|truyện ma ngắn|truyện ma hoạt hình|kể chuyện ma|chuyện ma có thật|truyện ma trung quốc|truyện kinh dị hoạt hình|ma da|truyện ma tập 1|truyện tâm linh kỳ bí|luật lạ kinh dị|hoạt hình ma kinh dị|ma việt nam hoạt hình|kinh dị dân gian|scary story animated|horror story animation|chinese ghost story|creepy story animated rules|ghost story 2d animation|urban legend animated".split('|')
CUSTOM=sys.argv[1:]
if CUSTOM: Q=CUSTOM
U=[('s:'+q,'https://www.youtube.com/results?search_query='+urllib.parse.quote(q)+'&sp=EgIQCQ%3D%3D') for q in Q]+[('h:'+t,f'https://www.youtube.com/hashtag/{t}/shorts') for t in ([] if CUSTOM else 'truyenma chuyenma truyenkinhdi hoathinhkinhdi truyenmangan kinhdi'.split())]
def get(u):
    try: s=urllib.request.urlopen(urllib.request.Request(u[1],headers=H),timeout=25).read().decode('utf8','replace')
    except Exception as e: return [(0,'',u[0],str(e))]
    m=re.search(r'ytInitialData = (\{.*?\});</script>',s,re.S); out=[]
    def walk(o):
        if isinstance(o,dict):
            if 'shortsLockupViewModel' in o:
                v=o['shortsLockupViewModel']; a=v.get('accessibilityText',''); i=re.search(r'"videoId": ?"([\w-]{11})"',json.dumps(v)); n=re.search(r', ([\d.,]+) ?(thousand|million|billion)? views',a)
                if n and i: out.append((float(n[1].replace(',',''))*{'thousand':1e3,'million':1e6,'billion':1e9,None:1}[n[2]],i[1],u[0],a[:110]))
            for x in o.values(): walk(x)
        elif isinstance(o,list):
            for x in o: walk(x)
    if m: walk(json.loads(m[1]))
    return out
seen={}
with f.ThreadPoolExecutor(8) as p:
    for u,r in zip(U,p.map(get,U)):
        print(u[0],len(r))
        for x in r: seen.setdefault(x[1],x)
for k in (('all',) if CUSTOM else ('vi','en')):
    L=sorted((x for x in seen.values() if k=='all' or ((x[2][2:] in Q[14:])==(k=='en'))),reverse=True); print('=====',k)
    for x in L[:40]: print(f"{x[0]/1e6:.2f}M",x[1],x[3][:100])
