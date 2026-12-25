import json,struct,pathlib,io,collections
import numpy as np
from PIL import Image
def read(path):
 raw=path.read_bytes()
 off=struct.unpack_from('<I',raw,12)[0]
 j=json.loads(raw[20:20+off]);buf=raw[28+off:]
 def acc(i):
    a=j['accessors'][i];b=j['bufferViews'][a['bufferView']]
    dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    count={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
    start=b.get('byteOffset',0)+a.get('byteOffset',0)
    v=np.frombuffer(buf,dt,count=count*a['count'],offset=start).reshape((-1,count))
    if a.get('normalized'):v=v.astype(float)/np.iinfo(dt).max
    return v
 tex=None
 if j.get('images'):
    b=j['bufferViews'][j['images'][0]['bufferView']];tex=Image.open(io.BytesIO(buf[b['byteOffset']:b['byteOffset']+b['byteLength']])).convert('RGB')
 return j,acc,tex

ROOT=pathlib.Path(__file__).resolve().parents[1]
ART=ROOT/'Art/Original'
TILE=39*2**.5
S=.91*1.15**2/TILE
XYZ=np.array([1,-1,1])
PIVOTS={'Head':(0,0,.898),'Face':(0,0,.898),'Blink':(0,0,.898),'Tail':(-.175,0,.50)}
for side,k in [('L',-1),('R',1)]:
    PIVOTS['Arm'+side]=(0,k*.264,.793)
    PIVOTS['Leg'+side]=(0,k*.139,.486)
    PIVOTS['Shin'+side]=(0,k*.139,.304)

def garment_islands(tags,tri,count):
    # The sleeve cap shares vertices with the tunic. Do not split a sewn panel.
    islands=np.arange(count)
    for a,b,c in tri:
        islands[(islands==islands[b])|(islands==islands[c])]=islands[a]
    ids=islands[tri[:,0]]
    for island in np.unique(ids):
        mask=ids==island
        tags[mask]=collections.Counter(tags[mask]).most_common(1)[0][0]
    return tags

def joint_cover(center,radii,tint):
    rings=10;steps=16
    points=[[0,0,1]]
    faces=[]
    for j in range(1,rings):
        a=np.pi*j/rings
        for i in range(steps):
            t=np.pi*2*i/steps
            points.append([np.sin(a)*np.cos(t),np.sin(a)*np.sin(t),np.cos(a)])
            x=1+(j-1)*steps+i
            y=1+(j-1)*steps+(i+1)%steps
            if j==1:faces.append((0,y,x))
            else:faces.extend([(x-steps,y-steps,x),(x,y-steps,y)])
            if j==rings-1:faces.append((x,y,1+steps*(rings-1)))
    points=np.array(points+[[0,0,-1]])
    return points*radii+center,points/radii,np.tile(tint,(len(points),1)),np.array(faces)

def group(b):
    if b.startswith(('Upper','Fore','Paw')):return 'Arm'+b[-1]
    if b.startswith(('Thigh','Calf','Foot')):return 'Leg'+b[-1]
    return 'Head' if b=='Head' else 'Body'

def bake():
    chunks=collections.defaultdict(list)
    morphs={}
    def emit(tag,v,n,c,tri,pivot=(0,0,0)):
        used,local=np.unique(tri.ravel(),return_inverse=True)
        vs=np.empty(len(used),dtype=[('p','<f4',3),('n','<f4',3),('rgb','u1',3)])
        vs['p']=(v[used]-pivot)*100
        vs['n']=n[used]/np.linalg.norm(n[used],axis=1,keepdims=True)
        vs['rgb']=c[used]
        chunks[tag].append((vs,local.ravel()))
    for role,kind in [('guest','rabbit'),('cook','rabbit'),('wash','bear'),('waiter','fox'),('cashier','rabbit')]:
        j,acc,tex=read(ART/(kind+'.glb'))
        groups=np.array([group(j['nodes'][k]['name']) for k in j['skins'][0]['joints']])
        for m in j['meshes']:
            name=m['name']
            if name=='PadSkin' or (name=='Hat' and role!='cook') or (name=='Sling' and role!='waiter'):continue
            for p in m['primitives']:
                a=p['attributes']
                v=acc(a['POSITION'])[:,[2,0,1]]*XYZ*S
                n=acc(a['NORMAL'])[:,[2,0,1]]*XYZ
                tri=acc(p['indices']).reshape(-1,3)
                if 'COLOR_0' in a:
                    c=np.rint(acc(a['COLOR_0'])[:,:3]*255).clip(0,255)  # Cast stores display RGB
                else:
                    x,y=(acc(a['TEXCOORD_0'])*tex.size).astype(int).T
                    c=np.asarray(tex)[y.clip(0,31),x.clip(0,63)].copy()
                    if role in ('guest','cashier') and name=='Uniform':
                        shirt=(y//8==1)&np.isin(x//8,[0,3])
                        # Same two uniform swatches and cashier tint as Godot CastRig.
                        tint=np.array([194,140,163])/255 if role=='cashier' else np.array([.83,.91,.985])
                        c[shirt]=np.rint(c[shirt]*tint)
                if name in ('Expression','Brush'):
                    tag=role+('Face' if name=='Expression' else 'Tail')
                    used=np.unique(tri.ravel())
                    if name=='Expression':assert m['extras']['targetNames']==['Blink','EarLeft','EarRight']
                    targets=[]
                    for target in p['targets']:
                        dv=acc(target['POSITION'])[used][:,[2,0,1]]*XYZ*S*100
                        dn=acc(target['NORMAL'])[used][:,[2,0,1]]*XYZ if 'NORMAL' in target else np.zeros_like(dv)
                        targets.append(np.column_stack((dv,dn)))
                    morphs[tag]=np.asarray(targets,dtype='<f4')
                if name=='Expression':
                    emit(role+'Face',v,n,c,tri,PIVOTS['Face'])
                    delta=acc(p['targets'][m['extras']['targetNames'].index('Blink')]['POSITION'])
                    emit(role+'Blink',v+delta[:,[2,0,1]]*XYZ*S,n,c,tri,PIVOTS['Blink'])
                    continue
                if name in ('Tail','Brush'):
                    emit(role+'Tail',v,n,c,tri,PIVOTS['Tail'])
                    continue
                joints=acc(a['JOINTS_0'])
                weights=acc(a['WEIGHTS_0'])
                tags=groups[joints[np.arange(len(v)),weights.argmax(1)]][tri]
                tags=np.where(tags[:,1]==tags[:,2],tags[:,1],tags[:,0])
                if name=='Uniform':
                    tags=garment_islands(tags,tri,len(v))
                    cloth=c[np.argmin(np.linalg.norm(v-[0,.224,.816],axis=1))]
                    for side in (-1,1):
                        emit(role+'Body',*joint_cover([0,.254*side,.795],[.099,.113,.104],cloth))
                if name=='Legs' or (name=='Fur' and kind=='fox'):
                    for tag in (('LegL','LegR') if name=='Legs' else ()):
                        pivot=PIVOTS[tag]
                        emit(role+tag,*joint_cover([0,pivot[1],.304],[.079,.078,.079],c[0]),pivot)
                    # Separate at the authored kneecap ring, preserving the boots.
                    tags=np.where(v[tri,2].mean(1)<.304,np.where(v[tri,1].mean(1)<0,'ShinL','ShinR'),tags)
                for g in np.unique(tags):
                    if g.startswith('Arm'):
                        # Keep original paw silhouettes. The upper sleeve remains sewn to the torso.
                        ix=tri[tags==g]
                        if v[ix,2].min()>.65:
                            emit(role+'Body',v,n,c,ix)
                            continue
                        hand=ix[v[ix,2].mean(1)<.611]
                        if len(hand):
                            palm=v.copy()
                            palm[:,0]-=.024
                            palm[:,1]-=(-.369 if g=='ArmL' else .369)
                            palm[:,2]-=.699
                            emit(role+g,palm,n,c,hand)
                    else:
                        emit(role+g,v,n,c,tri[tags==g],PIVOTS.get(g,(0,0,0)))
        skin=np.asarray(tex)[4,4]
        for side in 'LR':
            for segment,span in [('Upper',.165),('Arm',.16)]:
                ring,normal,col,faces=joint_cover([0,0,0],[.069,.069,.068],skin)
                ring[:,2]-=np.where(ring[:,2]<-1e-6,span,np.where(ring[:,2]>1e-6,0,span*.5))
                emit(role+segment+side,ring,normal,col,faces)
    j,acc,_=read(ART/'cloche.glb')
    p=j['meshes'][0]['primitives'][0]
    v=acc(p['attributes']['POSITION'])[:,[2,0,1]]*XYZ/TILE
    v[:,2]-=v[:,2].min()
    n=acc(p['attributes']['NORMAL'])[:,[2,0,1]]*XYZ
    tri=acc(p['indices']).reshape(-1,3)
    # The original colour chart follows the three lathe profiles, 48 samples per ring.
    palette=(ART/'Glaze.txt').read_text().split()
    c=np.repeat(np.array([list(bytes.fromhex(h)) for h in palette]),
                [1 if i in (0,11,12,34,35,50) else 48 for i in range(len(palette))],axis=0)
    assert len(c)==len(v)
    for g,mask in [('plate',tri[:,0]<482),('lid',tri[:,0]>=482)]:emit(g,v,n,c,tri[mask])
    # Raised gold sprig follows the real dome rather than a flat camera-facing decal.
    profile=v[483:1491:48]
    rings=np.linalg.norm(profile[:,:2],axis=1)
    for offset in (-np.pi/4,3*np.pi/4):
        def inlay(x0,z0,x1,z1,width,curve=0):
            pts=[];norm=[];faces=[];tints=[]
            length=np.hypot(x1-x0,z1-z0)
            for i,u in enumerate(np.linspace(0,1,15)):
                bend=np.sin(np.pi*u)
                for j,lane in enumerate((-1,0,1)):
                    d=width*lane*max(.015,bend)
                    z=z0+(z1-z0)*u+d*(x1-x0)/length+curve*bend
                    x=x0+(x1-x0)*u-d*(z1-z0)/length
                    r=np.interp(z,profile[:,2],rings)+.0016+.002*bend*(1-abs(lane))
                    a=offset+x/.28
                    pts.append([r*np.cos(a),r*np.sin(a),z])
                    norm.append([np.cos(a),np.sin(a),.48+lane*.24])
                    tints.append([[211,159,79],[255,231,164],[244,201,128]][j])
                    q=3*i+j
                    if i*j:faces.extend([(q-4,q-1,q-3),(q-3,q-1,q)])
            emit('lid',np.array(pts),np.array(norm),np.array(tints),np.array(faces)[:,::-1])
        inlay(-.02,.074,.005,.134,.0018)
        inlay(-.004,.11,.037,.169,.015)
        inlay(-.008,.1,-.044,.144,.012)
        inlay(-.009,.09,.045,.107,.009)
        for d in (-1,1):
            inlay(.024*d,.075,.15*d,.085,.0014,-.003)
            inlay(.057*d,.079,.08*d,.096,.005)
    assert len(morphs)==6
    with (ROOT/'Content/Leaf/Expressions.bin').open('wb') as f:
        f.write(struct.pack('<4sI',b'MOR1',len(morphs)))
        for tag,delta in morphs.items():
            k,n,_=delta.shape
            assert len(chunks[tag])==1 and len(chunks[tag][0][0])==n
            assert k==(21 if tag.endswith('Tail') else 3)
            f.write(struct.pack('<24sII',tag.encode(),n,k))
            f.write(delta.tobytes())
    env=(ROOT/'Saved/Environment.bin').read_bytes()
    magic,count=struct.unpack_from('<4sI',env)
    assert magic==b'LLM1' and count+len(chunks)==116,(count,list(chunks))
    with (ROOT/'Content/Leaf/Cafe.llm').open('wb') as f:
        f.write(struct.pack('<4sI',magic,count+len(chunks)))
        f.write(env[8:])
        for tag,pieces in chunks.items():
            size=0;indices=[]
            for verts,ix in pieces:
                indices.append(ix+size)
                size+=len(verts)
            data=np.concatenate(indices).astype('<u4')
            f.write(struct.pack('<24sII',tag.encode(),size,len(data)))
            for verts,ix in pieces:f.write(verts.tobytes())
            f.write(data.tobytes())
if __name__=='__main__':bake()
