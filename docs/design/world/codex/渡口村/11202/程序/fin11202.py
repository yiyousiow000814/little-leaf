import re,shutil,os
D='/tmp/f2/maiqiu_houses/house_11202/';p=D+'house_11202.tscn';s=open(p).read()
s=re.sub(r'\[ext_resource[^\n]*id="road"\]\n','',s);s=re.sub(r'\[node name="road"[^\n]*\n[^\n]*\n','',s);s=s.replace('"road", ','')
if os.path.exists(D+'road.glb'):os.remove(D+'road.glb')
s=s.replace('\n[node name=','[ext_resource type="Script" path="res://maiqiu_houses/house_11202/front11202.gd" id="yard"]\n\n[node name=',1)
s=s.rstrip()+'\n\n[node name="yard" type="Node3D" parent="."]\nscript = ExtResource("yard")\n'
open(p,'w').write(s);shutil.copy('/tmp/w/front11202.gd',D)

# 小院门：铰链换到右边，开了不挡去石阶的路。把模型左右翻一面，原点留在铰链上
import json,struct,numpy as np
f=D+'small_gate.glb';b=bytearray(open(f,'rb').read());n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=28+n;seen=set()
def view(i,t,c):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];assert not v.get('byteStride') ;p=o+v.get('byteOffset',0)+a.get('byteOffset',0);return p,np.frombuffer(bytes(b[p:p+a['count']*c*np.dtype(t).itemsize]),t).reshape(-1,c).copy()
CT={5123:'<u2',5125:'<u4'}
for x in j['nodes']:assert 'rotation' not in x and 'scale' not in x
for x in j['nodes']:
    if 'translation' in x:x['translation'][0]*=-1
for m in j['meshes']:
    for q in m['primitives']:
        for k,c in(('POSITION',3),('NORMAL',3),('TANGENT',4)):
            if k not in q['attributes'] or q['attributes'][k] in seen:continue
            i=q['attributes'][k];seen.add(i);p,V=view(i,'<f4',c);V[:,0]*=-1
            if c==4:V[:,3]*=-1
            b[p:p+V.nbytes]=V.tobytes()
            if 'min' in j['accessors'][i]:j['accessors'][i].update(min=V.min(0).tolist(),max=V.max(0).tolist())
        if q['indices'] not in seen:
            i=q['indices'];seen.add(i);p,I=view(i,CT[j['accessors'][i]['componentType']],1);I=I.reshape(-1,3)[:,::-1].copy();b[p:p+I.nbytes]=I.tobytes()
J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);R=bytes(b[20+n:]);open(f,'wb').write(struct.pack('<4sII',b'glTF',2,20+len(J)+len(R))+struct.pack('<I4s',len(J),b'JSON')+J+R)
s=open(p).read() if False else open(D+'house_11202.tscn').read()
a=s.index('[node name="small_gate" ');e=s.index('\n\n',a);s=s[:a]+s[a:e].replace('-0.65,','0.53,')+s[e:];assert '0.53,' in s[a:e+5];open(D+'house_11202.tscn','w').write(s)
