"""Shorter pauses inside a spoken clip: a gap of g seconds becomes base + keep*g, never longer than it was. Only silence is removed, from the middle of each gap."""
import numpy as np
def tighten(x, sr, base=.08, keep=.38, least=.15, quiet=.006, edge=.06):
    k = int(.01 * sr); e = np.sqrt(np.mean(x[:len(x) // k * k].reshape(-1, k) ** 2, 1)); on = np.flatnonzero(e > quiet)
    if not len(on): return x
    out, a, f = [], max(0, int((on[0] * .01 - edge) * sr)), int(.008 * sr)
    for p, q in zip(on[:-1], on[1:]):
        g = (q - p) * .01
        if g < least: continue
        new = min(g, base + keep * g); cut = int((g - new) * sr); m = (p + q) * k // 2; s = x[a:m - cut // 2].copy(); s[-f:] *= np.linspace(1, 0, f); out.append(s); a = m - cut // 2 + cut
        x = x.copy(); x[a:a + f] *= np.linspace(0, 1, f)
    out.append(x[a:min(len(x), int((on[-1] * .01 + .14) * sr))].copy()); out[-1][-f:] *= np.linspace(1, 0, f)
    return np.concatenate(out)
