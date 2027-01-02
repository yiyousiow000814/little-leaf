from pathlib import Path
import csv
import struct
import json
import subprocess
from collections import Counter
import numpy as np
import shapely as sh
from bough_mesh import Pages

BASE=Path(__file__).resolve().parents[2]
REPORT=BASE/'docs/design/godot3d/homes/round22/joists'
UP=np.array([0.,0.,1.])
TAU=np.pi*2


REVISION='37e10e893787820e1b5db0454df545f44c68767a'

def source(path):
    name=REVISION+':docs/design/world/codex/精灵森林/古树/'+path
    return json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',name]))


def bearings(uid,data,tr,audit):
    """Survey all finite crossings. Evaluate the specified support planes,
    not just the infinite extensions of the axes."""
    mains=data.get('大梁',[])
    spans=data.get('小梁',[])
    sizes=data.get('小梁粗',[])
    assert len(spans)==len(sizes)
    cuts=[[] for _ in mains]
    for j,((a,b),r) in enumerate(zip(spans,sizes),1):
        p,q=tr(a),tr(b)
        assert abs(a[2]+r+.14)<1.e-6 and abs(a[2]-b[2])<1.e-6
        line=sh.LineString([a[:2],b[:2]])
        margin=min(line.distance(sh.Point(t['下'][:2]))-t['粗']-r for t in data['气根'])
        assert margin>=-.05,(uid,j,margin)
        supports=[]
        for i,beam in enumerate(mains):
            chord=sh.LineString([beam['从'][:2],beam['到'][:2]])
            if not line.crosses(chord):continue
            depth=round(beam['从'][2]+beam['粗']-a[2]+r,4)
            assert abs(depth-2*(r-.11))<1.e-6
            center=tr([*line.intersection(chord).coords[0],a[2]-r])
            supports.append(i+1)
            cuts[i].append((center,p,q,r,depth))
        assert len(supports)>=2,(uid,j,supports)
        audit.append([uid,j,*np.round(p,4),*np.round(q,4),r,len(supports),' '.join(map(str,supports)),round(2*(r-.11),3),round(margin,4)])
    return cuts


def saddles(p,q,bearings):
    # Add stations at the facets of the upper log, including the exact seat.
    length=np.linalg.norm(q-p)
    axis=(q-p)/length
    samples=[0.,.025,length-.025,length]
    cuts=[]
    for contact,a,b,r,depth in bearings:
        if not depth:continue
        normal=unit(np.cross(b-a,UP))
        width=r/abs(axis@normal)
        middle=(contact-p)@axis
        samples.extend(middle+width*np.sin(np.linspace(-np.pi/2,np.pi/2,9)))
        cuts.append((a,normal,r))
    return np.unique(np.clip(samples,0,length))/length,cuts


def notch(points,colors,cuts):
    # Piecewise-linear lower envelope of the 16-sided joist. The crown of
    # the main beam is carved down to that envelope, leaving the underside.
    angle=np.linspace(-np.pi/2,np.pi/2,9)
    for axis,normal,r in cuts:
        signed=(points-axis)@normal
        lower=axis[2]-r*np.interp(signed/r,np.sin(angle),np.cos(angle))
        take=points[:,2]>lower+1.e-7
        points[take,2]=lower[take]
        colors[take]*=[1.13,1.12,1.06]


def unit(x):
    return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))


class Timber:
    """Trace supports against the same indexed LOD0 triangles used in game."""
    def __init__(self):
        with (BASE/'game/terrain/elder/trunk0.bin').open('rb') as fp:
            chunks=[fp.read(struct.unpack('<I',fp.read(4))[0]) for _ in range(4)]
        verts=np.frombuffer(chunks[0],'<f4').reshape(-1,3)[:,[0,2,1]].astype(float)
        self.faces=verts[np.frombuffer(chunks[3],'<i4').reshape(-1,3)]
        self.tree=sh.STRtree(sh.box(*self.faces.min(1)[:,:2].T,*self.faces.max(1)[:,:2].T))

    def trace(self,origin,direction,limit=70.):
        # Moller-Trumbore. Vertical rays can coincide with tile corners.
        top=origin+direction*limit
        ids=self.tree.query(sh.box(*np.minimum(origin,top)[:2]-.01,*np.maximum(origin,top)[:2]+.01))
        a,b,c=self.faces[ids].transpose(1,0,2)
        p=np.cross(direction,c-a)
        det=((b-a)*p).sum(1)
        q=np.cross(origin-a,b-a)
        with np.errstate(divide='ignore',invalid='ignore'):
            u=(p*(origin-a)).sum(1)/det
            v=(q*direction).sum(1)/det
            t=(q*(c-a)).sum(1)/det
            take=(abs(det)>1.e-9)&(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)&(t>=0)&(t<limit)
        return np.sort(t[take])


