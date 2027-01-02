"""Summarize full-world A16 runs and keep the spawn diagnostic separate."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont


def extract(folder, output):
    rows = (folder / "trace.log").read_text(encoding="utf8").splitlines()
    assert not any(l.startswith(("SCRIPT ERROR", "FAIL ")) for l in rows)
    events = [l.rstrip() for l in rows if l.startswith(
        ("ERROR:", "CLEAR ", "BLOCK ", "SPAWN ", "DECK ", "OpenGL "))]
    (output / (folder.name + ".txt")).write_bytes(("\n".join(events) + "\n").encode())
    runs = [line.split() for line in events if line.startswith(("BLOCK ", "CLEAR "))]
    index = {(row[1], row[2]): row[0] for row in runs}
    assert len(index) == len(runs)
    return index


def main(root, output):
    output.mkdir(parents=True, exist_ok=True)
    bypass = (root/"bypass/trace.log").read_text(encoding="utf8").splitlines()
    assert not any(l.startswith(("SCRIPT ERROR", "FAIL ")) for l in bypass)
    rows = [l.rstrip() for l in bypass if l.startswith(("BYPASS ", "ERROR:", "OpenGL "))]
    assert sum(l.startswith("BYPASS ") for l in rows) == 8
    (output/"bypass.txt").write_bytes(("\n".join(rows)+"\n").encode())
    corner = (root/"corner/trace.log").read_text(encoding="utf8").splitlines()
    assert not any(l.startswith(("SCRIPT ERROR", "FAIL ")) for l in corner)
    short = [l.rstrip() for l in corner if l.startswith(("BYPASS ", "ERROR:", "OpenGL "))]
    assert sum(l.startswith("BYPASS ") for l in short) == 2
    (output/"corner.txt").write_bytes(("\n".join(short)+"\n").encode())
    first = extract(root / "paving", output)
    repeat = extract(root / "deck", output)
    assert len(first) == 160 and set(repeat) == {k for k in first if first[k] == "BLOCK"}
    for key in ("沿街", "降口"):
        for label, data in [("first", first), ("repeat", repeat)]:
            group = [v for k,v in data.items() if k[0].startswith(key)]
            print(key, label, group.count("CLEAR"), len(group))
    failed = [(k, d) for (k, d), status in repeat.items() if status == "BLOCK"]
    if not failed:
        return
    board = Image.new("RGB",(1440,442*((len(failed)+1)//2)), "#f8f6ef")
    pen = ImageDraw.Draw(board)
    font = ImageFont.truetype("arial.ttf", 22)
    for i,(key,direction) in enumerate(failed):
        with Image.open(root/"deck"/(key+direction+".jpg")) as im:
            x,y = i%2*720, i//2*442
            name = "Street" if key.startswith("沿街") else "Curb"
            side = "forward" if direction=="1" else "reverse"
            pen.text((x+10,y+6), f"{name} {key.split('_')[1]}  /  {side}   aafa6898", fill="#25484a",font=font)
            board.paste(im.resize((720,405),Image.Resampling.LANCZOS),(x,y+37))
    board.save(output/"paving.jpg",quality=94,subsampling=0)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
