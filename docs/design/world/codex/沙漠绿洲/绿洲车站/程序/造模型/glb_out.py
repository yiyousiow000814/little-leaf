# 车站零件 -> glb：python3 glb_out.py 输出文件夹   （米；Y 朝上；车站原点见 说明.md）
import sys,os,io,json,struct;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True)
src=open('/tmp/t/stmesh.py').read();exec(compile(src,'st','exec'))
from PIL import Image
LIN=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
w=np.asarray(Image.open('/tmp/t/wood.png').convert('RGB')).astype(float)[...,2]/255
w=.80+np.clip((w-.3)/.4,0,1)*.32;GAIN=1.12
def png(v):
    v=np.clip(v/GAIN,0,1);v=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055);b=io.BytesIO();Image.fromarray((v*255).round().astype('uint8')).convert('RGB').save(b,'JPEG',quality=90);return b.getvalue()
GR=png(w)
def boardpng():                  # 八块木板，缝 4.5 毫米（板宽按 11 厘米）
    h=1024;y=(np.arange(h)+.5)/h*8;fr=y%1;g=np.where(np.minimum(fr,1-fr)*.11<.0045,.62,1.);r=np.random.RandomState(4).uniform(.95,1.05,8)[y.astype(int)];return png(w*(g*r)[:,None])
BD=boardpng()
def gather(ms):
    G={}
    for x in ms:
        if not x.v:continue
        v,n,c,uv,kd=x.arrays()
        t=v.reshape(-1,3,3);f=np.einsum('ij,ij->i',np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),n.reshape(-1,3,3).mean(1))<0;o=np.arange(len(v)).reshape(-1,3);o[f]=o[f][:,[0,2,1]];o=o.ravel();v,n,c,uv,kd=v[o],n[o],c[o],uv[o],kd[o];k=kd[::3]
        cls=np.where(k>=1.28,'board',np.where(k>.45,'wood',np.where(k>.3,'stone',np.where(k>.1,'rough','paint')))).astype(object)
        if x.shade=='glass':cls[:]='glass'
        if x.shade=='paper':cls[:]='lamp_paper'
        for q in np.unique(cls):
            s=np.repeat(cls==q,3);u=uv[s].copy()
            if q=='board':u=np.c_[u[:,0]*.35,u[:,1]/np.maximum(kd[s]-1.3,.05)/8]
            elif q=='wood':u=u*[.35,1.6]
            else:u=u*0
            G.setdefault(q,[]).append((v[s],n[s],np.clip(c[s],0,1),u))
    return {q:[np.concatenate([l[i] for l in L]) for i in range(4)] for q,L in G.items()}
RO={'wood':.8,'board':.82,'stone':.92,'rough':.95,'paint':.62,'glass':.12,'lamp_paper':.6}
def glb(name,ms,org=(0,0,0)):
    G=gather(ms);buf=bytearray();bv=[];ac=[];pr=[];mats=[];tri=0
    def add(b,t=None):
        while len(buf)%4:buf.append(0)
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),**({'target':t} if t else {})));buf.extend(b);return len(bv)-1
    imgs=[];tex=[]
    def image(b):imgs.append(dict(bufferView=add(b),mimeType='image/jpeg'));tex.append(dict(source=len(imgs)-1,sampler=0));return len(tex)-1
    for q in sorted(G):
        v,n,c,u=G[q];v=v-np.array(org);n=n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
        c=LIN(c)*(GAIN if q in('wood','board') else 1);c8=(np.c_[np.clip(c,0,1),np.ones(len(c))]*65535).round().astype('u2')
        key=np.c_[(v*20000).round(),(n*400).round(),c8[:,:3]//64,(u*4000).round()].astype('i8');_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        P=v[ix].astype('<f4');N=n[ix].astype('<f4');C=c8[ix].astype('<u2');U=u[ix].astype('<f4');I=inv.astype('<u4');tri+=len(I)//3
        a=[]
        for d,t,cp,kw in((P,'VEC3',5126,dict(min=P.min(0).tolist(),max=P.max(0).tolist())),(N,'VEC3',5126,{}),(C,'VEC4',5123,dict(normalized=True)),(U,'VEC2',5126,{})):ac.append(dict(bufferView=add(d.tobytes(),34962),componentType=cp,count=len(d),type=t,**kw));a.append(len(ac)-1)
        ac.append(dict(bufferView=add(I.tobytes(),34963),componentType=5125,count=len(I),type='SCALAR'))
        p=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=RO[q])
        if q in('wood','board'):p['baseColorTexture']=dict(index=image(GR if q=='wood' else BD))
        mats.append(dict(name=q,pbrMetallicRoughness=p,**(dict(emissiveFactor=[.9,.72,.5]) if q=='lamp_paper' else {})))
        at=dict(POSITION=a[0],NORMAL=a[1],COLOR_0=a[2]);
        if q in('wood','board'):at['TEXCOORD_0']=a[3]
        pr.append(dict(attributes=at,indices=len(ac)-1,material=len(mats)-1))
    J=dict(asset=dict(version='2.0',generator='station'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=name)],meshes=[dict(name=name,primitives=pr)],materials=mats,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(buf))])
    if imgs:J.update(images=imgs,textures=tex,samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)])
    while len(buf)%4:buf.append(0)
    J['buffers'][0]['byteLength']=len(buf);j=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
    b=struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x4E4942)+bytes(buf);open(f'{OUTD}/{name}.glb','wb').write(b)
    A=np.concatenate([g[0] for g in G.values()])-np.array(org);print(f'{name}|{len(b)/1e6:.2f}|{tri}|{A.min(0).round(2).tolist()}|{A.max(0).round(2).tolist()}|{",".join(sorted(G))}',flush=True)
