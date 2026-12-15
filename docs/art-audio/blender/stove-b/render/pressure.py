"""Render 44 fixed-burner and 26 pressure-release samples per direction. Pad above the camera for the vapor tail; keep the palm aligned."""

from pathlib import Path as P
import os, math, json, hashlib, bpy
from mathutils import Vector as V, Matrix as M
from bpy_extras.object_utils import world_to_camera_view as cam
here = P(os.environ['LOOP'])
stock = P(os.environ['STOCK']) / 'objects'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
src = stock / 'Little-Leaf-Simmer.blend'
assert sha(src) == json.loads((P(__file__).resolve().parents[1] / 'manifest.json').read_bytes())['editable_input_sha256'][src.name]
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
o = bpy.data.objects
s = bpy.context.scene
r = s.render
assert s.camera.data.ortho_scale == 96 and r.resolution_x == r.resolution_y == 384 and (r.resolution_percentage == 100) and r.film_transparent and (s.cycles.samples == 12)
r.use_persistent_data = True
r.use_stamp = False
r.use_border = True
r.use_crop_to_border = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
r.image_settings.color_depth = '8'
root = o['Range    /    floor pivot']
pan = o['Kettle   /   formed one-piece skillet'].parent
lid = o['Lid   /   rim and camber'].parent
vapor = o['Vapor   /   at the raised lip, inside the opening']
tip = o['04  /  Grip tip   •   never mirror twice']
gas = o['07  /  Fuel gate   •   cooking only']
initial_shift = s.camera.data.shift_y



def pp(p):
    q = cam(s, s.camera, p)
    return (q.x * 96 - 48, (1.0 - q.y) * 96 - 64 - 96 * (s.camera.data.shift_y - initial_shift))

print('BASIS', root.parent, pan.parent.name, lid.parent, vapor.parent.name, lid.animation_data.action.name, vapor.animation_data.action.name, flush=True)
assert lid.animation_data.action.name.startswith('B ') and vapor.animation_data.action.name.startswith('B ')
assert pan.parent == root and gas.parent == root and (vapor.parent == pan) and (not lid.parent)
groups = {}



def tag(n):
    g = n.split(' /')[0].strip()
    if g in ('Deck', 'Hob', 'Trivet', 'Port', 'Body', 'Vent'):
        return 'body'
    if g == 'Dial':
        return 'dial'
    if g == 'Jet':
        return 'heat'
    if g == 'Kettle' or n.endswith('interior shade'):
        return 'pan'
    if g == 'Handle':
        return 'tool'
    if g == 'Lid':
        return 'lid'
    if g in ('Steam', 'Vapor'):
        return 'steam'
    raise ValueError(n)

for ob in s.objects:
    if ob.type == 'MESH' and (not ob.hide_render):
        groups[ob.name] = tag(ob.name)

assert len(set(groups.values())) == 7



def bank(channel):
    render, hold, crop = {'ports': (('heat',), ('body',), (120, 96, 264, 216)), 'vent': (('lid', 'steam'), ('pan', 'tool'), (96, 0, 288, 192))}[channel]
    for name, key in groups.items():
        ob = o[name]
        ob.hide_render = key not in render and key not in hold
        ob.is_holdout = key in hold
    l, y, rt, b = crop
    s.camera.data.shift_y = initial_shift + 0.16666666666666 if channel == 'vent' else initial_shift
    r.border_min_x = l / 384
    r.border_max_x = rt / 384
    r.border_min_y = (384 - b - 64 * int(channel == 'vent')) / 384
    r.border_max_y = (384 - y) / 384
    return (96, -64, 288, 192) if channel == 'vent' else crop



def step(f):
    s.frame_set(f)
    bpy.context.view_layer.update()



def blast(name):
    out = here / ('padded' if name.startswith('vent') else 'raw') / (name + '.png')
    if not out.exists():
        r.filepath = str(out)
        bpy.ops.render.render(write_still=True)
    assert out.exists()
    return sha(out)
data = {}
unit = math.sqrt(0.75)
for initial, start in ((1, 354), (3, 198)):
    for j in range(26):
        f = start + 3 * j
        step(f)
        assert abs(root.rotation_euler.z + math.pi / 2 * initial) < 1e-05
        t = (337 + 3 * j) / 60
        data[initial, j] = (f, t, lid.location.copy() - pan.matrix_world.translation, lid.rotation_quaternion.copy(), lid.scale.copy(), pan.scale.copy())
step(198)
assert math.dist(pp(V((0, 0, 0))), (0, 0)) < 0.0001
for obj in [root, pan, lid]:
    obj.animation_data_clear()
pan.location = (0, 0, 0)
receipt = {'source': sha(src), 'camera': '96 ortho, 4x, floor 192,256 on 384 square', 'turns': {}, 'image_groups': groups}
for t in (3, 1, 0, 2):
    srcT = 3 if t in (0, 3) else 1
    turn = -math.pi * t / 2
    root.rotation_euler.z = turn
    entry = {'ports': [], 'vent': []}
    receipt['turns'][t] = entry
    rot = M.Rotation(turn + srcT * math.pi / 2, 3, 'Z')
    q = rot.to_quaternion()
    crop = bank('ports')
    for j in range(44):
        f = 485 + 3 * j if j < 5 else 173 + 4 * (j - 5)
        step(f)
        tm = 3 * j / 60 if j < 5 else 4 * (j - 5) / 60
        assert abs(root.rotation_euler.z - turn) < 1e-05
        h = blast(f'ports-{t}-{j:02d}')
        entry['ports'].append({'f': f, 'time': tm, 'crop': crop, 'hash': h})
    print('PORTS', t, len(entry['ports']), flush=True)
    crop = bank('vent')
    for j in range(26):
        f, tm, pos, qt, lsc, psc = data[srcT, j]
        lid.location = rot @ pos
        lid.rotation_quaternion = q @ qt @ q.inverted()
        lid.scale = lsc
        pan.scale = psc
        step(f)
        assert math.dist(pp(pan.matrix_world.translation), (0, 0)) < 0.0001
        p = pp(tip.matrix_world.translation)
        assert math.dist(p, (-16.796 if t < 2 else 16.796, -21.602 if t in (0, 3) else -36.398)) < 0.0001, (t, j, p)
        up = M.Rotation(turn, 3, 'Z') @ V((0, -1, 0))
        a = lid.matrix_world @ (up * 15.25 - V((0, 0, 0.32 / unit)))
        b = lid.matrix_world @ (-up * 15.25 - V((0, 0, 0.32 / unit)))
        gap = (a.z * unit - 31.96, b.z * unit - 31.96)
        h = blast(f'vent-{t}-{j:02d}')
        entry['vent'].append({'f': f, 'time': tm, 'age': tm - 5.616, 'crop': crop, 'hash': h, 'gap': gap, 'tip': list(p)})
    print('VENT', t, len(entry['vent']), flush=True)
    (here / 'padded-source.json').write_text(json.dumps(receipt, indent=1))

print('DONE', flush=True)
