"""Render Little Leaf's original checkout sounds with the Python standard library."""
import math
import random
import struct
import wave
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "game/assets/audio/sfx"
RATE = 32000
rng = random.Random(665)
tau = math.tau


def sound(seconds):
    return [0.0] * round(RATE * seconds)


def strike(samples, start, hz, decay, gain, attack=.001):
    for i in range(round(start * RATE), len(samples)):
        t = i / RATE - start
        if t > 9 * decay:
            break
        samples[i] += gain * min(1, t / attack) * math.exp(-t / decay) * math.sin(tau * hz * t)


def sweep(samples, start, duration, lo, hi, gain, bend=0, texture=0):
    # Difference of two low passes. Each gesture has its own friction envelope.
    a = b = 0
    for i in range(round(start * RATE), min(len(samples), round((start + duration) * RATE))):
        x = max(0, i / RATE - start) / duration
        pressure = math.sin(math.pi * x)
        tilt = 1 + bend * x
        noise = rng.uniform(-1, 1)
        a += (noise - a) * (1 - math.exp(-tau * lo * tilt / RATE))
        b += (noise - b) * (1 - math.exp(-tau * hi * tilt / RATE))
        grain = 1 + texture * math.sin(i * .017 + 5 * pressure) * math.sin(i * .004)
        samples[i] += gain * pressure * grain * (b - a)


def save(name, samples, peak):
    scale = 32767 * peak / max(map(abs, samples))
    pcm = [round(s * scale * min(1, (len(samples) - i) / (.035 * RATE))) for i, s in enumerate(samples)]
    with wave.open(str(OUT / ("daybook_" + name + ".wav")), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes(struct.pack("<%dh" % len(pcm), *pcm))


# Felt-damped brass desk bell. Slightly split modes give one struck note a soft beat.
bell = sound(1.16)
strike(bell, 0, 296, .018, .42)
sweep(bell, 0, .018, 550, 5200, .46)
for freq, decay, level in [(1174, .253, .58), (1177, .185, .24), (2352, .103, .14),
                           (3121, .136, .21), (4822, .055, .063), (6120, .023, .034)]:
    strike(bell, .004, freq, decay, level, .002)
save("bell", bell, .34)

# The purse settles on wood. The coins inside have short, muffled resonances.
purse = sound(.38)
strike(purse, 0, 191, .038, .55, .003)
strike(purse, .003, 365, .018, .2)
sweep(purse, 0, .12, 180, 1400, .72)
for at, freq, level in [(.013, 1761, .20), (.048, 2093, .117), (.112, 2637, .068)]:
    strike(purse, at, freq, .048, level)
    strike(purse, at, freq * 1.65, .024, level * .49)
    sweep(purse, at, .025, 750, 5800, level * 1.6)
save("purse", purse, .32)

page = sound(.80)
sweep(page, 0, .19, 1450, 4600, .23, -.35, .5)
sweep(page, .09, .41, 180, 1080, .82, 1.35, .38)
sweep(page, .23, .37, 820, 3200, .25, -.55, .68)
for at in [.04, .147, .256, .285, .393, .46, .557]:
    sweep(page, at, rng.uniform(.014, .043), 600, 3400, rng.uniform(.12, .38))
sweep(page, .49, .21, 130, 680, 1.1, -.58)
strike(page, .536, 178, .045, .13, .005)
save("page", page, .25)

for name, strokes in [("ink", [.083, .043, .097, .061, .142, .05]),
                      ("flourish", [.093, .055, .149, .036, .158])]:
    pen = sound(.96)
    start = .012
    for n, seconds in enumerate(strokes):
        weight = rng.uniform(.43, 1)
        sweep(pen, start, seconds, 1750, 5450, weight * .31, (-1)**n * .42, .93)
        # Small pressure changes in a downstroke and brief nib contact.
        sweep(pen, start, .018, 680, 3450, .18, -.45)
        sweep(pen, start + seconds * .51, seconds * .42, 1040, 3900, weight * .22, -.34, .4)
        sweep(pen, start, seconds, 530, 1180, weight * .46, .35, .51)
        strike(pen, start, rng.uniform(507, 694), .013, weight * .098)
        start += seconds + rng.uniform(.024, .059)
    save(name, pen, .13)
