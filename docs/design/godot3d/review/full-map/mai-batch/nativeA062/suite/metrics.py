"""Summarize unfiltered Godot captures. Usage: python metrics.py <output-directory>."""
from pathlib import Path
import json, math, struct, sys, re

def summary(path):
    frames = [x for x, in struct.iter_unpack('<i',path.read_bytes())]
    ranked = sorted(frames)
    n = len(frames)
    total = sum(frames)
    tail = ranked[-math.ceil(n*.001):]
    bins = [[0,0] for _ in range(6)]
    t = 0
    for v in frames:
        k = min(t//10_000_000,5)
        bins[k][0] += 1
        bins[k][1] += v>16670
        t += v
    over = sum(x[1] for x in bins)
    data = dict(frames=n,seconds=total/1e6, fps=round(n*1e6/total,3),mean_ms=round(total/n/1000,4),
        p99_ms=ranked[math.ceil(n*.99)-1]/1000,p999_ms=ranked[math.ceil(n*.999)-1]/1000,
        tail_mean_ms=sum(tail)/len(tail)/1000,max_ms=ranked[-1]/1000,over=over,over_pct=round(100*over/n,5),
        bins=bins)
    cp = path.parent/'counters.f32'
    if cp.exists():
        rows = list(struct.iter_unpack('<7f',cp.read_bytes()))[-n:]
        data['counter_means'] = {k:round(sum(v)/len(v),4) for k,v in zip(['viewport_cpu_ms','viewport_gpu_ms','process_ms','physics_ms','calls','primitives','renderer_MiB'],zip(*rows))}
    return data

if __name__ == '__main__':
    root = Path(sys.argv[1])
    print(json.dumps({p.parent.name+'/'+p.stem:summary(p) for p in root.glob('*/*.us') if p.name!='post.us'},indent=2))