def frame(home):
    s=home['位置']
    o=np.array([*s['门面正中'],s['一楼地板海拔']])
    basis=np.eye(3)
    basis[:2,:2]=[s['往右'],s['往屋里']]
    return lambda p:np.asarray(p)@basis+o

def ring_faces(n,m):
    s=np.arange((m-1)*n)
    t=s+(s%n<n-1)*n-n+1
    return np.vstack((np.column_stack((s,t,t+n)),np.column_stack((s,t+n,s+n))))


class Carving:
    def __init__(self,pages):
        self.pages=pages
        self.count=Counter()

    def send(self,xyz,tri,color,part,solid=True):
        assert np.isfinite(xyz).all()
        self.count[part]+=len(tri)
        self.pages.add(xyz,np.asarray(tri,dtype=np.int32),np.clip(color,0,255),solid=solid)

    def cylinder(self,p,q,r,part,rng,seats=()):
        # A chamfered edge and alternating end grain, without stacked coplanar discs.
        main=part=='beam'
        leg=part=='leg'
        n=9 if leg else 16
        axis=unit(q-p)
        ex=unit(np.cross(axis,[1,0,0] if leg else UP))
        ey=np.cross(axis,ex)
        ang=np.arange(n)*TAU/n
        phase=rng.uniform(0,TAU)
        ring=np.cos(ang)[:,None]*ex+np.sin(ang)[:,None]*ey
        grain=1.+.025*np.sin(3*ang+phase)+.02*np.cos(5*ang)
        shaft=ring*grain[:,None]*r if leg else ring*r
        warm=np.array([135.,83.,51.])+rng.uniform(-11,12)
        stripe=(.93+.08*np.cos(ang*4+phase)+.07*np.sin(ang*2+phase))
        if main:
            xs,cuts=saddles(p,q,seats)
            widths=[.90]+[1.]*(len(xs)-2)+[.90]
        elif leg:
            xs=[0,.28,.77,1.]
            widths=[.84,.91,1.,1.11]
        else:
            xs=[0,1.]
            widths=[1.,1.]
        verts=[]; colors=[]
        for i,(x,w) in enumerate(zip(xs,widths)):
            verts.extend(p+(q-p)*x+shaft*w)
            colors.extend(warm*stripe[:,None]*(.87 if i in (0,len(xs)-1) else 1.))
        if main:
            points=np.array(verts); tints=np.array(colors)
            notch(points,tints,cuts)
            verts=list(points); colors=list(tints)
        tris=ring_faces(n,len(xs)).tolist()
        for sign,center,idx in [(-1,p,0),(1,q,(len(xs)-1)*n)]:
            # Separate cut normals at the end cap and break the ring widths.
            steps=[(.90,1.),(.75,.88),(.65,1.02),(.39,.77),(.30,.98)] if main else [(1.,.85)]
            base=len(verts)
            for j,(width,tint) in enumerate(steps):
                wobble=1.+.075*np.sin(3*ang+phase+j)
                verts.extend(verts[idx:idx+n] if not j else center+shaft*(wobble*width)[:,None])
                colors.extend(np.array([207.,150.,90.])*tint*(.96+.03*np.sin(ang))[:,None])
            edge=ring_faces(n,len(steps))+base
            tip=len(verts)
            verts.append(center)
            colors.append([144.,82.,37.])
            cap=[[tip,tip-n+i,tip-n+(i+1)%n] for i in range(n)]
            faces=np.vstack((edge,cap)).astype(int)
            tris.extend(faces if sign>0 else faces[:,::-1])
        self.send(np.array(verts),tris,np.array(colors),part)

    def grip(self,p,beam,r,rb,count,rng,axis):
        # A pair of toes crosses under the beam and grows back into the stem.
        side=np.cross(UP,beam)
        for slot in ([-.53,.53] if count==2 else [-.76,0,.76]):
            radius=r*(.47 if count==2 else .385)
            g=rb+.69*radius
            a=np.linspace(-np.pi,0,9)
            x=np.r_[-r*.1,-r*.43,-g*.86,g*np.cos(a),g*.86,r*.43,r*.1]
            z=np.r_[rb+.73,rb+.51,rb*.89,g*np.sin(a),rb*.89,rb+.51,rb+.73]
            rsize=radius*np.r_[.36,.86,.99,np.ones(len(a)),.97,.84,.35]
            offset=slot*r*np.r_[.18,.53,.9,np.ones(len(a)),.9,.53,.18]
            pts=p+beam*offset[:,None]+side*x[:,None]+UP*z[:,None]
            pts+=np.clip(z/rb,0,1)[:,None]*(axis/axis[2]-UP)*z[:,None]
            self.tube(pts,rsize,beam,np.array([130.,88.,58.])+rng.uniform(-12,10),'grip',6)

    def tube(self,path,r,side,color,part,n):
        m=len(path)
        axis=unit(np.gradient(path,axis=0))
        ex=unit(np.cross(axis,side))
        ey=np.cross(axis,ex)
        phi=TAU*np.arange(n)/n
        ring=ex[:,None,:]*np.cos(phi)[None,:,None]+ey[:,None,:]*np.sin(phi)[None,:,None]
        pts=path[:,None,:]+ring*np.asarray(r).reshape(-1,1,1)
        shade=(.92+.105*ring[:,:,2]-.09*np.cos(3*phi)[None,:])
        self.send(pts.reshape(-1,3),ring_faces(n,m),shade.reshape(-1,1)*color,part,False)

    def root(self,p,q,t,rng):
        axis=unit(q-p)
        ex=unit(np.cross(axis,[0,1,0]))
        ey=np.cross(axis,ex)
        strands=t['几股']
        turns=np.linalg.norm(q-p)/t['绕一圈']
        n=strands*(7 if strands==2 else 6 if strands==3 else 5)
        # Rotate helical grooves; the load-bearing centre never sways.
        m=max(7,int(np.ceil(turns*10.1))+1)
        step=np.r_[0.,np.linspace(.27/np.linalg.norm(q-p),1,m)]
        phi=TAU*(np.arange(n)[None,:]/n+step[:,None]*turns)+rng.uniform(0,TAU)
        phase=TAU*strands*np.arange(n)/n
        groove=(.5+.5*np.cos(phase))**2
        # Thin lighter fibres on the concave side of one seam.
        fibres=np.zeros(n)
        fibres[1]=1.
        if strands>2:fibres[n//strands+1]=.78
        grain=rng.uniform(-.047,.045,n)
        radius=((1.-step)*t['粗']+step*t['上头粗'])[:,None]
        radius=radius*(1.-.18*groove+grain+.06*fibres)[None,:]
        radius[0]*=.57
        xy=ex*np.cos(phi)[:,:,None]+ey*np.sin(phi)[:,:,None]
        center=p+(q-p)*step[:,None]
        xyz=center[:,None,:]+xy*radius[:,:,None]
        shade=(.97-.55*groove+.27*fibres+grain+.07*np.sin(2.*phi))*(1.-.15*step[:,None]**4)
        brown=np.array([144.,99.,65.])+rng.uniform(-13,14)
        # Close the buried tips, avoiding an open mouth between the split toes.
        tri=ring_faces(n,len(step))
        caps=np.array([[0,i+1,i] for i in range(1,n-1)])
        tri=np.vstack((tri,caps,caps[:,::-1]+m*n))
        self.send(xyz.reshape(-1,3),tri,brown*shade.reshape(-1,1),'root')

    def vine(self,top,t,rng):
        count=max(6,int(t['长']/.43))
        frac=np.linspace(0,1,count+1)
        angle=frac*9+rng.uniform(0,TAU)
        pts=top-frac[:,None]*UP*t['长']
        pts[:,:2]+=np.stack((np.sin(angle),np.cos(angle*.66)),axis=1)*np.minimum(.19,frac[:,None])
        self.tube(pts,t['粗']*(1.-frac*.8),[1.,0,0],np.array([88.,122.,54.]),'vine',4)
        if not t['叶']:return
        # Two lobes around the stem, a folded midrib, and a tapering tip.
        for i in range(1,len(pts)):
            a=angle[i]*.28+np.pi*(i%2)
            long=np.array([np.cos(a),np.sin(a),-.49])
            across=np.cross(UP,long)
            scale=rng.uniform(.17,.24)
            ring=np.array([[0,0,0],[-.17,-.26,0],[.15,-.49,0],[.53,-.32,-.07],[1,0,-.35],[.56,.34,-.06],[.12,.49,0],[-.15,.28,0],[.34,0,.11]])
            v=pts[i]+scale*(ring@np.array([long,across,UP]))
            tri=[[8,j,(j+1)%8] for j in range(8)]
            colors=np.array([132.,178.,69.])*np.array([.63,.84,.94,1.,1.08,.95,.83,.73,1.13])[:,None]
            self.send(v,tri,colors,'leaf',False)

def build():
    pages=Pages('supports.next')
    carve=Carving(pages)
    mesh=Timber()
    samples=[]
    audit=[]
    total=Counter()
    houses=Counter()
    survey={h['编号']:h['气根'] for h in source('屋子/气根.json')['屋']}
    for use in ['公共屋子','店','住家']:
        for home in source('屋子/房子/'+use+'.json'):
            place=home['凹处']
            if place not in ('枝下面','枝背上'):continue
            uid=home['编号']
            rng=np.random.default_rng(uid)
            houses[place]+=1
            tr=frame(home)
            data=home['外观']['托']
            beams={}
            seats=bearings(uid,data,tr,audit)
            for b,contacts in zip(data.get('大梁',[]),seats):
                left,right=tr(b['从']),tr(b['到'])
                carve.cylinder(left,right,b['粗'],'beam',rng,contacts)
                for i in b['挂在']:
                    beams[i]=(left,right,b['粗'])
                total['beam']+=1
            for i,(a,b) in enumerate(data.get('小梁',[]),1):
                left,right=tr(a),tr(b)
                carve.cylinder(left,right,data['小梁粗'][i-1],'joist',rng)
                total['joist']+=1
            for t in data.get('气根',[]):
                bottom,planned=tr(t['下']),tr(t['上'])
                ref=next(r for r in survey[home['凹处编号']] if r['号']==t['号'])
                assert np.max(abs(bottom-ref['底']))<=.00501
                assert np.max(abs(planned-ref['顶']))<=.00501
                left,right,r=beams[t['号']]
                direction=unit(right-left)
                assert np.linalg.norm(np.cross(bottom-left,direction))<.015
                axis=unit(planned-bottom)
                hits=mesh.trace(bottom,axis)
                assert len(hits),(uid,t)
                contact=bottom+hits[0]*axis
                # Grow into the bark, never past an entire branch. Its current
                # rough skin differs from #740's analytic 94% radius.
                start=bottom+axis*(r+.22)
                end=contact+axis*.25
                assert np.dot(end-start,axis)>1.
                carve.root(start,end,t,rng)
                carve.grip(bottom,direction,t['粗'],r,t['几股'],rng,axis)
                total['root']+=1
                samples.append([uid,'root',t['号'],*planned,*contact,*end])
            for i,t in enumerate(data.get('腿',[]),1):
                top,base=tr(t['上']),tr(t['下'])
                if uid==1113 and i==2:
                    # Keep the post under the same floor, inside the north
                    # edge of the lower walk. Trace the shifted foot anew.
                    top[1]-=1.05
                    base[1]-=1.05
                # The foot may need to extend down to a cut made for a landing.
                start=np.r_[base[:2],top[2]+10.]
                hits=mesh.trace(start,-UP,75.)
                assert len(hits),(uid,t)
                contact=start-UP*hits[0]
                end=base.copy()
                end[2]=min(end[2],contact[2]-.09)
                # Preserve both map endpoints in plan when lowering a short leg.
                axis=unit(end-top)
                hits=mesh.trace(top,axis,np.linalg.norm(end-top)+.001)
                assert len(hits),(uid,i,top,end)
                contact=top+axis*hits[0]
                carve.cylinder(top,end,t['粗'],'leg',rng)
                samples.append([uid,'leg',i,*base,*contact,*end])
                total['leg']+=1
                total['buried']+=int(contact[2]>top[2])
            for i,t in enumerate(data.get('细藤',[]),1):
                planned=tr(t['上'])
                start=np.r_[planned[:2],tr([0,0,1])[2]]
                hits=mesh.trace(start,UP)
                assert len(hits),(uid,t)
                contact=start+UP*hits[0]
                # Retain a buried top instead of pulling the tip down
                # through a roof. Only extend the stem into the bark when
                # the authored end would be hanging below the coarse skin.
                top=planned.copy()
                top[2]=max(planned[2],contact[2]+.12)
                length=t['长']+top[2]-planned[2]
                total['inside_bark']+=int(planned[2]-t['长']>=contact[2])
                carve.vine(top,dict(t,长=length),rng)
                samples.append([uid,'vine',i,*planned,*contact,*top])
                total['vine']+=1
    assert houses=={'枝下面':40,'枝背上':21}
    assert [total[k] for k in ('beam','root','joist','leg','vine')]==[108,216,485,147,91]
    print(houses,total,carve.count)
    print('triangles',sum(carve.count.values()))
    REPORT.mkdir(parents=True,exist_ok=True)
    with (REPORT/'contacts.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['home','kind','index','map_x','map_y','map_alt','skin_x','skin_y','skin_alt','end_x','end_y','end_alt'])
        for row in samples:
            writer.writerow([*row[:3],*[round(float(x),4) for x in row[3:]]])
    with (REPORT/'joists.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['home','joist','x1','z1','alt1','x2','z2','alt2','radius','bearings','beams','seat_depth','root_margin'])
        writer.writerows(audit)
    temp=pages.save()
    temp.replace(temp.with_name('supports.bin'))


if __name__=='__main__':
    build()
