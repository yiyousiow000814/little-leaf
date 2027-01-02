# 把模型里圆球一样的火换成火苗（一个材料、一张渐变图）。python3 fire.py 原来夹 出的夹 [名字的正则]
import sys,os,re,io;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 读模型 import *
from PIL import Image
def gradient():
    n=64;K=[(0,'#fff0b0'),(.22,'#ffd45e'),(.45,'#ffa63a'),(.70,'#f7702c'),(1,'#dd4324')];h=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float);A=np.zeros((n,4,3),'u1')
    for i in range(n):
        t=i/(n-1)
        for (a,ca),(b,cb) in zip(K,K[1:]):
            if a<=t<=b: A[i,:]=h(ca)+(h(cb)-h(ca))*((t-a)/(b-a));break
    b=io.BytesIO();Image.fromarray(A).save(b,'PNG');return b.getvalue()
PNG=gradient()
def tongue(cx,cz,y0,r,H,bend,ph,t0,t1,flat=.8,ns=7,nr=6):
    "一条火苗：下面鼓、上面尖、弯一点。t0..t1 是在渐变图上的位置"
    T=np.linspace(0,1,nr+1);P=[(0,.45),(.16,.92),(.34,1.),(.55,.72),(.76,.36),(.91,.12)];V=[];U=[];F=[]
    for t,q in P:
        ox=bend[0]*(t**1.5)*(1-.35*t)*1.6+r*.28*math_sin(ph+t*4.2)*t;oz=bend[1]*t**1.5+r*.18*math_sin(ph*1.7+t*3.5)*t
        for k in range(ns):
            a=2*np.pi*k/ns+ph+t*.9;V.append((cx+ox+r*q*np.cos(a),y0+H*t,cz+oz+r*q*flat*np.sin(a)));U.append((.5,t0+(t1-t0)*t))
    n=len(P)
    V.append((cx+bend[0]*1.05+r*.28*math_sin(ph+4.2),y0+H,cz+bend[1]+r*.18*math_sin(ph*1.7+3.5)));U.append((.5,t1))
    for i in range(n-1):
        for k in range(ns): a,b=i*ns+k,i*ns+(k+1)%ns;c,d=a+ns,b+ns;F+=[(a,c,b),(b,c,d)]
    for k in range(ns): F.append(((n-1)*ns+k,n*ns,(n-1)*ns+(k+1)%ns))
    return V,U,F
math_sin=np.sin
def flames(lo,hi,top,seed,fat=1.):
    "lo,hi：原来那团的盒子（y 向上）；top：能到多高"
    R=np.random.default_rng(seed);c=(lo+hi)/2;wx,wz=(hi[0]-lo[0])/2,(hi[2]-lo[2])/2;y=lo[1]+.0;H=min(max((hi[1]-lo[1])*1.55,2.5*min(wx,wz)),top-y);big=wx>.10;L=[]
    def add(dx,dz,r,h,t0,t1,lean=.25): L.append(tongue(c[0]+dx*wx,c[2]+dz*wz,y,r*min(wx,wz)*fat,h*H,(-dx*wx*lean+R.uniform(-.1,.1)*wx,-dz*wz*.2),R.uniform(0,6),t0,t1))
    add(.02,-.30,.62,1.,.40,1.);add(-.52,-.05,.46,.68,.42,1.);add(.55,-.08,.44,.60,.42,1.)
    if big: add(-.18,.25,.40,.80,.30,.92);add(.28,.30,.36,.52,.30,.9)
    add(.06,.42,.34,.46,.0,.5,.1)
    if big: add(-.34,.46,.24,.30,.02,.55,.1)
    V=[];U=[];F=[]
    for v,u,f in L: o=len(V);V+=v;U+=u;F+=[(a+o,b+o,c_+o) for a,b,c_ in f]
    return np.array(V,'f4'),np.array(U,'f4'),np.array(F,'u2')
def isball(x):
    d=np.array(x[4])-np.array(x[3]);return 40<=x[2]<=240 and x[2]!=72 and min(d[0],d[2])>.10 and d[1]>.105 and .45<d[1]/max(d[0],d[2])<1.9