S_=lambda f:[x for x in M.values() if f(x.name)]
import re
for t,zh in(('n','北'),('s','南')):
    glb(f'站_月台_{zh}',S_(lambda q:re.fullmatch(t+r'\d_deck',q)))
    glb(f'站_护栏_{zh}',S_(lambda q:re.fullmatch(t+r'\d_rail',q)))
    glb(f'站_雨棚_{zh}',S_(lambda q:q.startswith(t+'canopy')))
    glb(f'站_天桥楼梯_{zh}',S_(lambda q:q.startswith(t+'stair')))
    glb(f'站_月台上的东西_{zh}',S_(lambda q:q.startswith(t+'_things')))
glb('站_天桥',S_(lambda q:q.startswith('bridge')))
glb('站_站房外面',S_(lambda q:q.startswith('hall')))
glb('站_铁轨',S_(lambda q:q=='track'))
def one(name,fn,org=(0,0,0)):
    A,B_=parts.Mesh(name),parts.Mesh(name+'g','paper');fn(A,B_);glb(name,[A,B_],org)
B1=parts.bench;R_=parts.RAIL
one('件_单面椅',lambda m,g:B1(m,(0,0),0.,c=R_,face=1))
one('件_双面椅',lambda m,g:B1(m,(0,0),0.,c=R_))
one('件_护栏一格',lambda m,g:parts.railing(m,[(0,0,0),(1.75,0,0)],last=False))
one('件_护栏末柱',lambda m,g:parts.railing(m,[(0,0,0),(1.75,0,0)],last=True))
one('件_站名牌',lambda m,g:parts.signboard(m,(0,0),0.,face=1))
one('件_时钟',lambda m,g:parts.clock(m,g,(0,0,0)))
one('件_吊灯',lambda m,g:parts.lantern(m,g,(0,0,0)))
# 一段放平的铁轨，可以一段接一段
t=src[src.index("m=mesh('track');X0,X1"):src.index('out={}')]
for a,b in (("X0,X1=-150,190","X0,X1=0.,6.2"),("np.arange(X0,X1+1,4.)","np.linspace(0,6.2,3)"),("x=X0+i*.62","x=.31+i*.62"),("if -70<x<70","if 1"),("n=52000","n=3300"),("rng.uniform(-68,70) if i<26000 else -20+rng.normal(0,14)","rng.uniform(.04,6.16)"),("(x-X0)/.62","(x-.31)/.62"),("mesh('track')","mesh('trackpiece')"),("mesh('stones')","mesh('stonepiece')")):
    assert a in t,a;t=t.replace(a,b)
_ry=ry;ry=lambda x:0.*x
exec(t);ry=_ry
glb('件_铁轨一段_6.2米',S_(lambda q:q in('trackpiece','stonepiece')))
flat=lambda x,z=0:0.*np.asarray(x)
def tac(m,g):parts.tactile(m,m,0,.3,2.55,2.85,lambda x,z=0:0.*np.asarray(x),2.55)
try:one('件_盲道砖_30厘米',tac)
except Exception as e:print('tac',e)
