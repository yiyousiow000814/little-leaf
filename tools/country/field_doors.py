"""Bake the supplied #740 pine and interior door components for 麦丘 11091–11099.

Run from repository root with Python, NumPy and SciPy. Keep the original hardware
and rail profiles. Only extend the spans between joinery shoulders.
"""
import subprocess,json,pathlib,struct
def raw(path):return subprocess.check_output(['git','-c','gc.auto=0','show','f26bba94:docs/design/world/codex/'+path])
def inp(path):return json.loads(raw(path))
import numpy as np
def glb(name):
 b=raw('共用/门/模型/'+name+'.glb')
 n=int.from_bytes(b[12:16],'little')
 meta=json.loads(b[20:20+n])
 def acc(i):
  row=meta['accessors'][i];v=meta['bufferViews'][row['bufferView']]
  d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[row['type']]
  dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[row['componentType']]
  a=np.frombuffer(b,offset=n+28+v.get('byteOffset',0)+row.get('byteOffset',0),count=d*row['count'],dtype=dtype).reshape(-1,d)
  return a.astype(float)/np.iinfo(dtype).max if row.get('normalized') else a
 for node in meta['nodes']:
  m=meta['meshes'][node['mesh']]
  for p in m['primitives']:
   attrs={k:acc(v) for k,v in p['attributes'].items()}
   yield node['name'],p['material'],node.get('translation',[0.,0.,0.]),attrs,acc(p['indices']).reshape(-1,3)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def groups(v,faces):
 _,ix=np.unique(v.round(5),axis=0,return_inverse=True)
 n=ix.max()+1
 a,b=ix[faces[:,[0,1,2]]].ravel(),ix[faces[:,[1,2,0]]].ravel()
 count,lab=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False)
 return [np.flatnonzero(lab[ix]==j) for j in range(count)]

def stock(boxes, center, dims):
    """Stops and loose tongues. Each occupies a real rebate, including the ends."""
    v,uv,n,faces=[],[],[],[]
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        for sign in [-1,1]:
            start=len(v)
            for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]:
                p=np.zeros(3)
                p[i]=sign
                n.append(p.copy())
                p[j],p[k]=a,b*sign
                v.append(center+p*dims*.5)
                uv.append([a*dims[j]*.5,b*dims[k]*.5])
            faces.extend(np.array([[0,1,2],[0,2,3]])+start)
    boxes.append((np.asarray(v),n,uv,np.tile([.122,.067,.027,1],(len(v),1)),np.array(faces)))

