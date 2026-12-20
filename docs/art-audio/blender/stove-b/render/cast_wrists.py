"""Rebuild just rabbit and bear wrists in Blender 4.5.

Run from repo root with blender -b -t 4 -P this_script.py -- rabbit|bear [optional.blend].
Keep the GLB's original rig, expression targets, palette and non-arm buffers.
"""
import bpy
import json
import struct
import sys
from math import cos, sin, tau
from mathutils import Vector
from pathlib import Path

args = sys.argv[sys.argv.index('--')+1:]
species = args[0]
assert species in ('rabbit', 'bear')
source = Path(f'game/assets/furniture/kitchen/crew/{species}.glb.bin').resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic='BLENDER')
rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')

# Distance along the forearm from the palm joint, radius, paw weight.
# Tuck the first ring inside the arm. Carry the forearm normal through
# the blend rather than exposing the back of a sphere at the wrist.
profile = [(-4.9, 2.28, 0), (-3.85, 2.73, 0), (-2.8, 2.81, .10),
           (-1.6, 3.08, .42), (-.35, 3.29, .85), (.8, 3.21, 1),
           (1.92, 2.76, 1), (2.78, 1.92, 1), (3.25, .93, 1)]
segments = 14


def mitten(side):
    name = 'Paw.' + side
    fore = 'Fore.' + side
    obj = bpy.data.objects[name]
    origin = rig.data.bones[name].head_local
    axis = (origin - rig.data.bones[fore].head_local).normalized()
    across = axis.cross(Vector((0, 1, 0))).normalized()
    depth = axis.cross(across)
    points, faces, weights = [], [], []
    for ring, (height, radius, weight) in enumerate(profile):
        for j in range(segments):
            a = tau*j/segments
            points.append(origin + height*axis + radius*(cos(a)*across + sin(a)*depth))
            weights.append(weight)
            if ring:
                i = ring*segments+j
                nxt = ring*segments+(j+1)%segments
                faces.append((i-segments, nxt-segments, nxt, i))
    for start, height, weight in [(0, -5.25, 0), (len(points)-segments, 3.4, 1)]:
        pole = len(points)
        points.append(origin + height*axis)
        weights.append(weight)
        for j in range(segments):
            tri = (start+j, start+(j+1)%segments, pole)
            faces.append(tri if start else tri[::-1])
    mesh = bpy.data.meshes.new(name + ' rounded wrist')
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(obj.data.materials[0])
    mesh.polygons.foreach_set('use_smooth', [True]*len(faces))
    uv = mesh.uv_layers.new()
    for loop in uv.data:
        loop.uv = obj.data.uv_layers.active.data[0].uv
    obj.data = mesh
    for bone in (fore, name):
        group = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
        for i, w in enumerate(weights):
            group.add([i], w if bone == name else 1-w, 'REPLACE')
    mesh.update()
    mesh.calc_loop_triangles()
    normals = []
    for vertex in mesh.vertices:
        offset = vertex.co-origin
        normal = vertex.normal
        # The buried cap must not light the wrist like a separate ball.
        if offset.dot(axis) < -2.5 and offset.cross(axis).length > 1:
            normal = (offset - offset.dot(axis)*axis - .035*axis).normalized()
        normals.append(normal)
    mesh.normals_split_custom_set_from_vertices(normals)
    return mesh, weights, normals


# The other meshes have shape keys and custom split normals. Patch only
# the paw accessors, avoiding a round trip through Blender's rig exporter.
data = source.read_bytes()
length = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20+length])
binary = data[28+length:]
bones = [doc['nodes'][n]['name'] for n in doc['skins'][0]['joints']]
changed = {}


def replace(index, fmt, rows):
    accessor = doc['accessors'][index]
    assert accessor.get('byteOffset', 0) == 0
    changed[accessor['bufferView']] = b''.join(struct.pack('<'+fmt, *r) for r in rows)
    accessor['count'] = len(rows)
    if 'min' in accessor:
        accessor['min'] = list(map(min, zip(*rows)))
        accessor['max'] = list(map(max, zip(*rows)))


