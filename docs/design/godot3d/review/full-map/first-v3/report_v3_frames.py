#!/usr/bin/env python3
"""Review-only lossless aggregate of each native V3 run; no censoring or gate inference."""
import argparse, json, math, statistics
from collections import defaultdict

def stats(values):
    if not values:
        return None
    if any(not math.isfinite(x) or x < 0 for x in values):
        return {"invalid_values": len([x for x in values if not math.isfinite(x) or x < 0]), "n": len(values)}
    a = sorted(values)
    def p(q):
        return a[max(0, math.ceil(len(a)*q)-1)]
    return {"n": len(a), "mean": statistics.fmean(a), "p50": p(.5), "p95": p(.95), "p99": p(.99), "p999": p(.999), "max": a[-1]}

def group(rows, cols):
    by = lambda k: [r[cols.index(k)] for r in rows]
    us = by("wall_delta_us")
    elapsed = sum(us)/1e6
    return {"duration_s": elapsed,
            "wall_ms": stats([n/1000 for n in us]),
            "fps": len(us)/elapsed if elapsed else None,
            "slow_counts": {str(t):sum(x>t for x in us) for t in [16667,33333,50000,100000]},
            "slow_fraction_16_667ms": (sum(x>16667 for x in us)/len(us)) if us else None,
            **{k:stats(by(k)) for k in ["qa_driver_ms","engine_process_ms","physics_ms","draw_calls","primitives","objects"]},
            "render_cpu_ms": stats(by("render_cpu_ms")) if "render_cpu_ms" in cols else None,
            "render_gpu_ms": stats(by("render_gpu_ms")) if "render_gpu_ms" in cols else None,
            "worst_camera": rows[us.index(max(us))][cols.index("camera")] if us else None}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("runs", nargs="+"); a=ap.parse_args()
    output=[]
    for p in a.runs:
        with open(p,encoding="utf-8") as f:
            lines=[json.loads(s) for s in f if s.strip()]
        meta=lines[0]["meta"]; cols=meta["columns"]; report=[]
        for line in lines[1:]:
            if "raw" not in line:
                report.append(line);continue
            raw=line["raw"]; groups=defaultdict(list)
            for row in raw:
                if len(row)!=len(cols): raise ValueError("row/column mismatch "+p)
                groups[row[0]].append(row)
            detail={k:v for k,v in line.items() if k not in ("raw","mount")}
            mount=line.get("mount",{})
            report.append({"detail":detail,"mount_ms":mount.get("ms"),"pending_mount":mount.get("pending"),
                           "all_frames":group(raw,cols),"phases":{tag:group(rows,cols) for tag,rows in groups.items()}})
        output.append({"input":p,"meta":meta,"report":report})
    print(json.dumps(output,indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()
