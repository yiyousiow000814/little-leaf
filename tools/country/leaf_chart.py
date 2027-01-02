"""Measure the six A11 crowns from leaf_chart.gd, excluding the solid background."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# Rows are mean, brightest third, darkest third from #740 / 树叶第 2 版.
REFERENCE = {
    "round": [[127,158,94],[165,196,111],[91,121,77]],
    "lime": [[138,164,92],[178,202,110],[98,124,74]],
    "windpine": [[103,133,93],[125,157,105],[79,107,81]],
    "ginkgo": [[196,161,73],[244,201,96],[144,119,52]],
    "orange_t": [[184,123,63],[236,163,82],[138,89,46]],
    "redmaple": [[168,86,55],[218,111,66],[122,60,43]],
}


def measure(prefix, kind, variant):
    path = Path(f"{prefix}{variant}{kind}.png")
    a = np.asarray(Image.open(path).convert("RGB"))
    mask = np.any(a != a[0,0], axis=2)
    assert .10 < mask.mean() < .94, path
    crown = a[mask]
    thirds = np.array_split(crown[np.argsort(crown @ [.2126,.7152,.0722])],3)
    values = np.rint([p.mean(0) for p in (crown,thirds[2],thirds[0])]).astype(int)
    return values, np.abs(values - REFERENCE[kind]).max()


if __name__ == "__main__":
    passed = True
    for name in REFERENCE:
        for variant in range(4):
            rgb, worst = measure(sys.argv[1], name, variant)
            print(name, variant, *rgb.flatten(), worst)
            passed &= worst <= 15
    sys.exit(0 if passed else 1)