def gltf(v):
    return (v.x, v.z, -v.y)


def rebuild_paw(side):
    mesh, weights, normals = mitten(side)
    name = 'Paw.' + side
    part = next(m for m in doc['meshes'] if m['name'] == name)['primitives'][0]
    attrs = part['attributes']
    joints = (bones.index(name), bones.index('Fore.'+side), 0, 0)
    u, v = mesh.uv_layers.active.data[0].uv
    replace(attrs['POSITION'], '3f', [gltf(p.co) for p in mesh.vertices])
    replace(attrs['NORMAL'], '3f', [gltf(n) for n in normals])
    replace(attrs['TEXCOORD_0'], '2f', [(u, 1-v)]*len(weights))
    replace(attrs['JOINTS_0'], '4B', [joints]*len(weights))
    replace(attrs['WEIGHTS_0'], '4f', [(w, 1-w, 0, 0) for w in weights])
    replace(part['indices'], 'H', [(i,) for t in mesh.loop_triangles for i in t.vertices])

# Match the arm's last normals to the palm. The cap is hidden, but its
# previous downward normals affected the entire last segment of the arm.
def match_wrist(name):
    part = next(m for m in doc['meshes'] if m['name'] == name)['primitives'][0]

    def values(key, fmt):
        a = doc['accessors'][part['attributes'][key]]
        v = doc['bufferViews'][a['bufferView']]
        return list(struct.iter_unpack('<'+fmt, binary[v['byteOffset']:v['byteOffset']+v['byteLength']]))

    normals = values('NORMAL', '3f')
    positions = values('POSITION', '3f')
    adjusted = {}
    for i, (indices, weights) in enumerate(zip(values('JOINTS_0', '4B'), values('WEIGHTS_0', '4f'))):
        bone = bones[indices[0]]
        if not bone.startswith(('Fore.', 'Paw.')) or weights[0] < .999:
            continue
        fore = rig.data.bones['Fore.'+bone[-1]]
        axis = (fore.tail_local - fore.head_local).normalized()
        x, y, z = positions[i]
        offset = Vector((x, -z, y)) - fore.tail_local
        height = offset.dot(axis)
        radial = offset - height*axis
        normal = (radial.normalized() - .035*axis).normalized()
        if bone.startswith('Paw.'):
            # The bear already has a rounded paw in the arm mesh. Blend
            # its proximal normals without touching any morph indices.
            if height >= .25 or radial.length < 1:
                continue
            t = max(0, (height+1.35)/1.60)
            normal = normal.lerp(offset.normalized(), t*t*(3-2*t)).normalized()
        normals[i] = gltf(normal)
        adjusted[tuple(round(q, 4) for q in (x, -z, y))] = normal
    arm = bpy.data.objects[name].data
    arm.normals_split_custom_set([adjusted.get(tuple(round(q, 4) for q in arm.vertices[loop.vertex_index].co), n.vector.copy())
                                  for loop, n in zip(arm.loops, arm.corner_normals)])
    replace(part['attributes']['NORMAL'], '3f', normals)


if species == 'rabbit':
    for side in ('R', 'L'):
        rebuild_paw(side)
match_wrist('Uniform')
if species == 'bear':
    match_wrist('ForeLayer')

out = bytearray()
for i, view in enumerate(doc['bufferViews']):
    start = view.get('byteOffset', 0)
    block = changed.get(i, binary[start:start+view['byteLength']])
    view.update(byteOffset=len(out), byteLength=len(block))
    out.extend(block)
    out.extend(bytes(-len(out) % 4))
doc['buffers'][0]['byteLength'] = len(out)
meta = json.dumps(doc, separators=(',', ':')).encode()
meta += b' ' * (-len(meta) % 4)
source.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28+len(meta)+len(out),
                               len(meta), b'JSON') + meta + struct.pack('<I4s', len(out), b'BIN\0') + out)
if len(args) > 1:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
