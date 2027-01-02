"""Run in Blender with -- <HD archive> <Retro HD directory> <output.npz>. Never save into the archive."""
import hashlib
import json
from pathlib import Path
import sys
from math import pi, sqrt

import bpy
from mathutils import Matrix, Vector
import numpy as np

HD, RETRO, OUT = map(Path, sys.argv[-3:])
ART = Path("docs/art-audio/blender").resolve()
U = 39 * sqrt(2)
# The approved pan bake includes this solid insert, even though its
# Blender name begins with Steam. Only the sheltered arc is a wisp.
PAN_INSERT = 'Steam   /   warm interior shade'
parts = {}
sources = {}


def opened(path, hidden=False):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    if path.name == 'Little-Leaf-Simmer.blend':
        scene.frame_set(5)
        socket = next(o for o in scene.objects if o.name.startswith('03 '))
        socket.rotation_euler.z = 57*pi/180
        socket.rotation_euler.x = -.045
        socket.location.z -= 1.1
    if hidden:
        for obj in scene.objects:
            obj.hide_set(False)
            obj.hide_viewport = False
    bpy.context.view_layer.update()
    sources[path.name] = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), frame=scene.frame_current)
    return [obj for obj in scene.objects if obj.type in ('MESH','CURVE','FONT','SURFACE')
            and (hidden or not obj.hide_render) and obj.display_type != 'WIRE']


def get(seq, key, size=1, dtype=np.float32):
    data = np.empty(len(seq)*size, dtype=dtype)
    seq.foreach_get(key, data)
    return data.reshape(-1, size) if size > 1 else data


# The source files rely on a Cycles studio and film transform. Use the
# display palette of the approved bakes for the unshaded preview.
PALETTE = {
    'Honey oak':'d5b198', 'Soft maple':'edd6c5', 'Inset oak':'c39477', 'Sage linen':'bfd0c0',
    'Cream stoneware':'e6dccb', 'Pleated linen':'ecdcc5','Antique brass':'d4ac88',
    'Apricot':'f2bca2', 'Saffron':'f0cd98', 'Foliage 0':'83aa90', 'Foliage 1':'8fb69e',
    'Foliage 2':'b7cc9d', 'Foliage 3':'8ab398', 'Celadon':'b2cec1','Ivory enamel':'ecede7',
    'Soft sage':'abc3bb','Brushed jade':'94ada6','Deep jade':'5d766e','Frosted water':'b6cedd',
}


def base(material):
    if not material:
        return (1, 1, 1)
    if material.name in PALETTE:
        srgb = np.array(list(bytes.fromhex(PALETTE[material.name])))/255
        return ((srgb+.055)/1.055)**2.4
    if material.use_nodes:
        for node in material.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                return node.inputs['Base Color'].default_value[:3]
    return material.diffuse_color[:3]


