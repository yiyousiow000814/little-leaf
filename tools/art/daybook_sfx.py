"""Prepare recorded Daybook foley and synthesize the ink swish and tap."""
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


def ink_sounds():
    """One receding swish followed by a muted tap on the book."""
    rate = 32000
    rng = random.Random(665)

    def write(name, samples, peak):
        scale = peak / max(map(abs, samples))
        with wave.open(str(OUTPUT / f"daybook_{name}.wav"), "wb") as output:
            output.setparams((1, 2, rate, 0, "NONE", ""))
            output.writeframes(struct.pack(f"<{len(samples)}h", *(round(x * scale) for x in samples)))

    # A breathy "x" onset gives way to a soft, receding rush of air.
    # Wide damping keeps the sweep from ringing like a whistle.
    swish = []
    low = band = 0.
    for i in range(round(.46 * rate)):
        t = i / rate
        u = min(t / .31, 1.)
        hz = 920 + 2850 * (1 - u) ** 2
        damping = .36 + .38 * (1 - u) ** 4
        f = 2 * math.sin(math.pi * hz / rate)
        low += f * band
        band += f * (rng.uniform(-1, 1) - low - damping * band)
        attack = math.sin(min(t / .078, 1.) * math.pi / 2) ** 2
        swish.append(band * attack * math.exp(-3.6 * t) * (1 - (t / .46) ** 2))
    write("lower", swish, 2310)

    # The last letter lands once. A soft attack damps the book's short knock.
    tap = []
    for i in range(round(.13 * rate)):
        t = i / rate
        body = math.sin(math.tau * 329 * t) * math.exp(-49 * t)
        edge = math.sin(math.tau * 815 * t) * math.exp(-102 * t)
        touch = rng.uniform(-1, 1) * math.exp(-310 * t)
        tap.append((1 - math.exp(-950 * t)) * (body + .52 * edge + .29 * touch))
    write("upper", tap, 2750)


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
    ink_sounds()


if __name__ == "__main__":
    main()
