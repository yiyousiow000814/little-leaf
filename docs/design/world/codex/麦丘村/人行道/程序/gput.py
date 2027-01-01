import json,struct,numpy as np,sys,shutil
from gate import leaf
def patch(src,dst,wood='/tmp/gx/proj/maiqiu_houses/house_11090/door_M1_mq_wood_a.png'):
    b=open(src,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=bytearray(b[28+n:])
    mat={m['name']:i for i,m in enumerate(J['materials'])}
    def view(by,tg=None):
        while len(B)%4:B.append(0)
        d=dict(buffer=0,byteOffset=len(B),byteLength=len(by));d.update({'target':tg} if tg else {});J['bufferViews'].append(d);B.extend(by);return len(J['bufferViews'])-1
    def acc(a,ct,ty,tg,mm=False):
        d=dict(bufferView=view(a.tobytes(),tg),componentType=ct,count=a.size if ty=='SCALAR' else len(a),type=ty)
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        J['accessors'].append(d);return len(J['accessors'])-1
    J['images'].append(dict(name='门_木纹',mimeType='image/png',bufferView=view(open(wood,'rb').read())));J['textures'].append(dict(source=len(J['images'])-1,sampler=0))
    for k in('门_木','门_横木'):J['materials'][mat[k]]['pbrMetallicRoughness']['baseColorTexture']=dict(index=len(J['textures'])-1)
    for i,nd in enumerate(J['nodes']):
        if nd['name'].startswith('大门') and '碰撞' not in nd['name']:
            M=J['meshes'][nd['mesh']];P=[J['accessors'][r['attributes']['POSITION']] for r in M['primitives']];w=P[0];W=w['max'][0]+.004;yn=-1 if w['min'][2]<-.01 else 1;H=w['max'][1]-.12
            G=leaf(W,H,yn,seed=i);M['primitives']=[]
            for k,g in G.items():
                f=np.array(g['f'],'<u4');at=dict(POSITION=acc(np.array(g['v'],'<f4'),5126,'VEC3',34962,True),NORMAL=acc(np.array([np.array(q)/np.linalg.norm(q) for q in g['n']],'<f4'),5126,'VEC3',34962),TEXCOORD_0=acc(np.array(g['u'],'<f4'),5126,'VEC2',34962),COLOR_0=acc(np.array(g['c'],'<f4'),5126,'VEC3',34962));M['primitives'].append(dict(attributes=at,indices=acc(f,5125,'SCALAR',34963),material=mat[k]))
            print(nd['name'],round(W,2),round(H,2),yn,sum(len(g['f'])//3 for g in G.values()))
    while len(B)%4:B.append(0)
    J['buffers'][0]['byteLength']=len(B);js=json.dumps(J,ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
    open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+B)
O='/home/user/little-leaf/docs/design/world/codex/麦丘村/石墙房子_11090/模型/maiqiu_houses/yard/yard_11090.glb'
patch(O,'/tmp/gx/proj/maiqiu_houses/yard/yard_11090.glb')
