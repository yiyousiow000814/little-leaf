"""Run blender -b --factory-startup -P tools/build/bake_storefront.py from the repository root."""
from math import atan2, cos, pi, sin, radians
from pathlib import Path
from random import Random
import bpy
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError("Bake in a dedicated background process.")
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 16
s.cycles.use_denoising = False
s.render.film_transparent = True
s.render.resolution_x, s.render.resolution_y = 1440, 960
s.render.resolution_percentage = 100
s.view_settings.view_transform = 'Standard'
s.world = bpy.data.worlds.new('Morning')
s.world.color = (.56, .64, .75)
s.render.image_settings.file_format = 'WEBP'
s.render.image_settings.quality = 95
bpy.ops.object.camera_add(location=(0, -24, 3.2+24*.22))
cam = s.camera = bpy.context.object
cam.rotation_euler = (atan2(1,.22),0,0)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 14.4
bpy.ops.object.light_add(type='SUN', location=(-5,-7,10))
sun = bpy.context.object
sun.rotation_euler = (-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy, sun.data.angle, sun.data.color = 2.65, radians(16), (1,.855,.65)
rng = Random(36)
materials = {}
meshes = {}

def add(kind, xyz, dim, color, bevel=0, rot=0):
    key = (kind, tuple(dim), color, bevel)
    if key in meshes:
        ob = meshes[key].copy()
        s.collection.objects.link(ob)
    else:
        if kind == 'box':
            bpy.ops.mesh.primitive_cube_add(size=1)
        elif kind == 'pot':
            bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.37,radius2=.5,depth=1)
        else:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.5)
        ob = bpy.context.object
        ob.scale = dim
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        if bevel:
            edge = ob.modifiers.new("Rolled edge",'BEVEL')
            edge.width, edge.segments = bevel, 3
            edge.harden_normals = True
            ob.modifiers.new("Normals",'WEIGHTED_NORMAL')
        if color not in materials:
            mat = bpy.data.materials.new(color)
            mat.diffuse_color = tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1,)
            mat.roughness = .82
            materials[color] = mat
        ob.data.materials.append(materials[color])
        meshes[key] = ob
    ob.location = xyz
    ob.rotation_euler = (rot,0,0)
    return ob

def box(x,y,z,w,d,h,c,b=.025,r=0):
    return add('box',(x,y,z),(w,d,h),c,b,r)

def orb(x,y,z,w,d,h,c):
    return add('orb',(x,y,z),(w,d,h),c)

oak, trim, dark = 'ac7042','ffde9c','633c2b'
cream, green, pine = 'ffefca','6c9974','264c42'
gold, brick = 'edb457','bb5835'
box(0,2.1,2.18,10.4,4.2,4.35,cream,.09)
box(0,2,.075,10.86,4.9,.21,'bc966b',.08)
for i in range(2):
    for j in range(22):
        box((j-10.5)*.5,-.07,.24+i*.21,.49,.21,.195,rng.choice(['b58159','d29b70','c39068']))
box(0,-.1,.56,10.48,.33,.11,trim)
for x in [-5.02,-1.33,1.33,5.02]:
    box(x,-.105,2.1,.26,.31,4.18,oak)
    box(x,-.16,.38,.40,.4,.68,pine)
    box(x,-.16,.76,.4,.4,.11,trim)
box(0,-.14,3.91,10.7,.4,.38,dark)
box(0,-.22,3.76,10.61,.34,.12,trim)
# A stepped overlapping roof and copper chimney cap.
slope = atan2(1.72,2.93)
box(0,.79,5.10,11.15,3.48,.22,dark,.055,slope)
for row in range(8):
    y = 2.08-row*.386
    for i in range(24):
        box((i-11.5)*.466,y,4.82+y*.586-row*.006,.463,.555,.13,
            rng.choice(['b95739','c1603d','c76642','c9613a','d16c47']),.06,slope+.12)
box(0,2.31,6.22,11.38,.4,.32,brick,.13)
box(0,-.72,4.23,11.38,.28,.23,oak,.06)
box(0,-.77,4.13,11.24,.27,.07,trim)
for side in (-1,1):
    box(5.55*side,.8,5.31,.19,3.59,.22,brick,.08,slope)
box(3.89,1.48,6.26,.86,.87,1.54,'b97652',.06)
for i in range(6):
    box(3.89,1.47,5.74+i*.22,.90,.90,.046,'e3ac7d')