def build(out, exterior, w, h, reveal=0.):
    name='薄木板门' if exterior else '屋里轻门'
    dw=w-(.86 if exterior else .85)
    dh=h-(1.98 if exterior else 2.06)
    parts={'框':[],'门扇':[]}
    gaps=[.182,.342,.538,.688]
    for part,metal,pivot,a,f in glb(name):
        v=a['POSITION'].astype(float)
        n=a['NORMAL']
        uv=a['TEXCOORD_0'].astype(float)
        color=np.column_stack([a['COLOR_0'],a['TEXCOORD_1'][:,0]])
        # The model stores linear paint values. Pine tint retains its grain variation.
        if exterior and not metal:
            color[:,:3]=color[:,:3]/color[:,:3].mean(0)*[.323,.195,.091]
        old=v.copy()
        for g in groups(v,f):
            mid=v[g].mean(0)
            if part=='框':
                v[g,0]+=np.sign(v[g,0])*dw*.5
                if exterior:
                    if abs(mid[0])>.4 and np.ptp(v[g,1])>1 and np.ptp(v[g,0])<.02:
                        v[g,2]-=.019
                elif reveal:
                    # Wider annex jamb. Move the whole lock side assembly, not its pin.
                    if metal or np.ptp(v[g,2])<.1:
                        if mid[2]<-.04:v[g,2]-=reveal
                    else:
                        v[g,2]-=(v[g,2]<-.06)*reveal
            elif exterior and not metal:
                if np.ptp(v[g,1])>1.8:
                    # Five different board widths. Keep four 3.5 mm seams.
                    rank=np.searchsorted(gaps,mid[0])
                    v[g,0]+=dw*(rank+(v[g,0]>mid[0]).astype(float))/5
                    v[g,2]-=(v[g,2]<-.02)*.018
                else:
                    v[g,0]+=(v[g,0]>.43)*dw
                    v[g,2]-=.018
            else:
                v[g,0]+=(v[g,0]>.425)*dw
                if exterior and metal:
                    v[g,2]-=(v[g,2]<-.028)*.018
            v[g,1]+=(v[g,1]>1.4)*dh
            if not metal:
                # Extend the projected grain at its native metres-per-repeat.
                for axis in range(3):
                    before=old[g,axis]
                    shift=(v[g,axis]-before)
                    if np.ptp(shift)<.001:continue
                    for u in range(2):
                        coeff=np.cov(before,uv[g,u],ddof=0)[0,1]/max(1e-7,np.var(before))
                        uv[g,u]+=np.clip(coeff,-1,1)*shift
        parts[part].append((v,n,uv,color,f))
    if exterior:
        for j,gap in enumerate(gaps,1):
            stock(parts['门扇'],[gap+dw*j/5,h*.5,-.033],[.025,h-.031,.012])
        # Tuck the planted stops behind the boards, clear of ironwork.
        for y in [.013,h-.001]:
            stock(parts['框'],[0,y,-.059],[w+.004,.042,.022])
        stock(parts['门扇'],[w*.5,.018,-.033],[w-.008,.024,.016])
    else:
        stock(parts['框'],[0,h-.003,-.064-reveal],[w+.002,.032,.025])
    for part,geometries in parts.items():
        faces=[]
        base=0
        for v,n,uv,c,f in geometries:
            faces.append(f.astype(np.int32)[:,[0,2,1]]+base)
            base+=len(v)
        out.write(struct.pack('<II',base,3*sum(map(len,faces))))
        for values in list(zip(*geometries))[:4]:
            out.write(np.vstack(values).astype('<f4').tobytes())
        out.write(np.vstack(faces).astype('<i4').tobytes())

def casing(out,w,h):
    """Mitred pine weather strip covers the former flat limewash edging."""
    contour=np.asarray([[.018,.043],[.018,.067],[.023,.074],[.036,.074],
        [.039,.071],[.039,.068],[.084,.068],[.085,.072],[.091,.077],
        [.098,.077],[.104,.071],[.104,.043]])
    v,n,uv,c,f=[],[],[],[],[]
    def band(a,b,shade,top):
        pts=np.array([a[0],a[1],b[1],b[0]])
        direction=pts[1]-pts[0]
        normal=np.cross(direction,pts[3]-pts[0])
        normal/=np.linalg.norm(normal)
        f.extend(np.asarray([[0,2,1],[0,3,2]])+len(v))
        v.extend(pts)
        n.extend([normal]*4)
        uv.extend(pts[:,[0,1]] if top else pts[:,[1,0]])
        c.extend([[.226*shade,.123*shade,.055*shade,1.]]*4)
    def top(p):
        a,z=p
        return [[-w/2-a,h+a,z],[w/2+a,h+a,z]]
    for i,(a,b) in enumerate(zip(contour,np.roll(contour,-1,axis=0))):
        shade=.6 if i in (3,4) else 1.
        band(top(a),top(b),shade,True)
        for s in (-1,1):
            def side(p):
                q,z=p
                return [[s*(w/2+q),h+q,z],[s*(w/2+q),.011,z]][::s]
            band(side(a),side(b),shade*.96,False)
    out.write(struct.pack('<II',len(v),3*len(f)))
    for a in [v,n,uv,c]:out.write(np.asarray(a,dtype='<f4').tobytes())
    out.write(np.asarray(f,dtype='<i4').tobytes())

