from pathlib import Path
import json, gzip, statistics
q=Path(__file__).resolve().parent
modes=["stock","full","petals-off"]
lines=["|版本|位置|轮次|帧数|FPS|P95 ms|最大 ms|超100 ms|物理均值 ms|绘制调用中位数|三角等图元中位数|显存 MiB|","|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for mode in modes:
    with gzip.open(q/(mode+".jsonl.gz")) as f:
        data=[json.loads(l) for l in f]
    meta=data[0]["meta"]
    assert "770" in meta["gpu"] and meta["scale"]==1 and meta["viewport"]=="(1920, 1080)"
    samples=[r for r in data if r.get("phase")]
    assert len(samples)==7 and data[-1]["selected"]==4
    wall=[]
    for row in samples:
        ms=row["wall_ms"]
        assert not row["pending_end"] and row["load"]["ok"]
        if row["id"]!="platform-walk":
            assert ms["n"]==180
            wall.extend(row["raw_wall_ms"])
        else:
            print(mode, "walk", row["walk_completed"], round(row["walk_metres"],3), "m")
        lines.append(f'|{mode}|{row["id"][9:]}|{row["phase"]}|{ms["n"]}|{ms["wall_hz"]:.2f}|{ms["p95_ms"]:.1f}|{ms["max_ms"]:.1f}|{ms["count_over_16_33_50_100_ms"][3]}|{row["physics_ms"]["mean_ms"]:.2f}|{row["draw_stats"]["median"]}|{row["primitive_stats"]["median"]}|{row["gpu_memory_end_bytes"]/1048576:.1f}|')
    diag=next(r for r in data if r.get("diagnostic"))
    print(mode, "boot/load s",round(meta["boot_ms"]/1000,2),round(samples[0]["load"]["ms"]/1000,2),"static FPS", round(1000/statistics.mean(wall),3),"max",max(wall),"over100", sum(x>100 for x in wall), "ranges", [diag[key]["by_visibility_end_m"] for key in ["few","high","most"]])
(q/"frames.md").write_bytes(("# 逐机位记录\n\n"+"\n".join(lines)+"\n").encode())
