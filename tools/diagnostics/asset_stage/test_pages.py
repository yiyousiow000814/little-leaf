"""Exercise exporter shelf packing, region sampling and shared alpha masks outside the game."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

CHECK = """extends SceneTree
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const Packer = preload("res://sprite_pages.gd")

func _initialize():
    call_deferred("run")

func run():
    var bundle = {"sprites":{}}
    for index in 108:
        var size = Vector2i(1100,1100) if index < 4 else Vector2i(8 + index, 8)
        var im = Image.create_empty(size.x,size.y,false,Image.FORMAT_RGBA8)
        im.fill(Color(0,0,0,0))
        im.fill_rect(Rect2i(Vector2i(2,2),size-Vector2i(4,4)),Color8(index,0,0,180))
        bundle.sprites[str(index)] = {"size":size, "pivot":Vector2(3,4),
            "scale":18.0, "png":im.save_png_to_buffer()}
    assert(Packer.pack_layers(bundle))
    assert(bundle.sprite_pages.size()==4)
    var pages = []
    for png in bundle.sprite_pages:
        pages.append({"png":png, "cells":{}})
    for key in bundle.sprites:
        var item = bundle.sprites[key]
        pages[item.page].cells["rig/"+key] = {"region":item.region,"pivot":item.pivot,"pixels_per_unit":item.scale}
    var frames = Frames.new()
    assert(frames.load_pack({"format":1,"pages":pages,"assets":[]},true))
    var textures = {}
    for i in 108:
        var item = bundle.sprites[str(i)]
        var cell = frames.cells["rig/"+str(i)]
        if not textures.has(item.page):
            textures[item.page] = [cell.texture,cell.texture.get_image()]
        assert(cell.texture == textures[item.page][0])
        assert(cell.bounds.position == -Vector2(3,4)/18.0)
        var image = textures[item.page][1]
        var crop = image.get_region(Rect2i(cell.region))
        assert(crop.get_size()==item.size)
        assert(crop.get_pixel(2,2).r8==i and crop.get_pixel(1,1).a8==0)
        var start = Vector2i(cell.region.position)
        assert(image.get_pixelv(start-Vector2i(2,2))==Color(0,0,0,0))
        assert(cell.sample_alpha(cell.bounds.position+Vector2(3,3)/18.0)>0.69)
        assert(cell.sample_alpha(cell.bounds.position)==0.0)
    assert(textures.size()==4 and frames.cells.size()==108)
    var page = weakref(frames.cells["rig/0"].texture)
    textures.clear()
    frames = null
    assert(page.get_ref()==null)
    print("PAGE CHECK PASS")
    quit()
"""


def check(project, engine):
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "test_pages.gd"
        script.write_text(CHECK, encoding="utf-8")
        env = dict(os.environ, APPDATA=tmp, LOCALAPPDATA=tmp, HOME=tmp,
                   XDG_DATA_HOME=tmp, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp)
        result = subprocess.run(
            [engine, "--path", project, "--audio-driver", "Dummy", "--script", script,
             "--quit-after", "120"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, timeout=60, check=True)
        print(result.stdout)
        if "ERROR:" in result.stdout or "PAGE CHECK PASS" not in result.stdout:
            raise ValueError("failed page lifecycle test")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Imported stage.py project directory")
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    args = parser.parse_args()
    check(args.project.resolve(), args.engine)