def sheaf(out):
    """House 11093: three twisted bundles and eighteen wheat heads on a peg."""
    v,n,c,f=[],[],[],[]
    def tube(path,radius,color,steps=5):
        path=np.asarray(path)
        direction=np.gradient(path,axis=0)
        direction/=np.linalg.norm(direction,axis=1)[:,None]
        guide=[0.,1.,0.] if abs(direction[0,2])>.8 else [0.,0.,1.]
        side=np.cross(direction,guide)
        side/=np.linalg.norm(side,axis=1)[:,None]
        up=np.cross(direction,side)
        base=len(v)
        for i,centre in enumerate(path):
            for j in range(steps):
                a=2*np.pi*j/steps
                radial=side[i]*np.cos(a)+up[i]*np.sin(a)
                v.append(centre+radius[i]*radial)
                n.append(radial)
                c.append([*color,1.])
                if not i:continue
                l=base+(i-1)*steps+j
                r=base+(i-1)*steps+(j+1)%steps
                f.extend([[l,l+steps,r],[r,l+steps,r+steps]])
    gold=np.array([.76,.40,.083])
    straw=np.array([.49,.22,.049])
    origin=np.array([.516,1.474,-.096])
    for braid in range(3):
        t=np.linspace(0,np.pi*2,145)
        phase=12*t+braid*2*np.pi/3
        r=.177+.009*np.sin(phase)
        points=np.column_stack((r*np.cos(t),r*np.sin(t),.009*np.cos(phase)))+origin
        tube(points,[.010]*len(points),straw*(.84+braid*.16))
    for i,t in enumerate(np.arange(18)*np.pi/9):
        u=np.array([np.cos(t),np.sin(t),0.])
        axis=np.array([-u[1],u[0],0.])
        root=origin+(.178+.005*np.sin(i*2.4))*u-axis*.042-[0.,0.,.015]
        tube([root-.017*axis,root+.076*axis+.012*u],
             [.003,.0015],straw)
        for j in range(8):
            s=(1 if j%2 else -1)
            centre=root+(.007+j*.0078)*axis+j*.0012*u
            tip=centre+.020*axis+s*.010*u-[0.,0.,.006]
            tube([centre,(centre+tip)/2,tip],[.002,.006,.0005],gold*(1+.11*np.sin(i*9+j*1.72)))
    # Nail through the upper ledge, cord over its shank and each side of the twist.
    tube([[.516,1.81,-z] for z in [.067,.119,.121,.127,.13]],
         [.004,.004,.011,.011,.008],[.073,.048,.029],10)
    for side in [-1,1]:
        tube([[.516,1.814,-.109],[.516+side*.006,1.81,-.109],
              [.516+side*.070,1.636,-.114],[.516+side*.069,1.622,-.104],
              [.516+side*.069,1.631,-.087]],
             [.0035]*5,[.39,.19,.058],6)
    # Closed plait with the two tails tucked under the bottom sheaf.
    tube([[.516,1.320,-.103],[.515,1.304,-.121],[.512,1.282,-.111],
          [.514,1.280,-.091],[.516,1.324,-.087]], [.009]*5,[.34,.044,.024],8)
    extent=np.ptp(np.asarray(v)[:,:2],axis=0)
    print('11093 wheat width',extent[0])
    assert .391<extent[0]<.411
    out.write(struct.pack('<II',len(v),3*len(f)))
    for a in [v,n,np.asarray(v)[:,:2],c]:out.write(np.asarray(a,dtype='<f4').tobytes())
    out.write(np.asarray(f,dtype='<i4').tobytes())

if __name__=='__main__':
    with pathlib.Path('game/terrain/entries/crafted/parts.bin').open('wb') as out:
        build(out,True,1.032,2.09)
        build(out,True,.832,2.04)
        build(out,False,.925,2.13)
        build(out,False,1.075,2.13)
        build(out,False,.925,2.13,.28)
        casing(out,1.10,2.15)
        casing(out,.90,2.10)
        sheaf(out)
