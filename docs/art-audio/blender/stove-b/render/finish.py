"""Use the actual contact anchors for the final 24 ticks. Transfer the single rim arc into the hot layer before the station handoff."""

from pathlib import Path as P
import bpy, math, os, hashlib, json
from mathutils import Matrix as M, Vector as V
from bpy_extras.object_utils import world_to_camera_view as cam
tgt = P(os.environ['HEAT'])
S = tgt / 'objects/Little-Leaf-Simmer.blend'
VAP = tgt / 'objects/Covered-Rim.blend'
ref = json.loads((tgt / 'objects/rim.json').read_bytes())
reg = json.loads((P(__file__).resolve().parent.parent / 'layout/grips.json').read_bytes())
D = tgt / 'tops'
O = lambda n: bpy.data.objects[n]
basis = {0: 3, 1: 1, 2: 1, 3: 3}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(S) == ref['source'] and sha(VAP) == ref['subject']



def src(t):
    return basis[t]



def theta(t):
    return -math.pi / 2 if t in (0, 2) else 0.0



def z(t):
    return M.Rotation(theta(t), 3, 'Z')



def f0(t):
    return 644 if src(t) == 1 else 552



def pp(s, p):
    v = cam(s, s.camera, p)
    w = s.render.resolution_x / 4
    h = s.render.resolution_y / 4
    return [v.x * w - w * 0.5, (1.0 - v.y) * h - (h - 32)]



def openb(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    assert not bpy.data.libraries and (not bpy.data.texts) and (s.render.fps == 60) and (s.camera.data.type == 'ORTHO') and (s.camera.data.ortho_scale == s.render.resolution_x / 4)
    assert math.dist(pp(s, V((0, 0, 0))), (0, 0)) < 0.0001
    s.render.use_persistent_data = True
    s.render.use_stamp = False
    return s



def kettle(s, t, k, live):
    s.frame_set(f0(t) + k)
    bpy.context.view_layer.update()
    obj = bpy.data.objects
    root = obj['Range    /    floor pivot']
    tip = obj['04  /  Grip tip   •   never mirror twice']
    pan = obj['Kettle   /   formed one-piece skillet'].parent
    lid = obj['Lid   /   rim and camber'].parent
    assert abs(root.rotation_euler.z + src(t) * math.pi / 2) < 1e-05
    old = pan.matrix_world.translation.copy()
    if t != src(t):
        rot = z(t)
        q0 = rot.to_quaternion()
        pivot = lid.location.copy()
        root.rotation_euler.z = -math.pi / 2 * t
        pan.location = rot.inverted() @ pan.location
        lid.location = old + rot @ (pivot - old)
        lid.rotation_quaternion = q0 @ lid.rotation_quaternion @ q0.inverted()
        bpy.context.view_layer.update()
    assert (pan.matrix_world.translation - old).length < 1e-05
    if k < 24:
        assert math.dist(pp(s, tip.matrix_world.translation), live['grip']) < 0.0001, (t, k, pp(s, tip.matrix_world.translation), live['grip'])
        assert math.dist(pp(s, pan.matrix_world.translation), live['origin']) < 0.0001
        assert pan.scale.z > 0.9 and lid.scale.z > 0.9
    else:
        assert pan.scale.z == 0 and lid.scale.z == 0
    assert abs(obj['07  /  Fuel gate   •   cooking only'].scale.z - int(k < 24)) < 0.0001
    return (old, tip.matrix_world.translation.copy(), pan, lid)



def layer(t, k, n):
    return D / f'{n}-{t}-{k:02d}.png'



def write_layer(s, path):
    assert s.render.film_transparent and s.render.resolution_percentage == 100
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.render.image_settings.color_depth = '8'
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print('OK', path.name, flush=True)



def copykey(o, name, f):
    assert o.animation_data and o.animation_data.action, (o.name, name)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path != name:
            continue
        val = getattr(o, name)[fc.array_index]
        kp = next((kp for kp in fc.keyframe_points if abs(kp.co.x - f) < 0.0001), None)
        if kp is not None:
            kp.co.y = val
        else:
            kp = fc.keyframe_points.insert(f, val)
            kp.interpolation = 'CONSTANT'
        fc.update()



def capture(s, t, k):
    row = reg[str(t)]['rows'][str(k)]
    old, tip, pan, lid = kettle(s, t, k, row)
    root = O('Range    /    floor pivot')
    f = f0(t) + k
    for ob, key in ((root, 'rotation_euler'), (pan, 'location'), (lid, 'location'), (lid, 'rotation_quaternion')):
        copykey(ob, key, f)
    s.frame_set(f)
    bpy.context.view_layer.update()
    assert (pan.matrix_world.translation - old).length < 0.0001
    if k < 24:
        got = O('04  /  Grip tip   •   never mirror twice').matrix_world.translation.copy()
        assert (got - tip).length < 0.0001, (t, k, got, tip)
    return old



def getpuff():
    s = openb(VAP)
    o = next((z for z in s.objects if z.type == 'MESH'))
    soft = [a.vector[:] for a in o.data.attributes['SoftMap'].data]
    pts = {}
    for t in T:
        for k in clip:
            if not 16 <= k < 24:
                continue
            f = (1 if src(t) == 1 else 17) + k - 16
            s.frame_set(f)
            bpy.context.view_layer.update()
            r = ref['legs'][str(f)]
            assert (o.matrix_world.translation - V(r['anchorXYZ'])).length < 1e-05
            pts[t, k] = ([v.co[:] for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices], r)
    return (soft, pts)



def pots():
    soft, pts = getpuff()
    s = openb(S)
    for t in T:
        for k in clip:
            if not 16 <= k < 24:
                capture(s, t, k)
                render(s, layer(t, k, 'stove'))
    o = O(ref['object'])
    o.parent = None
    o.matrix_world = M.Identity(4)
    o.animation_data_clear()
    o.shape_key_clear()
    mat = o.data.materials[0]
    mat.node_tree.animation_data_clear()
    for a, val in zip(o.data.attributes['SoftMap'].data, soft):
        a.vector = val
    for (t, k), (verts, r) in pts.items():
        old = capture(s, t, k)
        o.location = r['anchorXYZ']
        assert math.dist(old[:2], o.location[:2]) < 0.0001
        for a, val in zip(o.data.vertices, verts):
            a.co = val
        o.data.update()
        mat.node_tree.nodes['Heat and movement gate'].outputs[0].default_value = r['gate']
        mat.node_tree.nodes['Seconds from release'].outputs[0].default_value = r['age']
        bpy.context.view_layer.update()
        render(s, layer(t, k, 'stove'))



def render(s, path):
    controls = 0
    body = 0
    for ob in s.objects:
        if ob.type != 'MESH':
            continue
        group = ob.name.split(' /')[0].strip()
        if group == 'Dial':
            ob.hide_render = True
            controls += 1
        elif group in ('Deck', 'Hob', 'Trivet', 'Port', 'Body', 'Vent'):
            ob.is_holdout = True
            body += 1
    assert controls == 3 and body > 10
    write_layer(s, path)
clip = range(24)
for t in (3, 0, 1, 2):
    T = [t]
    pots()
