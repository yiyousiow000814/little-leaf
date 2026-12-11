"""Bake the controlled vector and native-pixel café studies into review-only kits."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from resvg_py import svg_to_bytes

from pack_illustrated_review import FURNITURE

INK = "#353449"
CREAM = "#fff1d5"
SKIN = ("#bd755b", "#a76d59", "#f0b790")
SHADE = ("#9b584c", "#80504e", "#d18779")
HAIR = ("#38364f", "#283547", "#754052")
UNIFORM = ("#f5e8cd", "#4c7d87", "#d76d61")
GREEN = "#a9c097"


def path(d, fill, stroke=INK, width=1):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" '
            'stroke-linejoin="round" stroke-linecap="round"/>')


def circle(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def svg(markup, size):
    w, h = size
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{markup}</svg>'


def render(markup, size, output):
    document = svg(markup, size)
    output.write_text(document, encoding="utf-8")
    return Image.open(BytesIO(svg_to_bytes(svg_string=document))).convert("RGBA")


def vector_head(role, rear):
    hair, skin, shade = HAIR[role], SKIN[role], SHADE[role]
    shapes = path("M4 16Q1 10 5 6Q9 2 16 3Q23 2 26 9L27 17Q25 22 19 24L8 23Z", hair)
    if role == 2:
        shapes += path("M7 9Q1 9 2 14Q4 17 1 23Q5 24 8 19L10 12Z", hair)
        shapes += path("M7 9l-4 2 4 1 2 3 1-4 3-2Z", "#f4a27e", "none")
    if rear:
        shapes += path("M5 12Q9 15 8 20M11 7Q17 6 20 9", "none", "#555268")
        shapes += path("M12 23L13 25H19L20 22", shade, "none")
    else:
        shapes += path("M8 11Q15 12 18 8Q21 13 25 13L26 18Q25 23 21 25H15Q8 23 7 19Q4 19 5 16Q6 14 8 15Z", skin)
        shapes += path("M8 18Q13 24 24 21Q22 25 17 25Q10 23 8 18Z", shade, "none")
        shapes += path("M12 15q2-2 4 0m6 0q1.4-2 3 0m-8 5q1.7 1.6 3.5-.3", "none", INK, .8)
        for x in (14.4, 23.6):
            shapes += circle(x, 16.5, 1.3, INK) + circle(x + .3, 16, .4, CREAM)
        shapes += path("M10 18h2m10 1h2", "none", "#ec967e", .7)
    if role == 0:
        shapes += path("M5 9L4 6Q3 3 7 2Q9-.4 13 2Q17-.4 20 2Q25 1 26 5Q27 8 22 9L21 11Q11 11 6 10Z", CREAM)
        shapes += path("M6 8Q14 8 22 9L21 11Q13 12 6 10Z", "#d4af90", "none")
    if role == 1:
        shapes += path("M7 11l4 2m-3-3 4 2", "none", "#efbd77", .9)
    return shapes


def vector_torso(role, rear):
    shapes = path("M6 3L10 2Q13 3 15 2L18 4L20 11L20 19Q13 22 3 19L4 11Z", UNIFORM[role])
    shapes += path("M4 14Q10 19 20 15V19Q12 22 3 19Z", ("#c39784", "#385667", "#a94e53")[role], "none")
    if rear:
        shapes += path("M5 13Q12 11 20 14m-7 0l-3 3m3-3 3 3", CREAM, CREAM, .7)
    elif role < 2:
        shapes += path("M8 6L15 7L17 19Q12 21 6 18Z", ("#b44f57", "#eec693")[role], "none")
        shapes += path("M9 13Q12 14 14 13L14 16Q11 17 9 15Z", "none", CREAM, .7)
    else:
        shapes += path("M8 3L12 7L17 4m-6 4-1 5 6 2 2-6", "none", CREAM, .9)
    return shapes


def vector_people(out, source):
    canvas = '<g id="characters">'
    for role, name in enumerate(("chef", "waiter", "customer")):
        for face in range(4):
            rear = face >= 2
            for layer, markup, dimension in (
                (0, vector_head(role, rear), (28, 26)),
                (3, vector_torso(role, rear), (22, 22)),
            ):
                w, h = dimension
                canvas += (f'<g id="{name}-{face}-{layer}" transform="translate({face*128+2} {(role+layer)*128+2}) '
                           f'scale({124/w} {124/h})">{markup}</g>')
        for col, (w, h, d, color) in enumerate((
            (5, 13, "M1 1Q2 0 4 1L4.5 10Q4 13 2 12L.5 10Z", SKIN[role]),
            (6, 12, "M1 1Q3 0 5.5 1L5 11H1Z", "#63576a"),
            (8, 4, "M1 1Q3 0 4 1L7 2Q8 3 6 3.5H1Z", INK),
        )):
            shape = path(d, color, INK, .5)
            canvas += (f'<g transform="translate({col*128+2} {(role+6)*128+2}) '
                       f'scale({124/w} {124/h})">{shape}</g>')
    render(canvas + "</g>", (512, 1152), source / "vector-people.svg").save(out / "human-vector-people.png")


def vector_chair(rear):
    legs = path("M29 118l12 3-3 70-11-5Zm94-4 13-5 5 71-12 7Zm-49 13 15 0-2 83-12-6Z", "#aa6855", INK, 3)
    seat = path("M30 111Q25 106 36 100L74 83Q83 79 94 85L133 104Q141 110 135 119L90 144Q82 149 71 143L32 123Q25 120 30 111Z",
                "#cf8464", INK, 3)
    seat += path("M30 109L72 130Q84 136 94 130L135 108", "none", "#ffc995", 4)
    back = path("M28 104L27 45Q28 36 35 39L80 62Q90 66 91 76V135L80 130V88L38 67V111Z", "#b87559", INK, 3)
    back += path("M40 47L80 67Q86 71 85 80L85 90L34 64Q32 61 33 53Z",
                 "#75a396" if rear else "#bed1a6", INK, 3)
    back += path("M38 49L78 69", "none", "#e0dfb7", 3)
    if rear:
        return legs + seat, back
    return legs + seat, f'<g transform="translate(168 0) scale(-1 1)">{back}</g>'


def vector_table():
    return (
        '<ellipse cx="132" cy="216" rx="76" ry="14" fill="#514151" opacity=".20"/>'
        + path("M62 121L73 126L68 208L59 203ZM195 123L206 118L207 204L199 210ZM129 140L145 137L143 231L131 236Z", "#956354", INK, 3)
        + path("M35 101Q56 68 125 57Q141 54 156 62L217 91Q241 102 224 114L158 150Q144 158 129 154L50 119Q29 110 35 101Z", "#a86a55", INK, 3.5)
        + path("M38 94L119 54Q134 47 149 53L219 86Q238 96 221 105L157 140Q142 148 128 142L47 108Q29 101 38 94Z", "#efbc83", INK, 3.5)
        + path("M55 93L121 61Q132 56 143 60L208 91M65 110L131 77M111 131L185 94", "none", "#d79d71", 2.4)
    )


def vector_stove(front):
    top = path("M16 108L172 30L328 108L172 186Z", "#f3dcc0", INK, 4)
    body = path("M16 108L172 186L328 108V186L172 264L16 186Z", "#677f85", INK, 4)
    body += path("M172 186L328 108V186L172 264Z", "#426270", INK, 4)
    if front:
        body += path("M36 137L151 194V237L36 179Z", "#31535f", INK, 3)
        body += path("M52 155L135 196L135 217L52 176Z", "#91acaa", INK, 3)
        body += path("M61 167L124 199", "none", "#d2c6a6", 4)
        body += circle(257, 170, 6, "#e9a46e") + circle(280, 157, 6, "#e9a46e")
    else:
        body += path("M192 192L303 136M192 209L303 153M192 227L303 171", "none", "#668184", 3)
    return body + top + path("M35 104L172 37L303 104", "none", "#fff0ce", 4)


def vector_tree():
    return (
        '<ellipse cx="193" cy="399" rx="78" ry="14" fill="#425449" opacity=".23"/>'
        + path("M161 385Q185 379 178 260L153 223L175 222L195 250L215 219L233 233L210 284Q202 350 227 385Z", "#855a50", "#4d494a", 5)
        + path("M188 386Q196 355 188 303M212 265L228 245", "none", "#bd8462", 5)
        + path("M62 198Q38 172 66 123Q57 77 106 55Q122 16 175 25Q218 0 245 40Q298 31 311 76Q352 94 337 138Q369 178 329 214Q322 253 280 258Q260 286 211 270Q174 292 139 271Q101 277 89 244Q61 238 62 198Z",
               "#678e6d", "#496a5d", 5)
        + path("M62 171Q55 142 78 121Q65 80 110 64Q126 23 175 34Q214 11 245 50Q288 40 303 82Q336 97 326 130Q342 160 312 184Q284 197 255 189Q237 216 201 191Q166 211 145 190Q95 216 62 171Z",
               "#9bb783", "none")
        + path("M95 125Q103 91 142 92Q144 64 188 62Q218 56 236 79Q275 70 290 102Q257 98 239 121Q210 102 178 121Q140 103 95 125Z", "#bfd09a", "none")
        + "".join(circle(x, y, r, CREAM) for x, y, r in ((123, 117, 3),(236, 99, 4),(264, 134, 3),(153, 148, 3)))
    )


PALETTE = {".": None, "X": INK, "c": CREAM, "h": "#e9ad84", "s": "#ae6b64",
           "r": "#d16c62", "m": "#814751", "b": "#466c79", "a": "#86a6a2",
           "o": "#b77855", "y": "#e9ae72", "l": "#f4d29a", "v": "#658d72",
           "g": "#8bab7a", "n": "#b7ca91"}

# Authored on the final pixel grid. The cropped part is placed as whole pixels.
FRINGE = (
    "......XXXXXXXXX......", "....XXmmmmmmmmmXX....", "...XmmmmmmmmmmmmmXX..",
    "..XmmmmmmmmmmmmmmmmX.", ".XmmmmmmmmmmmmmmmmmX.", ".XmmmmmmmmmmmXXmmmmX.",
    "XmmmmmmmmmmmXhhXmmmXX", "XmmmmmmmmmXXhhhhXmmmX", "XmmXmmmmXXhhhhhhhXmmX",
    "XmmXmmXXhhhhhhhhhhXmX", "XmmXhhhXhhhhhhXhhhXmX", ".XhXhhhXhhhhhhXhhhXmX",
    ".XhhhhhhhhhhhhhhhhhX.", "..XhhshhhhhhhhhshhX..", "...XhhhhhhhhhhhhhX...",
    "....XXhhhhXhhhXXX....", "......XXssXXXX.......", "........XX...........",
)
REAR_HAIR = (
    "......XXXXXXXXX......", "....XXmmmmmmmmmXX....", "...XmmmmmmmmmmmmmXX..",
    "..XmmmmmmmmmmmmmmmmX.", ".XmmmXXmmmmmmmmmmmmX.", ".XmmmmXXmmmmmmmmmmmX.",
    "XmmmmmmXXmmmmmmmmmmXX", "XmmmmmmmXmmmmmmmmmmmX", "XmmmmmmmXmmmmXmmmmmmX",
    "XmmmmmmmmmmmmXmmmmmmX", "XmmmmmmmmmmmXmmmmmmmX", ".XmmmmmmmmmmXmmmmmmX.",
    ".XmmmmmmmmmmXmmmmmmX.", "..XmmmmmmmmmmmmmmmX..", "...XXmmmmmmmmmmXXX...",
    ".....XXmmmmmmXX......", ".......XssssX........", "........XXXX.........",
)
TOQUE = (
    "....XXXXX.XXXX.......", "..XXcccccXccccXX.....", ".XccccccccccccccXX...",
    "XccccccccccccccccX...", "XcccccccccccccccX....", ".XXcccccccccccXX.....",
    "...XlllllllllX.......", "...XXXXXXXXXXX.......",
)
BODY = (
    "......XXXXXXXXX.....", "....XXbbbbbbbbbXX...", "...XbbbbbbbbbbbbbX..",
    "...XbbccccccccbbbX..", "..XbbbccccccccbbbX..", "..XbbbccccccccbbbX..",
    "..XbbbccccccccbbbX..", "..XbbbccccccccbbbX..", "..XbbbcccXXcccbbbX..",
    "..XbbbcccXXcccbbbX..", "..XbbbccccccccbbbX..", ".XbbbbccccccccbbbbX.",
    ".XbbbbccccccccbbbbX.", ".XbbbbbbbbbbbbbbbbX.", "..XXXXXXXXXXXXXXXX..",
)


def stamp(canvas, rows, offset, replacements=""):
    colors = PALETTE.copy()
    for pair in replacements.split():
        old, new = pair
        colors[old] = PALETTE[new]
    drawer = ImageDraw.Draw(canvas)
    ox, oy = offset
    for y, row in enumerate(rows, oy):
        for x, key in enumerate(row, ox):
            if colors[key] is not None:
                drawer.point((x, y), colors[key])


def pixel_people(out):
    atlas = Image.new("RGBA", (256, 576))
    for role, colors in enumerate(("mX", "mb hs", "mr")):
        for face in range(4):
            head = Image.new("RGBA", (28, 26))
            stamp(head, REAR_HAIR if face >= 2 else FRINGE, (4, 7), colors)
            if role == 0:
                stamp(head, TOQUE, (5, 1))
            elif role == 1:
                stamp(head, ("ll", ".l"), (8, 12))
            else:
                stamp(head, (".XX..", "XmmX.", "XmmX.", ".XmmX", "XmmX.", "XXX.."), (2, 12))
                stamp(head, (".ll", "rl.", ".r."), (5, 12))
            stamp(head, ("XssX", "XhhX"), (12, 24), colors)
            atlas.paste(head, (face*64+2, role*64+2))
            body = Image.new("RGBA", (22, 22))
            uniform = ("bc cr", "ca", "br cm")[role]
            if face >= 2:
                uniform = ("bc cy", "cb", "br cr")[role]
            stamp(body, BODY, (1, 3), uniform)
            atlas.paste(body, (face*64+2, (role+3)*64+2))
        for col, rows in enumerate((
            (".XXX.", "XhhhX", "XhhhX", "XhhhX", "XhhhX", "XhhhX", "XhhhX", "XhhhX", "XhhhX", "XhssX", "XsssX", ".XXX."),
            (".XXXX.", "XbbbbX", "XbbbbX", "XbbbbX", "XbbbbX", "XbbbbX", "XbbbbX", "XbbbbX", "XbbXX.", ".XX..."),
            ("..XXX...", ".XbbbXX.", "XbbbbbbX", ".XXXXXX."),
        )):
            stamp(atlas, rows, (col*64+2, (role+6)*64+2), "hs" if role == 1 else "")
    atlas.save(out / "human-native-pixel-people.png")


def pixel_prop(kind, rear=False):
    sizes = {"table": (66, 66), "chair-seat": (42, 57), "chair-back": (42, 57),
             "stove": (86, 69), "tree": (96, 110)}
    canvas = Image.new("RGBA", sizes[kind])
    drawer = ImageDraw.Draw(canvas)

    def polygon(points, color, border=True):
        drawer.polygon(points, fill=PALETTE[color], outline=INK if border else None)

    if kind == "table":
        drawer.ellipse((13, 52, 52, 60), fill="#51415133")
        polygon([(15,28),(19,30),(17,53),(14,51)],"o")
        polygon([(48,30),(52,28),(52,50),(49,52)],"o")
        polygon([(31,34),(36,34),(35,57),(32,59)],"o")
        polygon([(8,24),(32,13),(37,13),(57,23),(58,28),(36,40),(30,40),(8,29)],"o")
        polygon([(8,24),(32,13),(37,13),(57,23),(55,26),(35,36),(31,36),(9,26)],"y")
        drawer.line([(13,24),(32,15),(36,15),(51,22)],fill=PALETTE["l"])
        stamp(canvas, (".ll..", "l..ll", ".ll.."), (26, 24))
    elif kind == "chair-seat":
        polygon([(7,28),(11,29),(9,47),(7,46)],"o")
        polygon([(32,28),(35,26),(35,43),(32,45)],"o")
        polygon([(18,34),(22,34),(22,52),(18,51)],"o")
        polygon([(7,28),(20,21),(33,27),(33,31),(20,38),(7,32)],"o")
        polygon([(7,28),(20,21),(33,27),(33,28),(20,35),(7,29)],"y")
        drawer.line([(10,28),(20,23),(30,27)],fill=PALETTE["l"])
    elif kind == "chair-back":
        polygon([(7,10),(10,9),(21,15),(23,18),(23,35),(20,34),(19,23),(10,18),(10,28),(7,26)],"o")
        polygon([(8,11),(10,10),(21,16),(21,22),(8,16)],"v" if rear else "g")
        drawer.line([(9,11),(20,17)],fill=PALETTE["n"])
        if not rear:
            canvas = ImageOps.mirror(canvas)
    elif kind == "stove":
        polygon([(4,27),(43,7),(82,27),(82,47),(43,66),(4,47)],"a")
        polygon([(43,46),(82,27),(82,47),(43,66)],"b")
        polygon([(4,27),(43,7),(82,27),(43,46)],"c")
        drawer.line([(8,26),(43,9),(76,26)],fill=PALETTE["l"])
        if not rear:
            polygon([(9,34),(37,48),(37,59),(9,45)],"b")
            polygon([(12,38),(34,49),(34,54),(12,43)],"a")
            stamp(canvas, ("ll", "lo"), (62, 46))
            stamp(canvas, ("ll", "lo"), (71, 41))
        else:
            drawer.line([(49,52),(76,38)],fill=PALETTE["a"])
            drawer.line([(49,57),(76,43)],fill=PALETTE["a"])
    else:
        drawer.ellipse((28, 97, 67, 102),fill="#42544944")
        polygon([(38,96),(44,86),(44,67),(37,55),(46,56),(50,63),(57,53),(61,58),(53,71),(53,85),(58,96)],"o")
        polygon([(15,45),(15,32),(23,24),(25,15),(34,9),(43,9),(48,5),(60,5),(67,12),
                 (76,13),(82,20),(83,28),(89,34),(89,45),(84,52),(82,57),(73,61),
                 (67,60),(59,67),(47,67),(43,64),(33,65),(30,61),(22,60),(16,55)],"v")
        polygon([(16,40),(16,32),(24,25),(27,16),(35,10),(44,11),(49,7),(59,7),(66,13),
                 (74,14),(81,22),(81,29),(87,34),(87,41),(81,47),(74,47),(69,52),
                 (60,52),(55,58),(48,58),(44,53),(34,55),(29,48),(23,48)],"g",False)
        polygon([(25,29),(29,23),(34,22),(36,15),(42,13),(49,14),(54,10),(60,11),(64,17),
                 (72,17),(76,21),(73,25),(66,24),(61,28),(50,27),(45,33),(38,30),(29,33)],"n",False)
        for x, y in ((35,26),(58,18),(70,35),(43,40),(24,39)):
            stamp(canvas, (".c", "cc"), (x,y))
    return canvas


def props(out, source, mode):
    atlas = Image.open(out / "human-anime-furniture.png").convert("RGBA")

    def piece(name, markup, size, rear=False):
        if mode == "vector":
            return render(markup, size, source / f"{name}.svg")
        key = name.removesuffix("-rear").removesuffix("-front")
        native = pixel_prop(key, rear)
        if key == "tree":
            native.save(source / "native-tree.png")
        return native.resize(size, Image.Resampling.NEAREST)

    for turn in range(4):
        rear = turn in (1, 2)
        orientation = "rear" if rear else "front"
        seat, back = vector_chair(rear)
        for kind, drawing, region, offset in (
            ("chair-seat", seat, "chair_seat", (0, 56)),
            ("chair-back", back, "chair_back", (8, 0)),
        ):
            layer = piece(f"{kind}-{orientation}", drawing, (168, 228), rear)
            if turn in (2, 3):
                layer = ImageOps.mirror(layer)
            x, y, w, h = FURNITURE[region][0][turn]
            ox, oy = offset
            atlas.paste(layer.crop((ox, oy, ox+w, oy+h)), (x, y))
        x, y, w, h = FURNITURE["stove_base"][0][turn]
        stove = piece(f"stove-{orientation}", vector_stove(not rear), (w, h), rear)
        atlas.paste(ImageOps.mirror(stove) if turn in (2, 3) else stove, (x,y))

    x, y, w, h = FURNITURE["table_body"][0][0]
    atlas.paste(piece("table", vector_table(), (w,h)), (x,y))
    atlas.save(out / f"human-{mode}-furniture.png", optimize=True)
    tree = (piece("tree", vector_tree(), (384,440)) if mode == "vector" else pixel_prop("tree"))
    tree.save(out / f"human-{mode}-tree.png")
    # Keep the ground subordinate to silhouettes and the placement grid.
    if mode == "vector":
        grass = render(
            f'<rect width="64" height="64" fill="{GREEN}"/>'
            + path("M3 22Q22 16 35 24T61 28Q42 28 29 24T3 22Z", "#a7be95", "none"),
            (64,64), source / "lawn.svg",
        )
    else:
        grass = Image.new("RGB", (64,64), GREEN)
        for x,y in ((9,7),(43,19),(15,51),(57,46),(31,34)):
            ImageDraw.Draw(grass).line((x,y,x+1,y), fill="#a6bd93")
    grass.save(out / f"human-{mode}-lawn.png")


def build(out, source):
    source.mkdir(parents=True, exist_ok=True)
    vector_people(out, source)
    pixel_people(out)
    template = (out / "human-anime.tres").read_text(encoding="utf-8")
    for mode in ("vector", "native-pixel"):
        props(out, source, mode)
        kit = template.replace("human-anime-", f"human-{mode}-")
        if mode == "native-pixel":
            kit = kit.replace("cell_size = 128", "cell_size = 64")
            kit = kit.replace("native_pixels = false", "native_pixels = true")
            kit = kit.replace("head_width = 31.0", "head_width = 28.0")
        (out / f"human-{mode}.tres").write_text(kit, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("editable_sources", type=Path)
    args = parser.parse_args()
    build(args.output, args.editable_sources)