box(3.89,1.47,6.98,1.09,1.08,.22,dark,.06)
box(3.89,1.47,7.13,1.02,1,.12,brick)
# Oak door, brass knob and six glazed panes.
box(0,-.22,1.78,2.2,.4,3.46,dark,.09)
box(0,-.45,1.77,1.94,.13,3.24,oak,.055)
for side in (-1,1):
    box(side*.435,-.53,.72,.73,.09,.76,dark)
    box(side*.435,-.575,.73,.63,.08,.64,'c48145')
    for row in range(3):
        box(side*.414,-.535,1.56+row*.64,.74,.06,.56,['886044','b97e46','ffcf77'][row])
box(.76,-.58,1.27,.15,.07,.45,dark)
orb(.76,-.69,1.29,.19,.2,.19,gold)
box(0,-.81,.095,2.68,1.1,.21,'c19161',.06)
box(0,-.66,.225,2.4,.78,.14,'efd09a',.045)
for side in (-1,1):
    x = 3.12*side
    box(x,-.125,1.97,3.02,.25,2.57,dark,.06)
    box(x,-.266,1.98,2.83,.1,2.37,trim)
    for col in [-1,0,1]:
        for row in range(3):
            box(x+col*.9,-.323,1.25+row*.73,.83,.09,.66,['ad7348','ffc16b','ffdf88'][row])
    for dx in (-1.36,1.36,-.45,.45):
        box(x+dx,-.39,2,.085,.11,2.26,oak)
    box(x,-.38,.88,3.18,.42,.15,oak)
    for i in range(11):
        dx = (i-5)*.302
        shade = green if i%2==0 else cream
        box(x+dx,-.64,3.19,.303,1.35,.10,shade,.032,.43)
        box(x+dx,-1.244,2.81,.302,.093,.30,shade,.045)
        orb(x+dx,-1.244,2.69,.302,.094,.23,shade)
    # Lamp brackets flank the door, above the planters.
    lx = side*1.32
    box(lx,-.48,2.84,.1,.72,.09,dark)
    box(lx,-.82,2.48,.28,.28,.48,'ffdc72',.065)
    for z in (2.21,2.76):
        box(lx,-.82,z,.4,.41,.11,pine)
    for dx in (-.14,.14):
        box(lx+dx,-.96,2.47,.03,.04,.49,dark)
    # Flower boxes with mixed foliage and little daisies.
    box(x,-.615,.83,2.84,.46,.39,'865338',.05)
    box(x,-.625,.98,2.93,.52,.12,oak)
    for i in range(21):
        dx = rng.uniform(-1.32,1.32)
        orb(x+dx,-.65,1.09,.45,.37,rng.uniform(.33,.64),rng.choice(['59743e','789947','97af58']))
    for i in range(12):
        orb(x+rng.uniform(-1.29,1.29),-.86,rng.uniform(1.11,1.34),.15,.13,.16,rng.choice(['fff4d1','f99354','f3c239']))
    for px,py,h in [(5.06,-.85,1.99),(5.68,-.33,1.16),(1.65,-.87,.92)]:
        px *= side
        add('pot',(px,py,.34),(.81,.81,.64),'b7613e',.04)
        box_width = .85
        add('pot',(px,py,.62),(box_width,box_width,.15),'df8954',.025)
        box(px,py,1,.085,.085,1.23,dark)
        for i in range(11):
            orb(px+rng.uniform(-.29,.29),py+rng.uniform(-.22,.22),h+rng.uniform(-.29,.29),.79,.79,.93,rng.choice(['6f964d','91ab55','4d7e4d']))
# Raised, double-rimmed blank sign. Type and leaf are drawn by Godot.
for y,w,h,c,b in [(-.91,7.52,1.68,dark,.16),(-1.08,7.38,1.55,gold,.135),(-1.22,7.18,1.39,pine,.115)]:
    box(0,y,4.44,w,.32,h,c,b)
for side in (-1,1):
    for dz in (-.48,.48):
        orb(3.38*side,-1.398,4.44+dz,.105,.07,.105,gold)
s.render.filepath = str(Path(__file__).resolve().parents[2]/'game/assets/exterior/leaf_house.webp')
bpy.ops.render.render(write_still=True)
