"""Audit local inline Markdown links; optionally repair unique filename matches."""

import argparse
from collections import defaultdict
import csv
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote, unquote


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/design/godot3d"
REPORT = DOCS / "small/links.csv"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
# Match links and images, with optional angle brackets or a quoted title.
LINK = re.compile(
    r"(?<!\\)!?\[(?:\\.|[^\]\\\n])*\]\("
    r"(?P<path><[^<>\n]+>|(?:\\.|[^\s()\\]|\([^()\n]*\))*)"
    r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?\)"""
)
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")


def sparse_entries():
    """Recognize tracked targets deliberately omitted by a sparse checkout."""
    if not (ROOT / ".git").exists():
        return set(), set()
    entries = subprocess.check_output(
        ["git", "ls-files", "-t", "-z"], cwd=ROOT
    ).split(b"\0")
    files = {
        ROOT / os.fsdecode(entry[2:])
        for entry in entries if entry.startswith(b"S ")
    }
    directories = {parent for path in files for parent in path.parents}
    return files, directories


def link_matches(text):
    """Yield line number and destination span, excluding Markdown code blocks."""
    fence = None
    offset = 0
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        marker = FENCE.match(line)
        if marker:
            run, tail = marker.groups()
            if fence is None:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence) and not tail.strip():
                fence = None
        elif fence is None and not line.startswith(("    ", "\t")):
            code = [m.span() for m in INLINE_CODE.finditer(line)]
            for match in LINK.finditer(line):
                if any(start <= match.start() < end for start, end in code):
                    continue
                start, end = match.span("path")
                yield number, offset + start, offset + end, match["path"]
        offset += len(line)


def local_parts(destination):
    angled = destination.startswith("<") and destination.endswith(">")
    value = destination[1:-1] if angled else destination
    if not value or value.startswith("#") or value.lower().startswith(
        ("http://", "https://", "mailto:")
    ):
        return None
    path, separator, fragment = value.partition("#")
    return unquote(path), separator + fragment, angled


def target_path(document, path):
    return Path(os.path.abspath(document.parent / path))


def audit(documents, sparse_files, sparse_dirs, candidates, fix=False):
    broken = []
    fixed = 0
    for document in documents:
        text = document.read_bytes().decode("utf-8")
        edits = []
        for line, start, end, destination in link_matches(text):
            parts = local_parts(destination)
            if parts is None:
                continue
            path, fragment, angled = parts
            target = target_path(document, path)
            if target.exists() or target in sparse_files or target in sparse_dirs:
                continue
            matches = candidates.get(target.name, ())
            if fix and len(matches) == 1:
                relative = os.path.relpath(matches[0], document.parent).replace(os.sep, "/")
                replacement = quote(relative, safe="/-._~") + fragment
                if angled:
                    replacement = "<" + replacement + ">"
                edits.append((start, end, replacement))
            else:
                broken.append((document.relative_to(ROOT).as_posix(), line, destination))
        if edits:
            for start, end, replacement in reversed(edits):
                text = text[:start] + replacement + text[end:]
            document.write_bytes(text.encode("utf-8"))
            fixed += len(edits)
    return broken, fixed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="repair only unique filename matches")
    args = parser.parse_args()
    sparse_files, sparse_dirs = sparse_entries()
    documents = sorted(DOCS.rglob("*.md"))
    omitted_documents = {p for p in sparse_files if p.is_relative_to(DOCS) and p.suffix == ".md"}
    if omitted_documents:
        raise RuntimeError("All Markdown documents must be present before scanning.")

    candidates = defaultdict(list)
    files = {p for p in DOCS.rglob("*") if p.is_file()}
    files.update(p for p in sparse_files if p.is_relative_to(DOCS))
    for path in sorted(files):
        candidates[path.name].append(path)

    broken, fixed = audit(documents, sparse_files, sparse_dirs, candidates, fix=args.fix)
    if args.fix:
        print(f"fixed {fixed} links")
        broken, _ = audit(documents, sparse_files, sparse_dirs, candidates)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("file", "line", "link"))
        writer.writerows(broken)
    print(f"checked {len(documents)} files, broken {len(broken)} links")


if __name__ == "__main__":
    main()
