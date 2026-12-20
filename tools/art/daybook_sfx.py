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


def needle_swish(ffmpeg):
    """A short pass with a faint pitched edge. Resample the 48 kHz audition to game rate."""
    rate = 48000
    rng = random.Random(7326)

    def bandpass():
        # Each moving resonance needs its own input and output history.
        x1 = x2 = y1 = y2 = 0.

        def filter_sample(x, hz, q):
            nonlocal x1, x2, y1, y2
            w = math.tau * hz / rate
            k = math.sin(w) / (2 * q)
            y = (k * (x - x2) + 2 * math.cos(w) * y1 - (1 - k) * y2) / (1 + k)
            x1, x2, y1, y2 = x, x1, y, y1
            return y * math.sqrt(q * 2400 / hz)

        return filter_sample

    def ease(u):
        u = min(max(u, 0), 1)
        return u * u * (3 - 2 * u)

    core, edge, wind, slip, tail = (bandpass() for _ in range(5))
    phase = jitter = flutter = 0.
    duration, closest, decay = .24, .043, .052
    samples = []
    for i in range(round(rate * duration)):
        t = i / rate
        a, b, c, d = (rng.uniform(-1, 1) for _ in range(4))
        jitter = .955 * jitter + .045 * a
        flutter = .99 * flutter + .01 * c
        # Doppler shift at the nearest point, then let the air outlast the tone.
        x = (t - closest) / .018
        away = max(t - closest, 0) / decay
        hz = 2600 / (1 + .203 * x / math.sqrt(x * x + 1)) * (1 + .066 * jitter + .074 * flutter)
        phase += math.tau * hz / rate
        jet = core(a, hz, 17) + .34 * edge(b, hz * 1.19, 10)
        wire = math.sin(phase) * .205 * math.exp(-.020 * x * x)
        air = .38 * wind(c, hz * 1.52, 3.1) + .24 * slip(d, 6440 - 1480 * ease(t / .072), 2.4)
        wake = tail(c, hz * .78, 6.1)
        sample = (.52 * jet + wire) * math.exp(-away)
        sample += air * math.exp(-away / .55) + .27 * wake * math.exp(-away / 1.18)
        envelope = ease(t / (closest * .96)) * ease((duration - t) / .053)
        samples.append(round(4120.578 * envelope * sample))

    subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1",
                    "-i", "pipe:0", "-ar", "32000", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                    str(OUTPUT / "daybook_lower.wav")],
                   input=struct.pack(f"<{len(samples)}h", *samples), check=True)


def ink_sounds(ffmpeg="ffmpeg"):
    """One receding swish followed by a muted tap on the book."""
    needle_swish(ffmpeg)
    rate = 32000
    rng = random.Random(665)
    # Preserve the original tap's noise sequence independently of the new swish.
    for _ in range(14720):
        rng.random()

    # A short, muffled impact as the last letter reaches the book.
    tap = []
    touch = 0.
    for i in range(round(.055 * rate)):
        t = i / rate
        touch += .21 * (rng.uniform(-1, 1) - touch)
        phase = 190 * t + .21 * (1 - math.exp(-170 * t))
        body = math.sin(math.tau * phase) * math.exp(-104 * t)
        edge = math.sin(math.tau * 417 * t) * math.exp(-158 * t)
        tap.append((1 - math.exp(-1250 * t)) * min(1., (.055 - t) / .008) *
                   (body + .39 * edge + .87 * touch * math.exp(-154 * t)))
    scale = 2280 / max(map(abs, tap))
    with wave.open(str(OUTPUT / "daybook_upper.wav"), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", ""))
        output.writeframes(struct.pack(f"<{len(tap)}h", *(round(x * scale) for x in tap)))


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
    ink_sounds(args.ffmpeg)


if __name__ == "__main__":
    main()
