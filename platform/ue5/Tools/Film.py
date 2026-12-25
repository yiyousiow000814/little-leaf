"""Render a silent presentation from the dynamic timeline. Cameras are for review only."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
cam=scene.camera
out=Path(__file__).resolve().parents[1]/'Saved/Review'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
if any(d.type=='OPTIX' for d in prefs.devices):
    prefs.compute_device_type='OPTIX'
    for d in prefs.devices:d.use=d.type=='OPTIX'
    scene.cycles.device='GPU'
    scene.cycles.denoiser='OPTIX'
scene.render.use_persistent_data=True
scene.cycles.samples=7
scene.cycles.max_bounces=3
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=False
scene.render.resolution_x=1280
scene.render.resolution_y=800
def shot(frame,center,direction,width):
    cam.data.ortho_scale=width
    v=Vector(direction)
    cam.location=Vector(center)+v
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert(data_path='location',frame=frame)
    cam.keyframe_insert(data_path='rotation_euler',frame=frame)
    cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
    for tag,hidden in [('west',v.x<0),('rear',v.y>0)]:
        part=bpy.data.objects[tag]
        part.hide_render=hidden
        part.keyframe_insert(data_path='hide_render',frame=frame)
shot(1,(.3,-5.4,.86),(14,-9,9),6.9)
shot(35,(1.74,-5.2,.83),(14,-9,9),7.25)
shot(75,(3.67,-4.19,.85),(14,-9,9),6.65)
shot(117,(3.67,-4.19,.85),(14,-9,9),5.6)
shot(118,(3.87,-3.73,.89),(-12,12,10),5.52)
shot(158,(3.87,-3.73,.89),(-12,12,10),5.1)
shot(159,(9.12,-1.89,.87),(-9,16,11),5.83)
shot(242,(8.54,-1.82,.89),(-9,16,11),4.88)
shot(302,(8.4,-1.81,.89),(-9,16,11),4.88)
shot(352,(8.06,-1.82,.86),(-9,16,11),5.62)
shot(353,(7.26,-1.74,.83),(-13,-10,7.2),5.4)
shot(376,(5.74,-2.18,.83),(-13,-10,7.2),5.4)
shot(399,(4.15,-3.65,.84),(-13,-10,7.2),5.5)
shot(400,(3.89,-3.83,.9),(-10,15,9),5.2)
shot(451,(3.72,-3.95,.92),(-10,15,9),4.92)
shot(523,(3.52,-4.11,.91),(-10,15,9),4.64)
shot(524,(4.34,-4.16,.74),(10,-13,10),6.55)
shot(571,(5.84,-4.49,.81),(10,-13,10),5.17)
shot(624,(5.97,-4.45,.86),(10,-13,10),4.3)
shot(625,(4.65,-4.57,.72),(10,-13,10),8.4)
shot(646,(4.12,-4.04,.76),(10,-13,10),7.9)
shot(647,(3.9,-3.52,.82),(-11,14,10),4.7)
shot(690,(3.9,-3.52,.82),(-11,14,10),4.9)
shot(691,(4.43,-3.33,.76),(10,-13,10),8.5)
shot(730,(6.48,-2.62,.76),(10,-13,10),9.85)
shot(768,(10.12,-1.95,.82),(10,-13,10),7.3)
shot(791,(10.72,-1.56,.82),(10,-13,10),6.15)
shot(792,(10.65,-1.98,.8),(-10,14,11),5.38)
shot(854,(10.45,-1.85,.83),(-10,14,11),4.58)
shot(891,(10.42,-1.98,.8),(-10,14,11),5.62)
shot(892,(5.92,-4.51,.86),(13,-13,11.4),17.65)
shot(scene.frame_end,(5.92,-4.51,.86),(13,-13,11.4),18.4)
if '--sample' in sys.argv:
    scene.render.resolution_percentage=62
    for i in (19,62,87,99,111,144,193,290,313,339,370,414,425,463,466,470,474,485,549,581,602,614,659,676,741,802,844,957):
        scene.frame_set(i)
        scene.render.filepath=str(out/f'Check{i}.png')
        bpy.ops.render.render(write_still=True)
else:
    scene.render.image_settings.file_format='FFMPEG'
    scene.render.ffmpeg.format='MPEG4'
    scene.render.ffmpeg.codec='H264'
    scene.render.ffmpeg.constant_rate_factor='HIGH'
    scene.render.ffmpeg.audio_codec='NONE'
    scene.render.filepath=str(out/'LittleLeaf-Service-v3.mp4')
    scene.render.use_file_extension=False
    bpy.ops.render.render(animation=True)
