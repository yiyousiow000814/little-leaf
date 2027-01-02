"""Compile the occupied shells from Claude's surveyed outlines, in metres."""
from pathlib import Path
import argparse, json, struct, zlib, csv, random
from math import *
import numpy as np
import shapely as sh
from shapely.geometry.polygon import orient
import mesh
from mesh import Frame, rgb, shade
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'game/shell'
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def layer(f,name):
    return f.sub(0,0,key=f.key+'|'+name)
def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def dome(f,row,poly,door,H,color,width):
    # Trace the surveyed perimeter (including lobes). Cut the aperture out of
    # the first ring so the reveal, stained glass and skin share every seam.
    limpet=row['贝壳'].startswith('笠')
    count=24 if limpet else (22 if H>6 else 19)
    n=count*8
    rim=orient(poly,sign=-1).exterior
    L=rim.length
    D=rim.project(sh.Point(door))
    scale=min(1,L/22)
    half=min(L*.189,max(width*.88,L*.134))
    a=min(H*.81,max(2.59,H*.58))
    vent=row['旧编号']==2321
    segments=[i*L/n for i in range(-n//2,n//2)]
    segments=sorted(segments+[-half,half,-width/2,width/2])
    skin=layer(f,'outer')
    lining=layer(f,'nacre')
    glass=layer(f,'glass')
    trim=layer(f,'frame')
    center=poly.representative_point()
    pole=(center.x*.21,center.y*.21)
    if poly.contains(sh.Point(0,0)):pole=(0,0)
    if vent:pole=(0,0)
    top=(asin(sqrt(max(0,1-(.318/5)**2))) if vent else pi/2)
    def arc(t):
        if abs(t)>=half:return .07
        return max(.07,a*sqrt(1-(abs(t)/half)**1.66))
    rings=[]
    for t in segments:
        q=rim.interpolate((D+t)%L)
        x,y=q.x,q.y
        radius=max(.1,hypot(x,y))
        k=t*tau*count/L
        rib=(.5+.5*cos(k))**2
        rise=arc(t)
        mouth=abs(t)<=half
        shift=.024+scale*(.115 if limpet else .178)*rib
        path=[]
        # One common undercut from the jamb to either shoulder, then the
        # convex mantle; short ridges fade into the umbo instead of spikes.
        for j in range(17):
            u=j/16
            v=asin(max(0,(rise-.16)/(H-.16)))
            ang=v+(top-v)*u
            z=.16+(H-.16)*sin(ang)
            if rise<.16:z-=(.16-rise)*(1-u)
            s=cos(ang)
            if limpet:s*=1-.37*(sin(ang)**2)
            s+=(1-s)*(.93 if mouth else 0)*(1-u)**5
            if vent and j==16:s=.32/radius
            if mouth and j==0:s=1
            z2=z-.22*sin(ang)
            def point(depth):
                dr=depth*cos(ang) if j else depth
                return (pole[0]+(x-pole[0])*(s-dr/radius),pole[1]+(y-pole[1])*(s-dr/radius),z if not depth else z2)
            path.append((point(0),point(.216),ang))
        rings.append((t,path,rib,shift,radius))
    for i,(t,p,rib,shift,r) in enumerate(rings):
        t0,b,bro,s0,r0=rings[i-1]
        def relief(pt,d,ang,rad):
            x,y,z=pt
            s=1-d*cos(ang)**2/rad
            return x*s,y*s,z
        def wall(k,j):
            _,line,_,d,rad=rings[k]
            return relief(line[j][0],d,line[j][2],rad)
        def inner(k,j):
            _,line,_,d,rad=rings[k]
            return relief(line[j][1],d,line[j][2],rad)
        for j in range(16):
            k=(j+.5)/16
            dim=1-(rib+bro)*.168*(1-k**4)
            co=shade(color,dim*(.975+.022*sin(k*13+t*.57)))
            skin.q(wall(i,j),wall(i-1,j),wall(i-1,j+1),wall(i,j+1),co,j<8)
            lining.q(inner(i-1,j),inner(i,j),inner(i,j+1),inner(i-1,j+1),'fff1dd')
        A,B,C,E=wall(i-1,0),wall(i,0),inner(i,0),inner(i-1,0)
        lining.q(B,A,E,C,'fff5cf')
        if abs(t)<=half and abs(t0)<=half:
            def lip(k):
                top=mix(wall(k,0),inner(k,0),.74)
                u=segments[k]
                ratio=min(1,max(0,(abs(u)-width*.5)/max(.5,half-width*.5)))
                return mix((u,door[1]-.22,top[2]),top,1-(1-ratio)**2)
            l,rp=lip(i-1),lip(i)
            above=max(abs(t),abs(t0))<=width*.5
            floor=2.15 if above else 0.
            glass.q((*l[:2],floor),(*rp[:2],floor),rp,l,'ffffff',True)
            lining.q(l,rp,C,E,'ebd9b9')
            trim.rod(l,rp,.046,'71432c',n=6)
            if not above:
                trim.rod((*l[:2],.064),(*rp[:2],.064),.071,'946547',n=6)
        else:
            d=(t0+t)/2
            col=shade('b8a789',.91+.068*cos(d*3.37))
            trim.q((*A[:2],-.54),(*B[:2],-.54),B,A,col,True)
            trim.rod(A,B,.102,col,n=7)
    if not vent:
        trim.ball(0,0,H-.078,.155,color,rz=.55,n=12)
    return 2*half,a

def double_door(f,door,width,paint):
    y=door[1]-.22
    jamb=layer(f,'frame')
    for sign in (-1,1):
        x=sign*width*.5
        jamb.b(x,y,1.09,.116,.24,2.18,'654332',True)
        jamb.b(x,y,.104,.15,.27,.208,'79604c')
        jamb.b(x,y,2.106,.167,.31,.086,'c79b64')
        wing=layer(f,'wingR' if sign==1 else 'wingL')
        u=width*.5-.067
        pivot=x-sign*.058
        c=pivot-sign*u*.5
        wing.b(c,y,1.067,u,.068,2.108,paint)
        for i in range(5):
            wing.b(c+u*(i-2)*.196,y+.037,1.07,u*.189,.016,2.07,shade(paint,.97+.04*sin(i*4.8)))
        for z in (.19,.84,1.99):
            wing.b(c,y+.05,z,u,.034,.086,shade(paint,.82))
            wing.b(c,y-.043,z,u,.032,.092,'895539')
        for side in (-1,1):
            wing.ball(c-sign*u*.32,y+side*.083,.99,.048,'c99850',n=9)
        for z in (.31,1.12,1.81):
            jamb.rod((pivot,y-.044,z-.07),(pivot,y-.044,z+.07),.018,'735335')
    jamb.b(0,y,2.164,width+.25,.257,.124,'694534',True)
    jamb.b(0,y,.009,width-.11,.37,.034,'b99d71')

def surface():
    survey=read(OUT/'island.json')
    with (OUT/'island.bin').open('rb') as fp:
        n,m=struct.unpack('<II',fp.read(8))
        grids=np.frombuffer(zlib.decompress(fp.read(m)),'<f4').reshape(survey['size'][1]+1,-1)
    def height(x,y):
        return float(grids[round(y-survey['origin'][1]),round(x-survey['origin'][0])])
    return height

def encode(fp,meta):
    # A bounded stream per building. Compressed RGB per face; keep survey
    # coordinates in float32. Streamed independently of the frozen street data.
    mesh.emit(fp,np.asarray(mesh.collision,dtype='<f4').reshape(-1,3)[:,[0,2,1]].tobytes())
    meta['groups']=[]
    for name,fs in mesh.groups.items():
        if not fs:continue
        t=np.asarray(fs,'<f4')
        v=t[:,:3,[0,2,1]]
        norm=np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
        lengths=np.linalg.norm(norm,axis=1)
        ok=lengths>.0000002
        v=v[ok];norm=norm[ok]/lengths[ok,None]
        if not len(v):continue
        if name.endswith(('|outer','|nacre')):
            flat=v.reshape(-1,3)
            indices=np.unique(np.ascontiguousarray(flat).view('V12').reshape(-1),return_inverse=True)[1]
            accum=np.zeros((indices.max()+1,3))
            np.add.at(accum,indices,np.repeat(norm,3,axis=0))
            smooth=accum[indices]
            smooth/=np.maximum(.00001,np.linalg.norm(smooth,axis=1)[:,None])
            normal=np.repeat(norm,3,axis=0)
            blend=np.where((np.sum(normal*smooth,axis=1)>.48)[:,None],.83,0.)
            normal=normal+(smooth-normal)*blend
            normal/=np.linalg.norm(normal,axis=1)[:,None]
        else:
            normal=np.repeat(norm,3,axis=0)
        assert np.isfinite(v).all()
        mesh.emit(fp,v.tobytes())
        mesh.emit(fp,normal.astype('<f4').tobytes())
        mesh.emit(fp,t[ok,3,:].astype('u1').tobytes())
        meta['groups'].append([name,len(v)])
    mesh.groups.clear()
    mesh.collision.clear()

def compile_island(D,preview=False):
    import conch, round_hall, round_rooms, round_site
    a=read(D/'新平面.json')
    blueprint=read(D/'三间店_贝壳里的家具.json')
    geo={i['properties']['id']:i['properties'] for i in read(D/'地图/房子.geojson')['features']}
    floors={i[0]:i[1] for i in read(D/'地图/房子高度.json')['房子']}
    ground=surface()
    meta=dict(buildings=[],revision='7a9ecf0a',schema=1)
    rows=a['改房子']+a['街上的造型']
    offsets=read(OUT/'island.json')
    legacy={r['id']:r for r in offsets['homes']}
    with (OUT/'pearl.bin').open('wb') as fp:
        for row in rows:
            tower=row.get('名字')=='海螺钟楼'
            n=row.get('旧编号',row.get('房子'))
            id=0 if tower else row.get('Codex编号',13485)
            src=geo[n]
            p=src['parts'][0]
            x,y=(5796.8,15892.75) if tower else (p['x'],p['y'])
            base=2.2 if n==13482 else floors[n]
            # Previously terraced pads stand proud of the new nominal floors.
            if id in (12118,12119):base+=.18
            H=row['顶']
            if n==13482 or tower:
                theta,r=(2.94,3.65) if not tower else (-.65,3.7)
            else:
                dx,dy=src['door']
                theta=atan2(x-dx,dy-y)
                r=hypot(x-dx,y-dy)
            retail=id in (2324,2488,12108)
            key=('Shop' if retail else 'Pearl')+str(id)
            f=Frame(x,y,base,theta,key)
            poly=sh.Polygon([((u-x)*f.c+(v-y)*f.s,(v-y)*f.c-(u-x)*f.s) for u,v in row['边']])
            door=(0,r)
            color=p['color'] if not tower else row['颜色']
            spiral='海螺' in row.get('贝壳','') or tower or n==13482
            width=2.4 if retail else 2.15 if n in (13482,2020) else (1.04 if H<3.4 else 1.3)
            old=legacy.get(id)
            dx,dy,dz=f.at(*door)
            item=dict(id=id,map_id=n,base=base,center=[x,y],angle=theta,height=H,door=[dx,dy],width=width,
                      previous=old['door'] if old else None,vector=[-f.s,f.c],type=row.get('贝壳',row.get('名字')),name=row.get('名字','住家' if '住几个人' in row else '附属棚'))
            if spiral:
                conch.build(f,row,poly,door,H,color,width)
                size=(min(7.,r*1.47),H*.71)
            else:
                if '连' in row['贝壳']:
                    import round_wings
                    size=round_wings.adapt(f,row,poly,door,H,color,width,dome)
                else:
                    size=dome(f,row,poly,door,H,color,width)
            item['size']=size
            if not tower:
                if id!=13485:double_door(f,door,width,legacy[id].get('paint','326e71'))
                if '住几个人' in row:
                    item['interior']=round_rooms.build(f,row,poly,door,H)
                    assert item['interior']['beds']==row['住几个人']
                elif retail:
                    if not preview:
                        import round_shops
                        item['interior']=round_shops.build(f,row,poly,door,H,blueprint)
                else:
                    item['interior']=round_hall.build(f,row,poly,door,H)
                layer(f,'floor' if id==2023 else 'plinth').flat(poly,0.,'c39972' if retail else 'd8c5a6',True)
                # Feather the sill to the actual ground along the new door normal.
                w=width/2+.105
                near=r-.14
                far=r+max(.38,min(1.95,abs(base-ground(dx,dy))*5+.2))
                lz,rz=[(base if n==13482 else ground(*f.at(u,far)[:2]))-base+.026 for u in (-w,w)]
                layer(f,'frame').q((-w,near,.018),(w,near,.018),(w,far,rz),(-w,far,lz),'b69976',True)
                for mode,reach in [('day',min(1.67*r,10)),('night',min(3.85,r))]:
                    z=.027
                    w=size[0]*.68
                    y1=r-.22
                    y2=y1+reach*(-1 if mode=='day' else 1)
                    if mode=='night' and n!=13482:
                        z2=ground(*f.at(0,y2)[:2])-base+.037
                    else:z2=z
                    layer(f,mode).q((-w,y1,z),(w,y1,z),(w,y2,z2),(-w,y2,z2),'ffffff')
            encode(fp,item)
            meta['buildings'].append(item)
        outside=dict(id=-1)
        round_site.pier(Frame(key='Quay'),ground)
        if not preview:
            import round_garden
            outside['garden']=round_garden.build(Frame(key='Reef'),D,ground)
        encode(fp,outside)
        meta['buildings'].append(outside)
    assert sum(it.get('interior',{}).get('beds',0) for it in meta['buildings'])==195
    (OUT/'pearl.json').write_bytes(json.dumps(meta,ensure_ascii=False,indent=1,default=lambda v:v.item()).encode())
    print(len(rows),'buildings,',sum(sum(g[1] for g in b['groups']) for b in meta['buildings']),'faces')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    compile_island(args.source,args.preview)
