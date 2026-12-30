"""List complete res:// references absent from the case-sensitive tracked tree."""

from collections import Counter, defaultdict
import csv
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs/design/godot3d/small/missing_resources.csv"
EXTENSIONS = {".gd", ".tscn", ".tres", ".gdshader", ".gdshaderinc"}
QUOTED_RESOURCE = re.compile(
    r'''"(res://(?:\\.|[^"\\])*)"|'(res://(?:\\.|[^'\\])*)' '''
    .strip()
)


def tracked_game():
    data = subprocess.check_output(["git", "ls-files", "-z", "game"], cwd=ROOT)
    return sorted({p.decode("utf-8") for p in data.split(b"\0") if p})


def references(text):
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("#", "//")):
            continue
        for match in QUOTED_RESOURCE.finditer(line):
            value = match[1] if match[1] is not None else match[2]
            tail = line[match.end():].lstrip()
            path = value.removeprefix("res://")
            if "%" in value or "{" in value or tail.startswith(("+", "%")) or value.endswith("/"):
                kind = "constructed"
            elif PurePosixPath(path).suffix:
                kind = "complete"
            else:
                kind = "folder"
            yield number, value, kind


def ignored_paths(paths):
    if not paths:
        return set()
    command = ["git", "check-ignore", "--no-index", "-z", "--stdin"]
    data = b"".join(p.encode("utf-8") + b"\0" for p in sorted(paths))
    result = subprocess.run(command, cwd=ROOT, input=data, stdout=subprocess.PIPE, check=False)
    if result.returncode not in (0, 1):
        raise RuntimeError(f"git check-ignore failed with status {result.returncode}")
    return {p.decode("utf-8") for p in result.stdout.split(b"\0") if p}


def main():
    paths = tracked_game()
    path_set = set(paths)
    sources = [p for p in paths if PurePosixPath(p).suffix in EXTENSIONS
               or PurePosixPath(p).name == "project.godot"]
    same_name = defaultdict(list)
    for path in paths:
        same_name[PurePosixPath(path).name].append(path)
    counts = Counter()
    missing = []
    for source in sources:
        text = (ROOT / source).read_text(encoding="utf-8-sig")
        for line, value, kind in references(text):
            counts[kind] += 1
            if kind != "complete":
                continue
            path = "game/" + value.removeprefix("res://")
            if path in path_set:
                continue
            if value.startswith("res://.godot/"):
                counts["godot_cache"] += 1
                continue
            missing.append((source, line, value, path))

    ignored = ignored_paths({row[3] for row in missing})
    rows = []
    for source, line, resource, path in missing:
        if path in ignored:
            counts["ignored"] += 1
            continue
        alternatives = ";".join(same_name.get(PurePosixPath(path).name, ()))
        rows.append((source, line, resource, alternatives))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(("file", "line", "path", "same_name_files"))
        writer.writerows(rows)
    print(f"Files scanned: {len(sources)}")
    print(f"Complete references: {counts['complete']}")
    print(f"Constructed references: {counts['constructed']}")
    print(f"Folder references: {counts['folder']}")
    print(f"Ignored references: {counts['ignored']}")
    print(f"Godot cache references: {counts['godot_cache']}")
    print(f"Missing complete references: {len(rows)}")
    print(f"Unique missing paths: {len({row[2] for row in rows})}")


if __name__ == "__main__":
    main()
