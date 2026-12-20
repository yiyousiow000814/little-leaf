"""Prepare recorded Daybook foley and synthesize the two original ink trails."""
import argparse
import hashlib
import math
import random
import struct
import subprocess
import wave
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[2] / "game/assets/audio/sfx"
SOURCES = {
    "765637.ogg": "ca7752508b3b64b644d28e9c292ddf240efbebdbe803a6c8b82fc79b9fe932af",
    "575582.mp3": "8c10495bb24fdef7df7677ba9e238fe4287fb89bcc26913e17982832fe7d0da6",
    "840192.mp3": "a63ccc0591dc799d428148c83c4602d61be2675a8c5400ca0f1f40daec03ee9b",
    "841413.mp3": "85ce4860a656a794043fd7ea3e4dbb35e1baec0b825b936612252c05c3f80eaf",
}
# Source, start, end, gain (dB), fade-out (s), filter. Keep the bell's natural decay
# under the handoff, and leave a breath between the two lines of handwriting.
CUTS = {
    "bell": ("765637.ogg", .412, 2.245, 6, .62, "highpass=f=260"),
    "purse": ("575582.mp3", .034, .550, 4, .09, "lowpass=f=6500"),
    "page": ("840192.mp3", .138, 1.048, 5, .12, "highpass=f=110"),
    "ink": ("841413.mp3", .16, 1.435, -5, .055, "lowpass=f=5400,atempo=1.20"),
    "flourish": ("841413.mp3", 2.206, 4.425, -5, .10, "lowpass=f=5400,atempo=1.15"),
}


def settle(name, final):
    """Render two overlapping ink trails with a shared, diffuse glassy tail."""
    rate = 32000
    rng = random.Random(801 if final else 665)
    samples = [0.] * round(rate * (1.48 if final else 1.09))
    # The stream crests at the glint, 20 animation ticks after the cue.
    land = 20 / 60
    low = band = 0.
    for i in range(int((land + .23) * rate)):
        t = i / rate
        x = min(t / land, 1.)
        sweep = math.sin(x * 2.4)
        hz = (570 + 1560 * sweep) * (1.14 if final else .9)
        f = 2 * math.sin(math.pi * hz / rate)
        low += f * band
        band += f * (rng.uniform(-1, 1) - low - .54 * band)
        env = x ** 1.7 * math.exp(-max(t - land, 0) * 22)
        samples[i] = (.36 * band + .18 * low) * env

    def grain(start, hz, gain, rise, decay, bend):
        # A slight pitch drift keeps the grains from beating in lockstep.
        phase = rng.random() * math.tau
        for i in range(round(start * rate), min(len(samples), round((start + rise + 6 * decay) * rate))):
            t = max(0., i / rate - start)
            phase += math.tau * hz / rate * (1 + bend * math.exp(-t * 18))
            env = math.sin(min(t / rise, 1.) * math.pi / 2) ** 2 * math.exp(-max(0., t - rise) / decay)
            samples[i] += gain * env * math.sin(phase)

    # A quiet swell, then very short flecks of high light around the landing.
    chord = (293.66, 440., 587.33, 880., 1174.66, 1479.98, 1760., 2349.32)
    for k in ([0, 2, 3, 5] if final else [1, 2, 4]):
        for drift in [.995, 1.004]:
            grain(.035, chord[k] * drift, .027, .3, .26 if final else .11, -.025)
    for _ in range(42):
        start = rng.uniform(.08, .8)
        hz = rng.choice(chord[3:]) * rng.choice([1, 2]) * rng.uniform(.987, 1.013)
        gain = .049 * math.exp(-abs(start - land) * 5)
        grain(start, hz, gain, rng.uniform(.006, .04), rng.uniform(.042, .14), -.024)
    # A few bright partials outlast the sweep and scatter upwards as the ink lands.
    for k, note in enumerate([3, 5, 6, 7] if final else [2, 3, 4]):
        t = land - .066 + (.0, .08, .128, .247)[k]
        hz = chord[note] * 1.5
        grain(t, hz, .097 - k * .016, .014, .254 if final else .125, -.008)
        grain(t, hz * 2.006, .037, .004, .065, .005)
    if final:
        grain(land + .31, 2637., .018, .016, .16, -.003)
        grain(land + .398, 3520., .015, .021, .18, -.005)
    grain(land - .008, 196 if final else 246.94, .28, .012, .048, .37)
    # Short, incommensurate reflections are printed offline, not run on the game bus.
    for delay in [.029, .043, .071, .097, .131]:
        n = round(delay * rate)
        for i in range(n, len(samples)):
            samples[i] += samples[i - n] * .31
    scale = (7200 if final else 5500) / max(map(abs, samples))
    pcm = [round(x * scale * min(1., (len(samples) - i) / (.16 * rate))) for i, x in enumerate(samples)]
    with wave.open(str(OUTPUT / f"daybook_{name}.wav"), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", ""))
        output.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recordings", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    for path, expected in SOURCES.items():
        if hashlib.sha256((args.recordings / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected recording: {path}")
    for name, (src, start, end, gain, tail, filters) in CUTS.items():
        chain = (f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS,"
                 f"aformat=channel_layouts=mono,{filters},volume={gain}dB,"
                 f"afade=t=in:d=0.004,areverse,afade=t=in:d={tail},areverse")
        subprocess.run([args.ffmpeg, "-nostdin", "-v", "error", "-y",
                        "-i", str(args.recordings / src), "-af", chain,
                        "-ar", "32000", "-c:a", "pcm_s16le",
                        str(OUTPUT / f"daybook_{name}.wav")], check=True)
    settle("lower", False)
    settle("upper", True)


if __name__ == "__main__":
    main()
