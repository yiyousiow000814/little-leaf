"""Reproject actual serialized geometry to the same pitch and size as the original bank."""
import sys,math,bpy
from mathutils import Vector,Matrix
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Saved/Review'
s=bpy.context.scene
cam=s.camera
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
if any(d.type=='OPTIX' for d in prefs.devices):
    prefs.compute_device_type='OPTIX'
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
    s.cycles.denoiser='OPTIX'
s.cycles.samples=16
s.render.use_persistent_data=True
s.render.resolution_percentage=100
def view(point,dir,width):
    v=Vector(dir)
    cam.location=Vector(point)+v
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
def still(name):
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if '--movie' in sys.argv:
    s.render.resolution_x=1280
    s.render.resolution_y=800
    s.cycles.samples=9
    view((6.5,-4.50,.97),(-4,17,10.5),4.6)
    bpy.data.objects['rear'].hide_render=True
    s.frame_start=2267
    s.frame_end=2460
    s.render.image_settings.file_format='FFMPEG'
    s.render.ffmpeg.format='MPEG4'
    s.render.ffmpeg.codec='H264'
    s.render.ffmpeg.constant_rate_factor='HIGH'
    s.render.ffmpeg.audio_codec='NONE'
    s.render.filepath=str(out/'Daybook-Checkout.mp4')
    s.render.use_file_extension=False
    bpy.ops.render.render(animation=True)
else:
    old='--old' in sys.argv
    s.render.resolution_x=960
    s.render.resolution_y=600
    view((6.5,-4.50,.95),(-4,17,10.5),4.48)
    if not old and '--quick' not in sys.argv:
        for t in (2284,2299,2307,2314,2320,2335,2357,2379,2396,2419,2434):
            s.frame_set(t)
            still('Till'+str(t))
    s.frame_set(1)
    for ob in s.objects:
        if ob.type=='MESH' and ob.name not in ('book','bell'):ob.hide_render=True
    s.render.film_transparent=True
    s.render.resolution_x=1248
    s.render.resolution_y=1152
    focus=Vector((6.5,-4.5,0))
    view(focus,(10,-10,math.sqrt(200/3)),624/(156*math.sqrt(2)))
    ppu=156*math.sqrt(2)
    right=cam.rotation_euler.to_matrix()@Vector((1,0,0))
    up=cam.rotation_euler.to_matrix()@Vector((0,1,0))
    for tag in ('book','bell'):
        ob=bpy.data.objects[tag]
        ob.hide_render=True
        for i in range(4):
            clone=ob.copy()
            clone.animation_data_clear()
            clone.hide_render=False
            s.collection.objects.link(clone)
            offset=right*((i%2*312-156)/ppu)+up*((288-208-(i//2)*288)/ppu)
            clone.matrix_world=Matrix.Translation(focus+offset)@Matrix.Rotation((1-i)*math.pi/2,4,'Z')@Matrix.Translation(-focus)@ob.matrix_world
    still('Daybook-Before' if old else 'Daybook-After')
    if not old:
        s.render.resolution_percentage=50
        s.cycles.samples=32
        still('Daybook-Native')