def write(f,j,B):
    while len(B)%4: B+=b'\0'
    j['buffers'][0]['byteLength']=len(B);J=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode()
    while len(J)%4: J+=b' '
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(B)-0)+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B),0x004E4942)+bytes(B))
def do(f,out):
    _,C=comps(f);C=[c for c in C if isball(c)]
    if not C: return None
    j,B=read(f);B=bytearray(B[:j['buffers'][0]['byteLength']]);W=mats(j);G=[]
    for c in sorted(C,key=lambda c:-np.prod(np.array(c[4])-c[3])):      # 套在一起的算一团
        lo,hi=np.array(c[3]),np.array(c[4]);m=(lo+hi)/2
        for g in G:
            if all(g[0][k]-.02<m[k]<g[1][k]+.06 for k in(0,2)): break
        else: G.append([lo,hi])
    allv=[]
    for ni,n in enumerate(j['nodes']):
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                if 'material' in p and hot(j['materials'][p['material']]): continue
                V=acc(j,B,p['attributes']['POSITION']).astype(float)@W[ni][:3,:3].T+W[ni][:3,3];I=acc(j,B,p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(V)).reshape(-1,3)
                T=V[I];allv.append(np.concatenate([V,T.mean(1),(T[:,0]+T[:,1])/2,(T[:,1]+T[:,2])/2,(T[:,0]+T[:,2])/2]))
    A=np.concatenate(allv);tri0=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'] if 'indices' in p)
    def put(data,ty,ct,tgt=None,mm=None):
        while len(B)%4: B.append(0)
        v={'buffer':0,'byteOffset':len(B),'byteLength':data.nbytes}
        if tgt: v['target']=tgt
        B.extend(data.tobytes());j['bufferViews'].append(v);a={'bufferView':len(j['bufferViews'])-1,'componentType':ct,'count':data.size if ty=='SCALAR' else len(data),'type':ty}
        if mm: a['min']=data.min(0).tolist();a['max']=data.max(0).tolist()
        j['accessors'].append(a);return len(j['accessors'])-1
    # 去掉圆球的面
    for ni,pi in {(c[0],c[1]) for c in C}:
        p=j['meshes'][j['nodes'][ni]['mesh']]['primitives'][pi];V=acc(j,B,p['attributes']['POSITION']).astype(float)@W[ni][:3,:3].T+W[ni][:3,3];I=acc(j,B,p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(V)).reshape(-1,3);keep=np.ones(len(I),bool)
        for c in C:
            if (c[0],c[1])==(ni,pi):
                lo,hi=np.array(c[3])-.0015,np.array(c[4])+.0015;keep&=~((V[I]>=lo)&(V[I]<=hi)).all((1,2))
        p['_del']=not keep.any()
        if keep.any(): p['indices']=put(I[keep].astype('u4').ravel(),'SCALAR',5125,34963)
    for m in j['meshes']: m['primitives']=[p for p in m['primitives'] if not p.pop('_del',False)]
    Vs=[];Us=[];Fs=[];o=0
    for g,(lo,hi) in enumerate(G):
        m=(lo+hi)/2;wx,wz=(hi[0]-lo[0])/2,(hi[2]-lo[2])/2;q=A[(abs(A[:,0]-m[0])<wx*.8)&(abs(A[:,2]-m[2])<wz*.8)&(A[:,1]>hi[1]-.01)];top=(q[:,1].min()-.03) if len(q) else 9;top=max(top,hi[1]);b=os.path.basename(f);pit=re.search('^(圆火塘|火塘|石圈火塘|石火塘)',b)
        if pit: z=q[q[:,1]>hi[1]+.12];top=(z[:,1].min()-.04) if len(z) else lo[1]+1.0
        s=1.35 if pit else 1.45 if b.startswith('壁炉') else 1.7 if re.match('泥炉|大烤炉',b) else 1.15;k=np.array([(hi[0]-lo[0])/2*(s-1),0,(hi[2]-lo[2])/2*(s-1)*(1 if pit else .35)]);h2=np.array([0,(hi[1]-lo[1])*(.25 if b.startswith('壁炉') or pit else 0),0]);v,u,ff=flames(lo-k,hi+k+h2,top,len(b)+g*7,1. if wx>.10 else 1.45);Vs.append(v);Us.append(u);Fs.append(ff.astype('u4')+o);o+=len(v)
    if re.match('壁炉_.@(晴|眠)',os.path.basename(f)):      # 原来火底下没有柴：加三根
        lo,hi=G[0];c=(lo+hi)/2;LV=[];LF=[]
        for (ax,az,bx,bz,y,r) in((-.15,.035,.14,.05,.024,.024),(-.14,-.05,.15,-.035,.024,.023),(-.10,-.075,.11,.085,.058,.021)):
            a=np.array([c[0]+ax,lo[1]+y,c[2]+az]);b_=np.array([c[0]+bx,lo[1]+y+.006,c[2]+bz]);d=(b_-a)/np.linalg.norm(b_-a);u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,d);o2=len(LV);n_=7
            for e in(a,b_): LV+=[e+(u*np.cos(q)+v*np.sin(q))*r for q in np.linspace(0,2*np.pi,n_+1)[:-1]]
            for k in range(n_): i0,i1=o2+k,o2+(k+1)%n_;LF+=[(i0,i1,i0+n_),(i1,i1+n_,i0+n_)]
            LF+=[(o2,o2+k+1,o2+k) for k in range(1,n_-1)]+[(o2+n_,o2+n_+k,o2+n_+k+1) for k in range(1,n_-1)]
        LV=np.array(LV);P=LV[np.array(LF)].reshape(-1,3).astype('f4');nn=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]);nn/=np.linalg.norm(nn,axis=1,keepdims=True);cc=P.reshape(-1,3,3).mean(1)
        j['materials'].append({'name':'柴','pbrMetallicRoughness':{'baseColorFactor':[.105,.045,.022,1],'metallicFactor':0,'roughnessFactor':.9},'doubleSided':True})
        LOG={'attributes':{'POSITION':put(P,'VEC3',5126,34962,1),'NORMAL':put(np.repeat(nn,3,0).astype('f4'),'VEC3',5126,34962)},'material':len(j['materials'])-1,'mode':4}
        for v_ in Vs: v_[:,1]+=.045
    else: LOG=None
    V=np.concatenate(Vs);U=np.concatenate(Us);F=np.concatenate(Fs);N=np.zeros_like(V);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for k in range(3): np.add.at(N,F[:,k],fn)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    while len(B)%4: B.append(0)
    j['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':len(PNG)});B.extend(PNG);j.setdefault('images',[]).append({'bufferView':len(j['bufferViews'])-1,'mimeType':'image/png','name':'火'});j.setdefault('samplers',[]).append({'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9729});j.setdefault('textures',[]).append({'source':len(j['images'])-1,'sampler':len(j['samplers'])-1});tx={'index':len(j['textures'])-1}
    j['materials'].append({'name':'火_发光','pbrMetallicRoughness':{'baseColorTexture':tx,'metallicFactor':0,'roughnessFactor':.9},'emissiveFactor':[1,1,1],'emissiveTexture':tx,'doubleSided':True})
    pr={'attributes':{'POSITION':put(V,'VEC3',5126,34962,1),'NORMAL':put(N.astype('f4'),'VEC3',5126,34962),'TEXCOORD_0':put(U,'VEC2',5126,34962)},'indices':put(F.astype('u2').ravel(),'SCALAR',5123,34963),'material':len(j['materials'])-1,'mode':4}
    j['meshes'].append({'name':'火苗','primitives':[pr]+([LOG] if LOG else [])});j['nodes'].append({'name':'火苗','mesh':len(j['meshes'])-1});j['scenes'][j.get('scene',0)]['nodes'].append(len(j['nodes'])-1)
    dead=[i for i,m in enumerate(j['meshes']) if not m['primitives']]
    for n in j['nodes']:
        if n.get('mesh') in dead: n.pop('mesh')
        elif 'mesh' in n: n['mesh']-=sum(d<n['mesh'] for d in dead)
    j['meshes']=[m for i,m in enumerate(j['meshes']) if i not in dead];write(out,j,B);return len(G),len(F),tri0,[round(float(v),2) for v in(*V.min(0),*V.max(0))]
if __name__=='__main__':
    rx=re.compile(sys.argv[3] if len(sys.argv)>3 else '.');os.makedirs(sys.argv[2],exist_ok=True);n=0;R={}
    for f in sorted(glob.glob(sys.argv[1]+'/*.glb')):
        b=os.path.basename(f)
        if rx.search(b):
            r=do(f,sys.argv[2]+'/'+b)
            if r: R[b]=r
    json.dump(R,open(sys.argv[2]+'.json','w'),ensure_ascii=False,indent=0);print('换了',len(R),'最多加几面',max([r[1] for r in R.values()],default=0));print(' '.join(R))