def add(obj, name, matrix=None, pivot=(0,0,0), flip=True):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    mesh.calc_loop_triangles()
    if not mesh.loop_triangles:
        evaluated.to_mesh_clear()
        return
    loops = get(mesh.loop_triangles,'loops',3,np.int32).ravel()
    ids = get(mesh.loops,'vertex_index',1,np.int32)[loops]
    transform = np.array(evaluated.matrix_world if matrix is None else matrix)
    xyz = get(mesh.vertices,'co',3)[ids] @ transform[:3,:3].T + transform[:3,3]
    pos = xyz[:,[0,2,1]] * [1,1,-1 if flip else 1] - pivot
    glaze = mesh.color_attributes.get('Glaze')
    if glaze:
        linear = get(glaze.data,'color',4)[ids if glaze.domain == 'POINT' else loops,:3]
        light = 1
    else:
        palette = np.array([base(slot.material) for slot in evaluated.material_slots] or [(1,1,1)])
        linear = palette[get(mesh.loop_triangles,'material_index',1,np.int32).repeat(3)]
        n = get(mesh.corner_normals,'vector',3)[loops] @ np.linalg.inv(transform[:3,:3])
        n /= np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
        light = (.89 + .11*np.maximum(n[:,2],0) - .03*n[:,0] - .055*n[:,1])[:,None]
    rgb = np.where(linear <= .0031308, 12.92*linear, 1.055*np.maximum(0,linear)**(1/2.4)-.055)
    if name == 'stove' and obj.name.startswith('Deck'):
        rgb[:] = [.905,.906,.88]
    elif name == 'stove' and obj.name.startswith('Body'):
        rgb[:] = [.69,.78,.74] if 'enamel' in obj.active_material.name else [.57,.67,.64]
    elif obj.name == PAN_INSERT:
        # Use the original flat centre of the HD enamel pass for orbit views.
        image = bpy.data.images.load(str(Path('game/assets/furniture/kitchen/t0-pan.png').resolve()))
        image.colorspace_settings.name = 'Non-Color'
        w, h = image.size
        offset = 4*((h//2)*w+w//2)
        color = np.array(image.pixels[offset:offset+3])
        bpy.data.images.remove(image)
        assert color[0] > color[1] > color[2], 'Expected the original warm pan insert'
        rgb[:] = color
        light = 1
    elif name in ('pot','potCap') and not obj.name.startswith('Handle'):
        rgb = .83*rgb+.16
    if name in ('tables','bookcase','lamp','plant','chair'):
        rgb = .91*rgb + .09
    data = np.column_stack((pos,np.clip(rgb*light,0,1),np.ones(len(pos)))).astype('<f4')
    if name == 'cloche':
        # The original lathe joins the plate and cover in one object.
        plate = (ids < 482).reshape(-1,3)
        assert (plate[:,0] == plate[:,1]).all() and (plate[:,0] == plate[:,2]).all()
        parts.setdefault('plate',[]).append(data[plate.ravel()])
        parts.setdefault('lid',[]).append(data[~plate.ravel()])
    else:
        parts.setdefault(name,[]).append(data)
    evaluated.to_mesh_clear()


# Store the original contact planes separately. They sit on the game floor,
# including the moving chair, instead of becoming opaque parts of the mesh.
contacts = {}
def contact(obj, group):
    corners = np.array([tuple(obj.matrix_world @ Vector(p)) for p in obj.bound_box])
    x, y, _ = corners.mean(0)
    w, h, _ = np.ptp(corners, axis=0) / 2
    nodes = obj.active_material.node_tree.nodes
    ramp = next((n.color_ramp for n in nodes if n.type == 'VALTORGB'), None)
    alpha = max(e.color[0] for e in ramp.elements) if ramp else .18
    contacts.setdefault(group, []).append([float(round(v,6)) for v in (x,-y,w,h,alpha)])


for obj in opened(HD/'Aligned/Sink.blend'):
    add(obj,'sink')
for obj in opened(HD/'Aligned/Water.blend'):
    if obj.name.endswith('Lift floor'):
        add(obj,'glassLift',pivot=(0,.376*U,.399*U))
    elif obj.name.endswith(('Dispenser','Drop','Button rim')):
        add(obj,'waterSwitch',pivot=(0,.701*U,.415*U))
    else:
        add(obj,'water')
for obj in opened(ART/'oak/Oak.blend',True):
    group = {'Table':'tables','Back':'chair','Seat':'chair','Lamp':'lamp','Plant':'plant'}.get(obj.get('part'))
    assert group, obj.name
    if 'contact' in obj.name.lower():
        contact(obj,group)
    else:
        add(obj,group)
for obj in opened(ART/'bookcase/Leaf-Bookcase.blend'):
    if 'contact' in obj.name.lower():
        contact(obj,'bookcase')
    else:
        add(obj,'bookcase')
stove_parts = opened(ART/'stove-b/sources/Little-Leaf-Simmer.blend')
assert any(obj.name == PAN_INSERT for obj in stove_parts)
for obj in stove_parts:
    if obj.name.startswith(('Body','Deck','Hob','Trivet','Dial','Vent','Port')):
        add(obj,'stove')
    elif obj.name == PAN_INSERT or obj.name.startswith(('Kettle','Lid','Handle')):
        cap = obj.name.startswith('Lid')
        pivot = obj.parent.matrix_world.translation if cap else (0,0,25/sqrt(.75))
        m = Matrix.Scale(1.1,4) @ Matrix.Translation(-Vector(pivot))
        add(obj,'potCap' if cap else 'pot',m @ obj.matrix_world)
    elif not obj.name.startswith(('Jet ', 'Steam   /   sheltered')):
        raise ValueError(f'Unassigned stove component: {obj.name}')
for obj in opened(HD.parent/'ServiceReview/Dish-T1-B.blend'):
    add(obj,'cloche' if obj.name=='CoveredDish' else 'lid',pivot=(0,-2.32,0))
for obj in opened(HD/'Soft/Glass.blend'):
    group = {'Glass wall':'crystal','Clear water':'liquid','Surface':'surface','Rim.003':'surface'}.get(obj.name.split(' - ')[-1],'tumbler')
    add(obj,group,pivot=(0,{'surface':8.176,'liquid':.901}.get(group,0),0))
# Pour.png includes both stream meshes, the dimple, all three ripples and
# the depth-matted glass. Retain the actual Cycles take at the spout.
pour = opened(HD/'Soft/Pour.blend')
assert sum(o.active_material.name.startswith('Ripple') for o in pour)==3
assert {'Glass - Dimple','Glass - Jet','Glass - Reflected light'} <= {o.name for o in pour}
tray = [o for o in opened(HD/'NativeIso.blend') if o.parent and o.parent.name=='Blink | silver palm tray']
assert {'Satin silver','Bright rolled edge'} <= {o.active_material.name for o in tray}
for obj in tray:
    add(obj,'silver',obj.matrix_local)
for path, group in [(ART/'vinyl/Little-Leaf-Vinyl.blend','record_player'),
                    (RETRO/'MintHD.blend','retro_table'), (RETRO/'CoralHD.blend','retro_chair')]:
    for obj in opened(path):
        if obj.name.lower().startswith(('soft contact','foot contact','warm floor','seat pool')):
            contact(obj,group)
        elif obj.parent and obj.parent.name.startswith('Play '):
            # Keep the two printed leaves on the original animated spindle.
            add(obj,'record_label',obj.matrix_local)
        elif not obj.name.startswith(('Floor 1','Seat 18')):
            add(obj,group)
manifest = {'contacts':contacts,'label':[]}
opened(ART/'vinyl/Little-Leaf-Vinyl.blend')
spindle = next(o for o in bpy.context.scene.objects if o.name.startswith('Play '))
manifest['spindle'] = [spindle.location.x,0,-spindle.location.y]
for frame in range(1,73,2):
    bpy.context.scene.frame_set(frame)
    manifest['label'].append(round(spindle.rotation_euler.z,7))
OUT.with_suffix('.motion.json').write_text(json.dumps(manifest,indent=2),newline='\n')
arrays = {}
for name, buffers in parts.items():
    verts, idx = np.unique(np.concatenate(buffers),axis=0,return_inverse=True)
    if name in ('lamp','tables','plant','chair','bookcase','record_player','record_label','retro_table','retro_chair'):
        verts[:,:3] *= U
    print(name,len(verts),verts[:,:3].min(0).round(2),verts[:,:3].max(0).round(2),verts[:,3:6].mean(0).round(2))
    arrays[name] = verts
    arrays[name+'_idx'] = idx.astype('<i4')
np.savez(OUT,**arrays)
OUT.with_suffix('.json').write_text(json.dumps(sources,indent=2))
