"""Run the original continuous walk with two additional aisle coordinates."""
from pathlib import Path
import sys
import subprocess
import shutil

HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path/"game/project.godot").is_file())
source = (ROOT/"tools/country/through_walk.gd").read_text(encoding="utf-8")
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
if out == HERE:
    raise ValueError("Use another output directory")
shutil.copyfile(HERE/"routes.json",out/"routes.json")
needle = "\t\tfor depth in [2.35,2.85,3.35]:"
if source.count(needle) != 1:
    raise ValueError("Review the updated room planner before running")
# Use the existing gate, capsule, furniture, animation, return and floor tests.
for slug, number, side in [("oyster", "2143", "2.60"), ("viaduct", "16628", "-.50")]:
    probe = f'if subject.slug=="{slug}" and subject.id=="{number}":aisles.push_front({side})'
    if probe not in source:
        source = source.replace(needle, "\t\t"+probe+"\n"+needle)
test = out/"aisles.gd"
test.write_text(source, encoding="utf-8")
subprocess.run([sys.argv[1], "--headless", "--fixed-fps", "60", "--path", str(ROOT/"game"),
                "--script", str(test), "--", str(out)], check=True)
