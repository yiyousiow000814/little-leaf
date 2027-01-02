"""Check paired table.gd and tableCheck.gd outputs. Exits nonzero on missing collision evidence."""
from pathlib import Path
import re
import sys


def check(folder):
    for name in ("Old", "New"):
        def read(suffix):
            path = folder / f"table{name}{suffix}.txt"
            log = path.read_text(encoding="utf-8")
            if re.search(r"^(?:SCRIPT ERROR|ERROR|BLOCK)", log, re.M):
                raise ValueError(f"Review errors or blocked perimeter in {path}")
            return log

        edges, center = read(""), read("Check")
        expected, unexpected = ("STOP", "THROUGH") if name == "New" else ("THROUGH", "STOP")
        if unexpected in center:
            raise ValueError(f"{name}: unexpected {unexpected}")
        for i in range(3):
            if len(re.findall(rf"^PASS {i} ", edges, re.M)) != 8:
                raise ValueError(f"{name}: missing routes at {5431+i}")
            shape = re.findall(rf"^SHAPE {i} .*StaticBody3D.*?, 8\]$", center, re.M)
            if len(shape) != 1:
                raise ValueError(f"{name}: unloaded or wrong collision at {5431+i}")
            routes = [line for line in center.splitlines() if line.startswith(f"{expected} {i} ")]
            if len(routes) != 4:
                raise ValueError(f"{name}: incomplete center test at {5431+i}")
            for axis in ("(1.0, 0.0, 0.0)", "(0.0, 0.0, 1.0)"):
                for sign in ("-1", "1"):
                    key = f"{axis} {sign} " if name == "New" else f"{sign} {axis}"
                    if sum(line.startswith(f"{expected} {i} {key}") for line in routes) != 1:
                        raise ValueError(f"{name}: missing or repeated {key} at {5431+i}")
        print(f"{name}: 24 clear edges, 3 loaded shapes, 12 {expected}")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
