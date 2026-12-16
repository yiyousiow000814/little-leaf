"""Exercise exporter shelf packing, region sampling and page retirement outside the game."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

CHECK = """extends SceneTree
const Cafe = preload("res://scripts/rendering/asset_cafe.gd")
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
    var cafe = Cafe.new()
    cafe.sprite_bytes = bundle.sprites
    cafe.sprite_pages = bundle.sprite_pages
    var first = cafe._sprite("0")
    var second = weakref(cafe._sprite("1")[0].atlas)
    assert(cafe._sprite("0")[0] == first[0])
    for i in range(2,108):
        var row = cafe._sprite(str(i))
        assert(row[1].position == -Vector2(3,4)/18.0)
        assert(row[2] == first[2] and row[0].filter_clip)
        var crop = row[0].get_image()
        assert(crop.get_size()==bundle.sprites[str(i)].size)
        assert(crop.get_pixel(2,2).r8==i and crop.get_pixel(1,1).a8==0)
        var start = Vector2i(row[0].region.position)
        assert(row[0].atlas.get_image().get_pixelv(start-Vector2i(2,2))==Color(0,0,0,0))
    assert(cafe.warm_pages.size()==2)
    assert(second.get_ref()==null)
    assert(cafe._sprite("0")[0].atlas == first[0].atlas)
    var picker = Cafe.SpritePicker.new()
    assert(picker._texture_alpha(first[0],Vector2(3,3),{})>0.69)
    assert(picker._texture_alpha(first[0],Vector2.ZERO,{})==0.0)
    assert(cafe._sprite("1")[0].get_image().get_pixel(2,2).r8==1)
    assert(cafe._sprite("unknown").is_empty())
    cafe.free()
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
