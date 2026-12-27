"""Blender 4.5 offline adapter for the project's signed Stove B recipe.
Keep solid parts and gas jets in 3D, bake only the translucent wisps.
Run from checkout root with -- <target.bin>. Never save either source file.
"""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import tempfile

import bpy
from mathutils import Matrix, Vector

root = Path('docs/art-audio/blender/stove-b').resolve()
dest = Path(sys.argv[-1]).resolve()
recipe = root/'render/stove_detail.py'
assert hashlib.sha256(recipe.read_bytes().replace(b'\r\n',b'\n')).hexdigest() == 'af8145df6c6e7dc30c4b15de432a9b2898e36fbddf84dd1b0459fbb83f4cd580'
manifest = json.loads((root/'manifest.json').read_text())
for name in ('Little-Leaf-Simmer.blend','Covered-Rim.blend'):
    src = root/'sources'/name
    assert hashlib.sha256(src.read_bytes()).hexdigest()==manifest['editable_input_sha256'][name]
bpy.ops.wm.open_mainfile(filepath=str(root/'sources/Little-Leaf-Simmer.blend'),load_ui=False,use_scripts=False)
scene = bpy.context.scene
scene.cycles.device='CPU'
B = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
Z = Vector((0,0,25/math.sqrt(.75)))
frames = {'vent':[], 'end':[], 'gas':[]}


def flatten(m):
    return [round(v,6) for col in (B @ m @ B.inverted()).col for v in col[:3]]


def vessel(m):
    # Mesh origin of the lid is its own under-rim pivot.
    return flatten(Matrix.Translation(-Z) @ m @ Matrix.Scale(1/1.1,4))


def jets():
    bpy.context.view_layer.update()
    return [flatten(o.matrix_world) for o in ns['tips']]


def capture(key,*args):
    if key.startswith('gas'):
        frames['gas'].append(jets())
    elif key.startswith('end0-'):
        bpy.context.view_layer.update()
        frames['end'].append([flatten(Matrix.Translation(ns['pot'].location+.1*Z)),
                              vessel(ns['lid'].matrix_world),jets()])
        if len(frames['end'])>16:
            bake(key,(-44,-80,88,72),4,('Rim release',))


# Reuse the checked-in animation keys, gas material/geometry and flicker
# exactly. Capture transforms in place of writing the 2D detail pack.
ns = {}
source = recipe.read_text()
setup, rest = source.split('# Preserve the authored 60 Hz transforms',1)
setup += '\n'
# Setup changes scene output parameters only. Keep renders in a temporary directory.
with tempfile.TemporaryDirectory() as tmp:
    exec(compile(setup,str(recipe),'exec'),ns)
    ns['temp']=Path(tmp)
    bake=ns['render_pass']
    ns['render_pass']=capture
    # pressure.py takes 26 samples of the front-facing B action at 20 Hz.
    pan=ns['pot']
    lid=ns['lid']
    rot=Matrix.Rotation(3*math.pi/2,3,'Z')
    q=rot.to_quaternion()
    for k in range(26):
        scene.frame_set(198+3*k)
        pos=rot @ (lid.location-pan.matrix_world.translation)
        basis=(q @ lid.rotation_quaternion @ q.inverted()).to_matrix().to_4x4()
        frames['vent'].append(flatten(Matrix.Translation((pos-Z)*1.1) @ basis))
    # Skip the already-shipped split dish wisps and all other stove rotations.
    before, after = rest.split('\nbake_wisps()\n')
    exec(compile(before.split('\n',1)[1],str(recipe),'exec'),ns)
    exec(compile(after.split('out.write_bytes')[0].replace('for turn in range(4):','for turn in range(1):'),str(recipe),'exec'),ns)
    for obj in (ns['base'],pan):
        obj.animation_data_clear()
        obj.rotation_euler.z=0
    pan.location=(0,0,0)
    pan.scale=(1,1,1)
    for k in range(26):
        scene.frame_set(198+3*k)
        bake('vent'+str(k),(-24,-80,48,64),4,('Steam   /   sheltered',))
    mesh=ns['jet']
    mesh.calc_loop_triangles()
    frames['vertices']=[list(B.to_3x3() @ v.co) for v in mesh.vertices]
    frames['colors']=[list(c.color) for c in mesh.color_attributes['Gas'].data]
    frames['indices']=[v for tri in mesh.loop_triangles for v in tri.vertices]
    assert len(frames['gas'])==43 and len(frames['end'])==24 and len(ns['layers'])==34
    assert all(len(x)==24 for x in frames['gas'])
    data=json.dumps(frames,separators=(',',':')).encode()
    dest.write_bytes(struct.pack('<I',len(data))+data+b''.join(ns['layers']))
    print('SIMMER',dest,dest.stat().st_size)
