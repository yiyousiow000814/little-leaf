import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.signal import correlate

root = Path(sys.argv[1])
path = root / "game/assets/audio/小叶食堂_门口的阳光_日常营业.mp3"
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", "44100", "-"])
ref = np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(np.float64)
failed_arms = []
for arm in sys.argv[2:]:
    output = root / ("synthetic-" + arm) / "result"
    report = next(line.split("BUSY_AUDIO_RESULT ")[1] for line in (output / "run.log").read_text().splitlines() if "BUSY_AUDIO_RESULT " in line)
    meta = json.loads(report)
    pcm = np.fromfile(output / "bgm.f32", dtype="<f4").reshape(-1, 2).astype(np.float64)
    assert pcm.shape[0] == meta["frames"] and meta["discarded"] == 0
    if arm == "negative":
        peak = float(np.max(np.abs(pcm)))
        assert peak < 0.0001
        print(json.dumps({"arm": arm, "negative_control_peak": peak, "quiet_ms": meta["longest_quiet_ms"]}))
        continue
    base = int(meta["from"] * 44100)
    pad = 13000
    take = pcm[:44100, 0]
    region = ref[base-pad:base+pad+len(take), 0]
    rn = np.r_[0, np.cumsum(region ** 2)]
    strength = correlate(region, take, mode="valid") / np.sqrt((rn[len(take):] - rn[:-len(take)]) * np.dot(take, take))
    best = int(np.argmax(strength))
    off = base - pad + best
    reference = ref[off:off+len(pcm)]
    assert len(reference) == len(pcm) and strength[best] > 0.98
    gain = np.sum(reference * pcm) / np.sum(reference ** 2)
    window = 4410
    observations = []
    active_rms = 0.002  # No gap decision on the recording's own near-silence.
    for j in range(0, len(pcm)-window+1, window):
        x = reference[j:j+window]
        y = pcm[j:j+window]
        rms = np.sqrt(np.mean((x * gain) ** 2))
        if rms < active_rms:
            continue
        normalized = float(np.sum(x * y) / max(1e-15, np.sqrt(np.sum(x ** 2) * np.sum(y ** 2))))
        ratio = float(np.sqrt(np.mean(y ** 2)) / rms)
        observations.append((j, normalized, ratio))
    assert len(observations) >= 20
    mismatches = [j / 44.1 for j, c, g in observations if c < 0.98 or not .8 <= g <= 1.2]
    print(json.dumps({
        "arm": arm, "samples": len(pcm), "aligned_source_position": off/44100,
        "source_alignment": float(strength[best]), "gain": float(gain),
        "active_windows": len(observations), "min_correlation": min(x[1] for x in observations),
        "min_gain_ratio": min(x[2] for x in observations), "max_gain_ratio": max(x[2] for x in observations),
        "unexpected_windows_ms": mismatches, "raw_quiet_ms": meta["longest_quiet_ms"],
    }))
    if mismatches:
        failed_arms.append(arm)
if failed_arms:
    print(json.dumps({"waveform_gate_failed": failed_arms}), flush=True)
    sys.exit(1)
