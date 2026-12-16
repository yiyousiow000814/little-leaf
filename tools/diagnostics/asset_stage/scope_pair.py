"""Measure entire staff and retained cafe callbacks without child timers."""
import argparse
import hashlib
from pathlib import Path
import trace_live


def prepare(source, output):
    targets = trace_live.TARGETS
    trace_live.TARGETS = {"main": "_animate_staff", "rendering/asset_cafe": "_present_live"}
    try:
        trace_live.prepare(source, output)
    finally:
        trace_live.TARGETS = targets
    stamp = output/"candidate.sha"
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    stamp.write_bytes((stamp.read_text().strip()+"/whole-"+digest).encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.native, args.output)
