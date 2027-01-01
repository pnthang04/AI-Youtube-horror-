"""How alive a reel is: movement inside shots, brightness, colour, loudness swings.  python scripts/reel_energy.py A.mp4 B.mp4 ..."""
import subprocess,sys,numpy as np,concurrent.futures as f
def run(v):
    W,H=90,160; r=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',v,'-vf',f'fps=10,scale={W}:{H},format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32); g=a.mean(3); g=g[:,8:118]; d=np.abs(np.diff(g,axis=0)); m=d.mean((1,2)); ins=m[m<12]; big=(d>12).mean((1,2)); big=big[m<12]
    s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',v,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32); n=len(s)//4000; L=20*np.log10(np.sqrt((s[:n*4000].reshape(n,-1)**2).mean(1))+1e-5)
    sat=(a.max(3)-a.min(3)).mean(); return v[:-4],ins.mean(),100*big.mean(),100*(big<.002).mean(),g.mean(),np.percentile(g,95),sat,np.percentile(L,95)-np.percentile(L,10),L.max()-np.median(L)
with f.ThreadPoolExecutor(3) as p:
    print('reel            move  moving%  still%  light  bright  colour  loud-swing  peak-over-median')
    for r in p.map(run,sys.argv[1:]): print(f'{r[0]:14s} '+'  '.join(f'{x:6.1f}' for x in r[1:]))
