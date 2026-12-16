# Rebuilding the title leaf

Run from the checkout root with Blender, Python, Pillow and NumPy installed.
Use an empty temporary directory for the transparent Cycles frames. The
source texture is the approved in-game wordmark. The bake includes no
restaurant or user data. Inspect the mask if the wordmark changes.

```sh
root="$PWD"
source_dir="$root/tools/art/entry_leaf"
work="$(mktemp -d)"
cd "$work"
mkdir fix
cp "$root/game/assets/branding/little_leaf_approved_v3.png" logo.png
python3 "$source_dir/mask.py"
blender --background --factory-startup --python-exit-code 1 --python "$source_dir/flight.py"
python3 "$source_dir/pack.py"
cp atlas.json "$root/platform/web/leaf/"
cp leaf.webp "$root/platform/web/leaf/leaf.bin"
```

The first tile holds the resting pose. Tiles 1 through 379 sample frames
45 through 423 inclusive at 60 Hz. Each 116 px cell has a 2 px transparent
gutter around the 112 px viewport. Positions use a 1360 by 880 reference
space. The runtime maps the last part of the path to the live button.
