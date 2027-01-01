import json,sys
I=json.load(open('/tmp/pv/out/index.json'));D='/tmp/gx/proj/maiqiu_houses/street/'
import os,shutil
for f in os.listdir(D):
    if f.startswith('pave_'):os.remove(D+f)
for n,_ in I:shutil.copy('/tmp/pv/out/'+n,D+n)
t='[gd_scene load_steps=%d format=3]\n\n[ext_resource type="Script" path="res://maiqiu_houses/street/pavement.gd" id="s"]\n'%(len(I)+2)
for n,_ in I:t+='[ext_resource type="PackedScene" path="res://maiqiu_houses/street/%s" id="%s"]\n'%(n,n[:-4])
t+='\n[node name="Pavement" type="Node3D"]\nscript = ExtResource("s")\n'
for n,o in I:t+='\n[node name="%s" parent="." instance=ExtResource("%s")]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %g, %g, %g)\n'%(n[:-4],n[:-4],*o)
open(D+'pavement.tscn','w').write(t)
