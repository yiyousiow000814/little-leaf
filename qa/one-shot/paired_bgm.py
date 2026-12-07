import json
import sys
from pathlib import Path
import numpy as np
from scipy.signal import correlate

root=Path(sys.argv[1])
def audio(arm):
    return np.fromfile(root/("synthetic-"+arm)/"result/bgm.f32",dtype="<f4").reshape(-1,2).astype(np.float64)

def best_offset(target,wide):
    t=target[:,0]
    w=wide[:,0]
    energy=np.r_[0.,np.cumsum(w*w)]
    d=np.sqrt(np.maximum(1e-30,(energy[len(t):]-energy[:-len(t)])*np.dot(t,t)))
    score=correlate(w,t,mode="valid",method="fft")/d
    k=int(np.argmax(score))
    return k,float(score[k])

on,off=audio("sfx-on"),audio("sfx-off")
lead=4096
window=4410
# Use a non-silent 1 s region away from startup, then score each 100 ms
# at the fixed alignment and after allowing a separate bounded drift search.
start=11025
pilot=44100
base,pilot_corr=best_offset(on[start:start+pilot],off[start-lead:start+pilot+lead])
lag=base-lead
result=[]
for j in range(lead,min(len(on),len(off))-lead-window+1,window):
    x=on[j:j+window]
    y=off[j+lag:j+lag+window]
    xx=np.sum(x*x)
    yy=np.sum(y*y)
    if min(xx,yy)/(x.size)<(0.0015**2):continue
    corr=float(np.sum(x*y)/np.sqrt(xx*yy))
    ratio=float(np.sqrt(xx/yy))
    s=j+lag-128
    k,drift_corr=best_offset(x,off[s:s+window+256])
    result.append(dict(ms=round(j/44.1,1),corr=round(corr,6),level_ratio=round(ratio,5),
                       offset_samples=int(k-128),realigned_corr=round(drift_corr,6)))
assert len(result)>=20
print("BGM_SOURCE_PAIR "+json.dumps(dict(pilot_correlation=pilot_corr,lag_samples=lag,
   min_corr=min(x["corr"] for x in result), min_ratio=min(x["level_ratio"] for x in result),
   max_ratio=max(x["level_ratio"] for x in result), low_windows=[x for x in result if x["corr"]<.98],
   late_windows=[x for x in result if 3700<x["ms"]<4600])))
