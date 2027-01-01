"""Run one heavy command and stop it (and only it) when free RAM gets low. Windows.
python scripts/guarded.py MIN_FREE_GB MAX_SECONDS FULL_PATH_TO_EXE args..."""
import ctypes, subprocess, sys, time

class Mem(ctypes.Structure):
    _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in "total free tp fp tv fv ev".split()]

def free():
    m = Mem(); m.size = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free / 2**30

need, limit = float(sys.argv[1]), float(sys.argv[2])
p, t, low, why = subprocess.Popen(sys.argv[3:]), time.time(), free(), ""
while p.poll() is None:
    low = min(low, free())
    why = "low memory" if low < need else "time limit" if time.time() - t > limit else ""
    if why:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); p.wait(); break
    time.sleep(.5)
print(f"guarded: {'stopped, ' + why if why else 'exit ' + str(p.returncode)}, {time.time() - t:.0f} s, lowest free RAM {low:.1f} GB")
sys.exit(1 if why else p.returncode)
