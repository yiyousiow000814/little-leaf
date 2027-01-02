"""Run from a repo checkout after fetching the three named revisions.
Arguments: Godot 4.6.3 executable, empty output directory, original author QA directory.
Uses the current game tree after checking it against the accepted commit.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys

HERE = Path(__file__).resolve().parent
GAME = Path("game").resolve()
ACCEPTED = "bd6fe8eb7e7037ce69a72ffef83c0938b14109e2"


def tree(rev):
    entries = sp.check_output(["git", "ls-tree", "-rz", rev, "--", "game"])
    return {p.partition(b"\t")[2].decode(): p.split()[2].decode()
            for p in entries.split(b"\0") if p}


def verify(root=Path(".")):
    accepted = tree(ACCEPTED)
    delta = json.loads((HERE / "delta.json").read_text("utf-8"))
    assert len(delta) == 30 and (tree(ACCEPTED + "^") | delta) == accepted
    assert tree("HEAD") == accepted
    for name, sha in accepted.items():
        raw = (root / name).read_bytes()
        assert hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == sha, name
    print(len(accepted), "tracked game files matched")


def run(godot, output, author):
    verify()
    output.mkdir(parents=True, exist_ok=False)
    for name, size, script, args in [
        ("off", "1920x1080", author / "关着一样吗.gd", [author / "五个着色器原来的样子"]),
        ("tunnel", "1920x1080", HERE.parent / "qa/visual.gd",
         ["--quality=high", "--weather=clear", "--condition=full",
          "--cases=" + (HERE.parent / "extra/slope-A/cameras.json").as_posix(),
          "--selection=all"]),
        ("station", "1600x900", author / "拍照_look.gd",
         [author / "相机.json", output / "station", "once", "--quality=medium"]),
    ]:
        work = output / name
        work.mkdir()
        env = dict(os.environ, LL_BUNDLE_OUT=work.as_posix())
        for key in ("APPDATA", "LOCALAPPDATA", "TMP", "TEMP"):
            (work / key).mkdir()
            env[key] = str(work / key)
        command = [godot, "--path", GAME, "--resolution", size, "--windowed",
                   "--rendering-method", "gl_compatibility", "--disable-vsync",
                   "--script", script, "--", *args]
        with (work / "run.log").open("wb") as log:
            sp.run(command, env=env, stdout=log, stderr=sp.STDOUT, check=True, timeout=540)
        assert "ERROR:" not in (work / "run.log").read_text("utf-8", errors="replace")
    log = (output / "off/run.log").read_text("utf-8")
    assert "不一样的着色器 0" in log
    rows = [json.loads(row) for row in (output / "tunnel/views.jsonl").read_text("utf-8").splitlines()]
    expected = [json.loads(row) for row in (HERE / "views.jsonl").read_text("utf-8").splitlines()]
    assert len(rows) == len(expected) == 8
    for row, ref in zip(rows, expected):
        assert row["loaded"]["ok"] and row["saved"] == 0
        assert all(row[k] == ref[k] for k in ["name", "eye", "aim", "rain", "hour"])
    sp.run([sys.executable, "-X", "utf8", author / "分项量色.py",
            author / "樱花站_月台_分项.json", author / "设计图_月台.png",
            (output / "station/樱花站_月台.jpg").as_posix()], check=True)
    verify()


if __name__ == "__main__":
    run(*(Path(p).resolve() for p in sys.argv[1:]))
