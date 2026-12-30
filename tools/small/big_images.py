"""Inventory tracked Godot 3D images, large files and exact duplicate groups."""

from collections import defaultdict
import csv
import hashlib
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
SCOPE = "docs/design/godot3d"
OUTPUT = ROOT / SCOPE / "small/images.csv"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MB = 1_000_000
REPOSITORY = "yiyousiow000814/little-leaf"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE = re.compile(
    r"(?<!\\)!?\[(?:\\.|[^\]\\\n])*\]\("
    r"(?P<path><[^<>\n]+>|(?:\\.|[^\s()\\]|\([^()\n]*\))*)"
    r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?\)"""
)
CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
HTML = re.compile(r"""<(?:img|a)\b[^>]*?\b(?:src|href)\s*=\s*["']([^"']+)["']""", re.I)
DEFINITION = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*(<[^<>]+>|\S+)")
REFERENCE = re.compile(r"!?\[([^\]]+)\](?:\[([^\]]*)\]|(?![\[(]))")
URL = re.compile(r"https?://(?:raw\.githubusercontent\.com|github\.com)/[^\s<>\])\"']+")


def tracked(*pathspec):
    output = subprocess.check_output(["git", "ls-files", "-z", *pathspec], cwd=ROOT)
    return sorted({Path(p.decode("utf-8")) for p in output.split(b"\0") if p})


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as source:
        first = source.read(1024 * 1024)
        if first.startswith(b"version https://git-lfs.github.com/spec/v1"):
            raise ValueError(f"Image is an unresolved LFS pointer: {path}")
        sha.update(first)
        for block in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def markdown_destinations(text):
    """Extract path references outside fenced and inline code."""
    fence = None
    definitions = {}
    references = set()
    for line in text.splitlines():
        marker = FENCE.match(line)
        if marker:
            run, tail = marker.groups()
            if fence is None:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence) and not tail.strip():
                fence = None
            continue
        if fence is not None or line.startswith(("    ", "\t")):
            continue
        definition = DEFINITION.match(line)
        if definition:
            definitions[definition[1].casefold()] = definition[2]
            continue
        code_spans = [m.span() for m in CODE.finditer(line)]
        matches = list(INLINE.finditer(line))
        # Preserve links whose visible labels are styled as inline code.
        for match in matches:
            if not any(a <= match.start() < b for a, b in code_spans):
                yield match["path"]
        masked = CODE.sub(lambda match: " " * len(match[0]), line)
        for pattern in (HTML, URL):
            for match in pattern.finditer(masked):
                yield match[1] if pattern is HTML else match[0]
        for match in REFERENCE.finditer(masked):
            if not any(a.start() <= match.start() < a.end() for a in matches):
                references.add((match[2] or match[1]).casefold())
    for label in sorted(references & definitions.keys()):
        yield definitions[label]


def image_target(document, destination):
    value = destination.strip("<>")
    url = urlsplit(value)
    if url.scheme or url.netloc:
        if url.scheme not in {"http", "https"}:
            return None
        path = unquote(url.path).lstrip("/")
        if url.netloc == "raw.githubusercontent.com":
            prefix = REPOSITORY + "/"
        elif url.netloc == "github.com":
            prefix = REPOSITORY + "/blob/"
        else:
            return None
        if not path.startswith(prefix):
            return None
        # Ref names may contain slashes; match the scope after the ref.
        suffix = "/" + SCOPE + "/"
        if suffix not in path[len(prefix):]:
            return None
        return Path(SCOPE + "/" + path.split(suffix, 1)[1])
    path = unquote(url.path)
    if not path:
        return None
    if path.startswith("/"):
        return Path(posixpath.normpath(path.lstrip("/")))
    return Path(posixpath.normpath((document.parent / path).as_posix()))


def main():
    images = [p for p in tracked(SCOPE) if p.suffix.lower() in EXTENSIONS]
    image_set = set(images)
    documents = [p for p in tracked() if p.suffix.lower() == ".md"]
    missing = [p for p in images + documents if not (ROOT / p).is_file()]
    if missing:
        raise FileNotFoundError(f"{len(missing)} tracked inputs missing; first: {missing[0]}")
    references = defaultdict(set)
    for document in documents:
        for destination in markdown_destinations((ROOT / document).read_text(encoding="utf-8-sig")):
            path = image_target(document, destination)
            if path in image_set:
                references[path].add(document)

    by_sha = defaultdict(list)
    records = []
    for path in images:
        size = (ROOT / path).stat().st_size
        sha = digest(ROOT / path)
        by_sha[sha].append(path)
        records.append((size, path, sha))
    duplicates = {sha: group for sha, group in by_sha.items() if len(group) > 1}
    large = sum(size > MB for size, _, _ in records)
    total = sum(size for size, _, _ in records)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(("file", "MB", "md_count", "sha256", "duplicate_count"))
        for size, path, sha in sorted(records, key=lambda r: (-r[0], r[1].as_posix())):
            if size > MB or sha in duplicates:
                writer.writerow((path.as_posix(), f"{size / MB:.6f}",
                                 len(references[path]), sha, len(by_sha[sha])))

    print(f"Images: {len(images)}")
    print(f"Total MB: {total / MB:.6f}")
    print(f"Images above 1 MB: {large}")
    print(f"Duplicate content groups: {len(duplicates)}")
    print(f"Markdown documents scanned: {len(documents)}")
    print(f"Report rows: {sum(size > MB or sha in duplicates for size, _, sha in records)}")


if __name__ == "__main__":
    main()
