"""Render the separate fixed body, controls, burner, pan, handle and lid. Rear handles use the pan as a depth mask."""

import bpy, sys, math, json, hashlib, pathlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
Path = pathlib.Path
O = bpy.data.objects
sc = bpy.context.scene
r = sc.render
src = Path(bpy.data.filepath)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(src) == json.loads((Path(__file__).resolve().parents[1] / 'manifest.json').read_bytes())['editable_input_sha256'][src.name]
assert r.resolution_x == r.resolution_y == 384 and r.film_transparent and (r.image_settings.color_mode == 'RGBA') and (r.image_settings.color_depth == '8')
assert sc.camera.data.type == 'ORTHO' and sc.camera.data.ortho_scale == 96 and (not bpy.data.libraries) and (not bpy.data.texts)
opts = sys.argv[sys.argv.index('--') + 1:]
dest = Path(opts[0]).resolve()
assert not dest.is_dir() or not any(dest.iterdir()), 'Use a fresh, empty output directory'
dest.mkdir(parents=True, exist_ok=True)
r.use_persistent_data = True
group = {}



def channel(n):
    name = n.split(' /')[0].strip()
    if name in ('Deck', 'Hob', 'Trivet', 'Port', 'Body', 'Vent'):
        return 'body'
    if name == 'Dial':
        return 'control'
    if name == 'Kettle' or n.endswith('interior shade'):
        return 'pan'
    if name == 'Handle':
        return 'tool'
    if name == 'Lid':
        return 'lid'
    if name == 'Steam' or name == 'Vapor':
        return 'steam'
    if name == 'Jet':
        return 'heat'
    raise AssertionError(n)

for ob in sc.objects:
    if ob.type == 'MESH' and (not ob.hide_render):
        group.setdefault(channel(ob.name), []).append(ob.name)

assert len(group) == 7, group
data = {'authoringSource': src.name, 'sourceSHA256': sha(src), 'tool': bpy.app.version_string, 'device': sc.cycles.device, 'engine': r.engine, 'samples': sc.cycles.samples, 'group': group, 'refFrame': {}, 'passes': []}
slot = {'body': (-43, -49, 86, 69), 'control': (-28, -30, 56, 40), 'pan': (-29, -46, 58, 40), 'tool': (-29, -46, 58, 40), 'lid': (-21, -49, 42, 30), 'heat': (-18, -34, 36, 22), 'steam': (-25, -64, 50, 44)}



def p(v):
    q = world_to_camera_view(sc, sc.camera, Vector(v))
    return [round(q.x * 96 - 48, 6), round((1 - q.y) * 96 - 64, 6)]



def local(name):
    return p(O[name].matrix_world.translation)
pot = O['Kettle   /   formed one-piece skillet'].parent
lid = O['Lid   /   rim and camber'].parent
gas = O['07  /  Fuel gate   •   cooking only']
vapor = O['Vapor   /   at the raised lip, inside the opening']
tip = O['04  /  Grip tip   •   never mirror twice']



def pose(t, f):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    dx = local(pot.name)
    arm = [-16.796, -16.796, 16.796, 16.796][t]
    rise = -21.602 if t in [0, 3] else -36.398
    grip = p(tip.matrix_world.translation)
    assert math.dist(grip, (arm + dx[0], rise + dx[1])) < 0.0001, (t, grip, dx)
    assert math.dist(p((0, 0, 0)), (0, 0)) < 0.0001
    assert abs(sc.objects['Range    /    floor pivot'].rotation_euler.z + t * math.pi / 2) < 1e-05
    Z = math.sqrt(0.75)

    def h(o):
        return round(o.matrix_world.translation.z * Z, 6)
    return {'facing': t, 'floor': p((0, 0, 0)), 'pan': dx, 'palm': grip, 'mouth': local('02  /  Mouth and steam origin'), 'lid': local(lid.name), 'lidPivotH': h(lid), 'steam': local(vapor.name), 'steamH': h(vapor), 'fire': local(gas.name), 'movingEmitterInside': bool(vapor.scale.z > 0.5)}



def cut(t, f, k, mask=()):
    assert k not in mask
    sc.frame_set(f)
    bpy.context.view_layer.update()
    for key, ns in group.items():
        for n in ns:
            o = O[n]
            o.hide_render = key != k and key not in mask
            o.is_holdout = key in mask
    sc.frame_set(f)
    path = dest / f'T{t}-{f:03d}-{k}.png'
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    assert path.is_file()
    print('LAYER', *path.stem.split('-'), flush=True)
    data['passes'].append({'view': t, 'frame': f, 'channel': k, 'matte': list(mask), 'region': slot[k], 'file': path.name})

for t in range(4):
    f = t + 5
    data['refFrame'][f] = pose(t, f)
    cut(t, f, 'body')
    if t in (0, 3):
        cut(t, f, 'control', ('body',))
    cut(t, f, 'heat', ('body',))
    cut(t, f, 'pan')
    cut(t, f, 'tool', ('pan',) if t in (0, 3) else ())
    cut(t, f, 'lid', ('pan',))
(dest / 'observed.json').write_text(json.dumps(data, indent=2))
