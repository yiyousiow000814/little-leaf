"""Side-by-side review of prototype milestones from the two real Blender timelines."""
import bpy
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Saved/Review'
shots=[
 ('Order',116,143,(3.97,-3.84,.95),(-12,13,9),4.33),
 ('Cook',183,240,(8.46,-1.84,.96),(-12,13,10),4.38),
 ('Meal',335,454,(3.61,-3.97,.89),(-9,16,9),4.08),
 ('Book',460,614,(6.05,-4.54,1.01),(14,-11,10),4.05),
 ('Clear',506,660,(3.96,-3.57,.82),(-11,14,10),3.91),
 ('Wash',652,845,(10.55,-1.78,.78),(-12,14,11),4.12)]
w,h=864,604
for ix,folder in enumerate([out/'V2',out]):
    bpy.ops.wm.open_mainfile(filepath=str(folder/'LittleLeaf-Review.blend'))
    s=bpy.context.scene
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.cycles.samples=16
    s.cycles.transparent_max_bounces=32
    s.cycles.use_denoising=True
    s.render.use_persistent_data=True
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.refresh_devices()
    if any(d.type=='OPTIX' for d in prefs.devices):
        prefs.compute_device_type='OPTIX'
        for d in prefs.devices:d.use=d.type=='OPTIX'
        s.cycles.device='GPU'
    for title,old,new,center,direction,scale in shots:
        s.frame_set((old,new)[ix])
        v=Vector(direction)
        s.camera.location=Vector(center)+v
        s.camera.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        s.camera.data.ortho_scale=scale
        bpy.data.objects['west'].hide_render=v.x<0
        bpy.data.objects['rear'].hide_render=v.y>0
        s.render.filepath=str(out/f'{title}-{ix}.png')
        bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.resolution_x=w*2+4
s.render.resolution_y=h
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='Standard'
e=s.sequence_editor_create()
for i,(title,*_) in enumerate(shots,1):
    for ix in (0,1):
        strip=e.strips.new_image(title,str(out/f'{title}-{ix}.png'),ix+1,i)
        strip.transform.offset_x=(ix-.5)*(w+4)
        strip.frame_final_duration=1
    s.frame_set(i)
    s.render.filepath=str(out/f'Compare-{title}.png')
    bpy.ops.render.render(write_still=True)
