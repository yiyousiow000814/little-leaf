"""Blender 4.3 --background --factory-startup --python tools/build/bake_opening_leaf.py"""
from pathlib import Path
from math import sin, pi, radians
import bpy
import sys
close = "--close" in sys.argv
from mathutils import Matrix

if not bpy.app.background:
    raise RuntimeError("Run the bake in a dedicated background Blender process.")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 2048 if close else 768
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("Skylight")
scene.world.color = (.47, .54, .58)
bpy.ops.object.camera_add(location=(0, 0, 10))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 2.0 if close else 12.0
bpy.ops.object.light_add(type="SUN", location=(-4, 8, 16))
sun = bpy.context.object
sun.data.energy, sun.data.angle = 3.15, radians(26)
sun.data.color = (1, .93, .69)
sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = .65
    return mat


greens = [material("Lime", (.29, .47, .091)), material("Sage", (.12, .34, .105))]
gold = material("Ribs", (.59, .68, .23))


def surface(t, v):
    # Tapered, cupped blade with a curved midrib and lifted tip.
    width = .416 * max(.001, sin(pi*t))**.83 * (1.16-.37*t)
    return (-.698+1.56*t, .12*sin(t*4) + width*v,
            .16*sin(5*t) + .25*t*t + width*(.37*abs(v) + .32*(t-.45)*v))


def rib(points, radius):
    curve = bpy.data.curves.new("Vein", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    path = curve.splines.new("POLY")
    path.points.add(len(points)-1)
    for i, (x, y, z) in enumerate(points):
        path.points[i].co = (x, y, z+.003, 1)
        path.points[i].radius = 1-.91*i/(len(points)-1)
    curve.materials.append(gold)
    return curve


parts = [rib([surface(i/40, 0) for i in range(-4, 40)], .022)]
for side in (-1, 1):
    mesh = bpy.data.meshes.new("Blade")
    vertices = [surface(i/48, side*j/8) for i in range(49) for j in range(9)]
    mesh.from_pydata(vertices, [], [(k, k+9, k+10, k+1) for k in range(432) if k%9 != 8])
    mesh.materials.append(greens[int(side>0)])
    for poly in mesh.polygons:
        poly.use_smooth = True
    parts.append(mesh)
    for start in (.16, .34, .52, .69):
        parts.append(rib([surface(start+.205*(i/16)**1.37, side*.91*i/16) for i in range(17)], .009))

for index in ([14] if close else range(36)):
    for part in parts:
        obj = bpy.data.objects.new("Leaf", part)
        scene.collection.objects.link(obj)
        obj.matrix_world = Matrix.Translation((0,0,0) if close else (index%6*2-5, 5-index//6*2, 0)) @ Matrix.Rotation(radians((index-17.5)*3.9), 4, "X")
scene.render.filepath = str(Path(__file__).resolve().parents[2] / ("game/assets/effects/leaf_close.png" if close else "game/assets/effects/opening_leaf.png"))
bpy.ops.render.render(write_still=True)
