"""Read-only coverage check for #740 Codex rows against the live #765 description.

Run git fetch origin refs/pull/740/head:refs/remotes/origin/audit740 first.
Passing means each assigned ID has a row. It never implies acceptance.
"""

import argparse
import collections
import json
import re
import subprocess

FOLDER = "docs/design/world/codex/"


def read(*cmd):
    return subprocess.check_output(cmd).decode("utf8")


def assigned(ref, groups=None):
    doc = read("git", "show", ref + ":" + FOLDER + "进度清单.md")
    result = {}
    heading = "未分组"
    for line in doc.splitlines():
        if line.startswith(("## ", "### ")):
            heading = line.lstrip("# ").split("：")[0]
        fields = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if (
            len(fields) < 4
            or not re.fullmatch(r"[ABC]\d+", fields[0])
            or fields[-1] != "Codex"
        ):
            continue
        if fields[0] in result:
            raise ValueError("Duplicate assignment " + fields[0])
        result[fields[0]] = fields[1:]
        if groups is not None:
            groups[heading].append(fields[0])
    if not result:
        raise ValueError("No Codex assignments. Check table format.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design", default="origin/audit740")
    parser.add_argument("--since", help="previous design revision")
    args = parser.parse_args()
    groups = collections.defaultdict(list)
    now = assigned(args.design, groups)
    pr = json.loads(read("gh", "pr", "view", "765", "--json", "body,headRefOid"))
    counts = collections.Counter(
        re.findall(
            r"^\|\s*([ABC]\d+)\s*\|",
            pr["body"].partition("## 以往问题逐条查找")[0],
            re.MULTILINE,
        )
    )
    print(
        "740",
        read("git", "rev-parse", "--short", args.design).strip(),
        "765",
        pr["headRefOid"][:11],
        "body",
        len(pr["body"]),
        "assigned",
        len(now),
    )
    for heading, ids in groups.items():
        print(heading, len(ids), *ids)
    if args.since:
        old = assigned(args.since)
        print("Recheck", *[k for k in now if old.get(k) != now[k]])
        print("No longer assigned", *sorted(old.keys() - now.keys()))
        print(
            "Changed entry documents",
            read(
                "git",
                "diff",
                "--name-only",
                args.since,
                args.design,
                "--",
                FOLDER + "README.md",
                FOLDER + "进度清单.md",
            ).strip(),
        )
    missing = [k for k in now if counts[k] == 0]
    duplicates = [k for k in now if counts[k] > 1]
    print("Missing", *missing)
    print("Multiple rows", *duplicates)
    return int(bool(missing or duplicates))


if __name__ == "__main__":
    raise SystemExit(main())
