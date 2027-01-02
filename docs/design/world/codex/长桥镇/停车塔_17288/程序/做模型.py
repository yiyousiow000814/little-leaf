# 写 glb：python3 做模型.py 输出文件夹。坐标：+X 站在街上看的右边，+Y 往上，+Z 朝街，原点在门面正中的一楼地面
import sys,json,struct,math,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wk,chta
C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'颜色.json')));out=sys.argv[1];os.makedirs(out,exist_ok=True)
G={};O={}
def mark(n,o=(0,0,0)):
    O.setdefault(n,o);wk.M=G.setdefault(n,{})
wk.face.__globals__['M']=wk.M;_m=mark
def mark(n,o=(0,0,0)):_m(n,o);wk.face.__globals__['M']=wk.M
chta.mark=mark;mark('本体');F=wk.Fr(0,-chta.HD,0,0)
def lamp(f):
    u,v,z=3.45,chta.HD+.12,4.55;f.cyl('gr',(u,v,z-.25),(u,v+.5,z+.15),.04,6);f.box('gr',u-.55,v+.45,z+.12,u+.55,v+.53,z+.18)
    for e in(-1,1):f.cyl('gr',(u+e*.45,v+.49,z+.16),(u+e*.45,v+.49,z+.02),.05,8,.17);f.ball('bulb',(u+e*.45,v+.49,z),.1,.8,8)
def arm(f,busy):
    h=chta.HD;mark('本体');f.box('gr',-3.95,h+.1,5.15,-3.65,h+.75,5.35);f.cyl('gr',(-3.8,h+.1,4.5),(-3.8,h+.6,5.15),.05,5);f.cyl('gr',(-3.8,h+.6,5.3),(-3.8,h+.6,7.9),.06,8);f.ball('gr',(-3.8,h+.6,7.95),.1,1,8)
    mark('信号臂',(-3.8,h+.6,7.6));y=h+.68;f.box('arm',-5.0,y,7.49,-3.8,y+.04,7.71);f.box('wfr',-4.72,y+.04,7.49,-4.56,y+.05,7.71);f.cyl('gr',(-3.8,h+.58,7.6),(-3.8,y+.06,7.6),.07,8)
FAR=len(sys.argv)>2 and sys.argv[2]=='远'
chta.FINE=not FAR
if FAR:                                     # 远看的：外形、颜色、横梁、人字架都在，去掉铆钉、百叶片、里面和小零件
    W_=chta.Wall;W_.rivet=lambda *a,**k:None;W_.text=lambda *a,**k:None
    def pl(s,t,z,a=.3,b=.26):s.box('gr',t-a,.1,z-b,t+a,.16,z+b)
    def lv(s,t,z,w,h):s.box('wfr',t-w/2-.11,0,z-.14,t+w/2+.11,.07,z+h+.1);s.box('louF',t-w/2,.07,z,t+w/2,.09,z+h)
    def wn(s,t,z,w,h,lit=False,bars=1):s.box('wfr',t-w/2-.1,0,z-.1,t+w/2+.1,.07,z+h+.1);s.box('gls0',t-w/2,.07,z,t+w/2,.09,z+h)
    def whl(f,u,v,z,r,m='arm'):f.cyl(m,(u,v-.07,z),(u,v+.07,z),r,10)
    def can(f,v,z=3.28,o=1.75):f.box('cr',-3.95,v+o-.03,z-.17,3.95,v+o+.03,z+.05);chta.q2(f,'rf0',[(-3.95,v,z+.35),(3.95,v,z+.35),(3.95,v+o,z),(-3.95,v+o,z)])
    W_.plate=pl;W_.louv=lv;W_.win=wn;chta.wheel=whl;chta.canopy=can;chta.inside=lambda *a:None
chta.tower(F,False,wz=chta.WZ[0],door=0,busy=False,arm=arm,lamp=None if FAR else lamp,free=12,near=not FAR)
bv,ac,mt,ms,nd=[],[],[],[],[];B=bytearray();mi={};tri=0
def lin(h):return [((c/255)/12.92 if c<=10 else ((c/255+.055)/1.055)**2.4) for c in(int(h[i:i+2],16) for i in(1,3,5))]
def add(A,mm):
    bv.append(dict(buffer=0,byteOffset=len(B),byteLength=A.nbytes,target=34962));a=dict(bufferView=len(bv)-1,componentType=5126,count=len(A),type='VEC3')
    if mm:a.update(min=A.min(0).tolist(),max=A.max(0).tolist())
    ac.append(a);B.extend(A.tobytes());return len(ac)-1
for n,g in G.items():
    o=O[n];o=(o[0],o[1]-chta.HD,o[2]);pr=[]
    for m,Fs in g.items():
        seen=set();T=[]
        for f in Fs:
            k=frozenset(tuple(round(x,4) for x in p) for p in f)
            if k in seen:continue
            seen.add(k);T+=[t for i in range(1,len(f)-1) for t in(f[0],f[i+1],f[i])]   # 翻过来：v 换成 +Z 以后左右手相反
        V=(np.array(T,float)-np.array(o))[:,[0,2,1]].astype('<f4').reshape(-1,3,3);N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);l=np.linalg.norm(N,axis=1);ok=l>1e-9
        if not ok.any():continue
        V=V[ok].reshape(-1,3);N=np.repeat(N[ok]/l[ok][:,None],3,0).astype('<f4');tri+=len(V)//3
        if m not in mi:
            mi[m]=len(mt);c=lin(C[m]);mt.append(dict(name=m,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=c+[.35 if m=='glsT' else 1],metallicFactor=0,roughnessFactor=.9),**({'alphaMode':'BLEND'} if m=='glsT' else {})))
        pr.append(dict(attributes=dict(POSITION=add(V,True),NORMAL=add(N,False)),material=mi[m]))
    if pr:ms.append(dict(name=n,primitives=pr));nd.append(dict(name=n,mesh=len(ms)-1,translation=[round(o[0],4),round(o[2],4),round(o[1],4)]))
J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nd))))],nodes=nd,meshes=ms,materials=mt,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B))]);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open(out+('/17288_远.glb' if FAR else '/17288.glb'),'wb').write(struct.pack('<4sII',b'glTF',2,20+len(j)+8+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B));print('三角面',tri,'材料',len(mt),'分件',[n['name'] for n in nd],os.path.getsize(out+('/17288_远.glb' if FAR else '/17288.glb'))//1024,'KB')
