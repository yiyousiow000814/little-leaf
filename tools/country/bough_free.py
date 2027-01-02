"""Local shells for the 61 open-air dwellings in #740's elder tree."""
from collections import Counter
import csv
from math import ceil, cos, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np
import shapely as sh
from bough_mesh import Pages, source

REPORT = Path(__file__).resolve().parents[2]/'docs/design/godot3d/homes/free15'
UP = np.array([0.,0.,1.])
WOOD = np.array([104,67,47])
VIN = np.array([126,136,60])


def rgb(hexcode):
    return np.array(list(bytes.fromhex(hexcode.lstrip('#'))),float)


def unit(v):
    return v/max(np.linalg.norm(v),1e-8)


def at(p,z):
    return np.array([p[0],p[1],z])


class Shell:
    def __init__(self,h):
        self.h = h
        self.w = h['外观']
        self.seed = Random(h['编号'])
        self.leaves = [.83*rgb(c)+.17*VIN for c in self.w['叶色']]
        self.planks = list(map(rgb,self.w['墙色']))
        self.damage = self.w.get('坏掉的','')
        self.buffer = {False: [[],[],[]], True:[[],[],[]]}
        self.notes = Counter()

    def poly(self,vs,col,solid=False,light=False):
        verts,faces,colors = self.buffer[solid]
        k=len(verts)
        verts.extend(vs)
        colors.extend([(*col,255 if light else 0)]*len(vs))
        faces.extend((k,k+i,k+i+1) for i in range(1,len(vs)-1))

    def stick(self,a,b,r,col=WOOD,n=5,cap=False):
        axis=unit(b-a)
        u=unit(np.cross(axis,UP if abs(axis[2])<.9 else [0,1.,0]))
        v=np.cross(axis,u)
        ring=[r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)]
        for i,d in enumerate(ring):
            e=ring[i-1]
            self.poly([a+e,a+d,b+d,b+e],col*(.96+.045*(i%3)))
        if cap:
            self.poly([a+x for x in reversed(ring)],col*.89)
            self.poly([b+x for x in ring],col*1.1)

    def opening(self,q,f):
        door=q.get('种')=='大门'
        a=radians(q['朝']+(180 if door else 0))
        out=np.array([cos(a),sin(a),0.])
        right=np.array([-out[1],out[0],0.])
        p=at(q['中'],f['底']+q.get('底',0))
        w=q['宽']/2
        z=q['高']
        return p,right,out,w,z

    def walls(self,b,f,ops,inner):
        # Split both measured contours where the projected jambs meet each
        # wall segment. Keep the real door void clear down to the deck.
        ring=sh.Polygon(f['里面的边'] if inner else b['边'])
        ring=sh.orient_polygons(ring,exterior_cw=inner)
        pts=np.asarray(ring.exterior.coords)
        gx,gy,cx,cy=b.get('墙顶斜',[0,0,0,0])
        h0=b['底']
        color=self.planks if b['层']==1 else self.planks[::-1]
        woven=b['墙']=='编枝'
        vertical=b['墙']=='竖木片'
        # Blend sun-bleached outer wood towards this house's own two
        # pigments. Keep the alternating weave without a checkerboard.
        color=[.56*np.mean(color,axis=0)+.44*c for c in color]
        stride=0
        since_post=0
        for a,c in zip(pts,pts[1:]):
            axis=c-a
            length=np.linalg.norm(axis)
            if length<.0001: continue
            n=at([axis[1],-axis[0]],0)/length
            t0=h0+b['墙高']+gx*(a[0]-cx)+gy*(a[1]-cy)
            t1=t0+gx*axis[0]+gy*axis[1]
            holes=[]
            for p,right,out,w,z in ops:
                if float(out@n)*(-1 if inner else 1)<.37: continue
                l=right[:2]
                u=(a-p[:2])@l
                delta=axis@l
                low,high=sorted(((-w-u)/delta,(w-u)/delta))
                left,right_e=max(0.,low),min(1.,high)
                if right_e<=left or abs((a+axis*(left+right_e)*.5-p[:2])@out[:2])>.63:continue
                holes.append((left,right_e,p[2],p[2]+z))
            since_post+=length
            if since_post>1.35 and not inner and not any(q[1]>.79 for q in holes):
                d=at(c,h0)+n*.024
                a1=at(c,t1-.07)+n*.03
                mid=(a1+d)/2.+n*self.seed.uniform(.019,.049)
                self.stick(d,mid,.072,WOOD*1.14)
                self.stick(mid,a1,.064,WOOD*1.12)
                self.stick(a1-UP*.098,a1-UP*.032,.078,VIN)
                since_post=0
            count=1 if inner or not (vertical or woven) else ceil(length/(.61 if woven else .27))
            spans=sorted({0.,1.,*(x for row in holes for x in row[:2]),
                          *((j+self.seed.uniform(-.08,.08))/count for j in range(1,count))})
            for left,right_e in zip(spans,spans[1:]):
                if (right_e-left)*length<.0002:continue
                step=(left+right_e)*.5
                opened=[q for q in holes if q[0]<step<q[1]]
                tl=t0+(t1-t0)*left
                tr=t0+(t1-t0)*right_e
                levels=max(tl,tr)
                bands=1 if inner or vertical else ceil(b['墙高']/(.176 if woven else .225))
                divs=sorted({h0,levels,*(z for q in opened for z in q[2:] if z<levels),
                             *(h0+b['墙高']*j/bands for j in range(1,bands) if h0+b['墙高']*j/bands<levels)})
                for j,(lo,hi) in enumerate(zip(divs,divs[1:])):
                    if hi-lo<.0001 or any(q[2]<=(lo+hi)*.5<=q[3] for q in opened):continue
                    u=a+left*axis
                    v=a+right_e*axis
                    corners=[at(u,min(lo,tl)),at(v,min(lo,tr)),at(v,min(hi,tr)),at(u,min(hi,tl))]
                    if inner:
                        self.poly(corners,rgb(self.h['里面的颜色']['编枝墙'])*.92,True)
                        continue
                    tone=color[(stride+j)%2]*self.seed.uniform(.96,1.035)
                    if '前墙' in self.damage and not self.notes['repair'] and n[1]<-.8:
                        tone=color[0]*1.16
                        self.notes['repair']=1
                    if woven:
                        # Alternate the relief of the interlaced willow.
                        self.poly(corners,tone*((.988,1.02)[(stride+j)%2]),True)
                    else:
                        self.poly(corners,tone,True)
                stride+=1

    def fittings(self,q,f):
        p,u,v,w,h=self.opening(q,f)
        door=q.get('种')=='大门'
        store=q.get('样')=='店窗'
        R=self.seed
        def pt(x,z,y=.245):
            return p+x*u+z*UP+y*v
        # Pair the inner liner to the outer jamb. Timber around the
        # opening lies outside its clear width, not in the passage.
        for sign in [-1,1]:
            x=w*sign
            self.poly([pt(x,0,-.12),pt(x,0),pt(x,h),pt(x,h,-.12)],WOOD)
            r=.092 if door else .052
            k=(w+.78*r)*sign
            self.stick(pt(k,0),pt(k,h+.044),r,WOOD*R.uniform(.91,1.08),7 if door else 5)
            if door:
                for z in (.19,h-.16,h-.11):
                    self.stick(pt(k,z),pt(k,z+.037),r*1.12,VIN,7)
                if '柱子裂' in self.damage and sign>0:
                    for j in range(4):
                        self.stick(pt(k,1.18+j*.043),pt(k,1.21+j*.043),r*1.13,VIN,7)
        for z in ([h] if door else [0,h]):
            self.poly([pt(-w,z,-.12),pt(w,z,-.12),pt(w,z),pt(-w,z)],WOOD*.87)
            self.stick(pt(-w-.09,z+.034),pt(w+.09,z+.034),.072 if door else .052,WOOD,6,True)
        if door:
            self.notes['doors']+=1
            return
        self.notes['windows']+=1
        if store:
            self.notes['stall']+=1
            self.sill(pt,w,.38)
            for j in range(5):
                x=(j-2)*.307
                col=[np.array(c) for c in [(178,103,66),(170,113,68),(183,160,95),(119,152,122),(68,136,121)]][j]
                if self.h['架子上']=='cloth':
                    for l in range(3):
                        self.stick(pt(x-.127,.055+l*.069,.37),pt(x+.127,.055+l*.069,.37),
                                   .063,col*(.9+.095*l),5,True)
                else:
                    self.stick(pt(x,.0,.37),pt(x,.153,.37),.092,col,8,True)
                    self.stick(pt(x,.152,.37),pt(x,.18,.37),.097,WOOD*1.3,8,True)
            return
        active=R.random()<.65
        self.poly([pt(-w,0,.137),pt(w,0,.137),pt(w,h,.137),pt(-w,h,.137)],
                  np.array([221,168,93]) if active else np.array([78,93,81]),True,active)
        self.notes['light']+=int(active)
        n=max(2,round(2*w/.45))
        for j in range(1,n):
            x=w*(2*j/n-1)
            self.stick(pt(x,0,.22),pt(x+R.uniform(-.018,.018),h,.22),.023,WOOD*1.12,4)
        mid=h*R.uniform(.47,.63)
        self.stick(pt(-w,mid,.21),pt(w,mid+.012,.21),.023,WOOD*1.09,4)
        if '树皮补' in self.damage and not self.notes['patch']:
            self.poly([pt(-w,0,.171),pt(-w+2*w/n,0,.171),pt(-w+2*w/n,mid,.171),pt(-w,mid,.171)],WOOD)
            self.notes['patch']=1
        if '木窗板' in q:
            s=-1 if q['木窗板']=='左' else 1
            drop=.134 if '窗板掉' in self.damage and not self.notes['hang'] else 0.
            self.notes['hang']+=int(drop>0)
            for j in range(3):
                x=s*(w+.082+.084*j)
                y=x+.082*s
                self.poly([pt(x,-drop,.293),pt(y,-drop,.293),pt(y,h-drop,.293),pt(x,h-drop,.293)],
                          self.planks[j%2]*.83)
            for z in [.17,h-.145]:
                self.stick(pt(s*(w+.045),z,.301),pt(s*(w+.36),z-drop,.301),.028,VIN if drop else WOOD,4)
            self.notes['shutters']+=1
        if q.get('窗台'):
            self.sill(pt,w,.248)
            for x in [-w*.53,w*.53]:
                self.stick(pt(x,0,.359),pt(x,.132,.359),.084,self.planks[1]*.84,6,True)
                for j in range(5):
                    a=j*2.39
                    r=pt(x,.129,.359)
                    tip=r+UP*R.uniform(.123,.238)+.125*(u*cos(a)+v*sin(a))
                    d=.046*(u*sin(a)-v*cos(a))
                    m=r*.46+tip*.54+UP*.042
                    self.poly([r,m-d,tip,m+d],self.leaves[j%3])
            self.notes['sills']+=1

    def sill(self,pt,w,depth):
        self.poly([pt(-w-.04,0,.08),pt(-w-.04,0,.22+depth),
                   pt(w+.04,0,.22+depth),pt(w+.04,0,.08)],self.planks[0])
        self.stick(pt(-w-.06,-.026,.22+depth),pt(w+.06,-.026,.22+depth),.035,WOOD,5,True)


    def lamps(self,door):
        p,u,v,w,h=door
        for q in self.w['门灯']:
            c=p+u*q['偏']+v*.455+UP*(q['高']-.13)
            self.stick(c-v*.50+UP*.25,c+UP*.355,.036)
            self.stick(c+UP*.35,c+UP*.132,.019,VIN)
            lit=bool(q['亮'])
            prev=None
            for z,r in ((-.186,.004),(-.06,.114),(.069,.12),(.154,.058),(.166,.018)):
                ring=[c+UP*z+r*(u*cos(j*tau/8)+v*sin(j*tau/8)) for j in range(8)]
                col=VIN if z>.155 else np.array([250,196,92] if lit else [122,85,39])
                if prev:
                    for j in range(8):
                        self.poly([prev[j-1],prev[j],ring[j],ring[j-1]],col*(.89+.05*(j%3)),False,lit and z<.155)
                prev=ring
            self.notes['lantern']+=1
            self.notes['dark']+=int(not lit)

    def awning(self,q,op):
        p,u,v,_,_=op
        p=at(q.get('中',p),0)
        a=q.get('高',q.get('前面高'))
        r=q['宽']*.5
        def point(x,t,z=0):
            return p+u*x+v*q['伸出']*(1-t)+UP*(a*(1-t)+t*q['后面高']+z+.09*(1-(x/r)**2))
        for j in range(7):
            w=r/7
            x=(j-3)*w*2
            m=point(x,.46,.065)
            col=self.leaves[j%3]
            tip=point(x,self.seed.uniform(-.16,-.06),-.035)
            self.poly([tip,point(x+w,.124),point(x+w,1),m],col)
            self.poly([tip,m,point(x-w,1),point(x-w,.124)],col*.91)
            self.poly([m,point(x+w,1),point(x-w,1)],col*.87)
        for x in (-r*.83,r*.83):
            self.stick(point(x,.04),point(x,1,-.58),.044)
        self.notes['awning']+=1

    def terrace(self,b):
        lower=sh.Polygon(b['边'])
        upper=sh.Polygon(self.w['屋身'][1]['边'])
        for tri in sh.constrained_delaunay_triangles(lower-upper.buffer(-.025)).geoms:
            pts=sh.orient_polygons(tri).exterior.coords[:-1]
            self.poly([at(x,b['墙高']+.043) for x in pts],self.leaves[1]*.80,True)
        if '腰檐' not in b:return
        g=b['腰檐']
        edge=lower.exterior
        sign=1 if edge.is_ccw else -1
        def pos(t):
            return np.array(edge.interpolate(t%1,normalized=True).coords[0])
        n=ceil(edge.length*g['长']/.40)
        for row in range(2):
            for j in range(n):
                t=g['从']+(j+.5*row)*g['长']/n
                u=at(unit(pos(t+.01)-pos(t-.01)),0)*sign
                v=np.cross(u,UP)
                p=at(pos(t),b['墙高']-.13)
                base=p+v*(row*.30-.05)-UP*row*.083
                tip=base+v*g['宽']*.62-UP*self.seed.uniform(.122,.194)
                m=(base+tip)/2
                col=self.leaves[(j+row)%3]
                # Fold and bind each outer leaf over the next row.
                vein=m+UP*.065+u*self.seed.uniform(-.062,.062)
                tip+=u*self.seed.uniform(-.072,.072)
                self.poly([tip,m+u*.253,base+u*.161,vein],col)
                self.poly([tip,vein,base-u*.161,m-u*.253],col*.94)
                self.poly([vein,base+u*.161,base-u*.161],col*.90)
        self.notes['belt']+=1

    def roof(self,b):
        edge=sh.orient_polygons(sh.Polygon(b['边']).buffer(b['檐'],quad_segs=2)).exterior
        n=ceil(edge.length/.43)
        x=sh.get_coordinates(sh.line_interpolate_point(edge,np.arange(n)/n,normalized=True))
        gx,gy,cx,cy=b['墙顶斜']
        z=b['底']+b['墙高']-.22+gx*(x[:,0]-cx)+gy*(x[:,1]-cy)
        e=np.column_stack([x,z])
        path=np.array(b['屋脊'])
        line=np.concatenate([np.linspace(a,c,21) for a,c in zip(path,path[1:])])
        nearest=((x[:,None]-line[None,:,:2])**2).sum(2).argmin(1)
        for _ in range(4):
            nearest=(np.roll(nearest,1)+2*nearest+np.roll(nearest,-1))*.25
        ridge=np.array([np.interp(nearest,np.arange(len(line)),c) for c in line.T]).T
        def S(u,t,h=0):
            u%=n
            i=int(u)
            j=(i+1)%n
            f=u-i
            lo=e[i]*(1-f)+e[j]*f
            hi=ridge[i]*(1-f)+ridge[j]*f
            return lo*(1-t)+hi*t+UP*h
        clips=[]
        for q in self.w['托'].get('气根',[]):
            a,c=np.array(q['下']),np.array(q['上'])
            def point(z):
                return (a+(c-a)*np.clip((z-a[2])/(c[2]-a[2]),0,1))[:2]
            bound=sh.LineString([point(z.min()-.27),point(z.max()+.7)]).buffer(q['上头粗']+.036,quad_segs=4)
            if bound.intersects(edge.buffer(.46)):
                clips.append(bound)
        clip=sh.union_all(clips) if clips else None
        if clips:sh.prepare(clip)
        style=b['屋顶做法']
        tones=self.leaves
        if style=='树皮瓦':tones=[WOOD*1.44,WOOD*1.24,WOOD*1.32]
        if style=='厚苔':tones=[VIN*.85,VIN,VIN*1.065]
        def sheet(pts,col):
            if clips and clip.intersects(sh.Polygon(np.array(pts)[:,:2])):
                self.notes['cut']+=1
                for tri in (np.array(pts)[[0,1,2]],np.array(pts)[[0,2,3]]):
                    if sh.Polygon(tri[:,:2]).area<1e-6:continue
                    plane=np.linalg.solve(np.column_stack([tri[:,:2],np.ones(3)]),tri[:,2])
                    for bit in sh.constrained_delaunay_triangles(sh.Polygon(tri[:,:2])-clip).geoms:
                        self.poly([at(p,np.dot([*p,1],plane)) for p in sh.orient_polygons(bit).exterior.coords[:-1]],col)
            else:
                self.poly(pts[:3] if pts[0] is pts[3] else pts,col)
        for i in range(n):
            j=(i+1)%n
            if style=='厚苔' and i%4==0 and (not clips or not clip.intersects(sh.Point(e[i,:2]))):
                # Soft tips root in the moss. Add occasional broken vines.
                p=e[i]-UP*.054
                q=p-UP*self.seed.uniform(.18,.56)
                self.stick(p,q,.017,VIN*.79,4)
                for k in range(3):
                    m=p+(q-p)*(.28+.215*k)
                    d=unit(e[i]-e[j])*(1 if k%2 else -1)
                    tip=m+d*.112-UP*.116
                    self.poly([m,m+d*.101-UP*.03,tip,m-UP*.089],VIN*(1-.095*k))
                for k in range(4):
                    a=k*tau/4+i*.1
                    u=at([cos(a),sin(a)],0)
                    v=np.cross(u,UP)
                    base=p+UP*.041
                    tip=base+u*.18+UP*self.seed.uniform(.113,.268)
                    m=(base+tip)/2+UP*.083
                    self.poly([base,m-v*.049,tip,m+v*.049],VIN*(.89+.069*k))
            sheet([e[i]-.072*UP,e[j]-.072*UP,ridge[j]-.072*UP,ridge[i]-.072*UP],tones[i%3]*.74)
            sheet([e[i]-.143*UP,e[j]-.143*UP,e[j]-.071*UP,e[i]-.071*UP],WOOD*.86)
        for a,c in zip(path,path[1:]):
            self.stick(a,c,.123,WOOD,7,True)
        # Seal the irregular eave all the way to the angled wall cap.
        wall=sh.Polygon(b['边'])
        # The underside is a continuous lining. Without it a sightline at the
        # gable can pass between the slanted top plate and the roof fan.
        for tri in sh.constrained_delaunay_triangles(wall.buffer(-.045,quad_segs=2)).geoms:
            layer=[at([x,y],b['底']+b['墙高']-.022+gx*(x-cx)+gy*(y-cy))
                   for x,y in tri.exterior.coords[:-1]]
            self.poly(layer,np.array([181.,142.,94.]))
        for tri in sh.constrained_delaunay_triangles(sh.Polygon(edge)-wall.buffer(-.045,quad_segs=2)).geoms:
            pts=[]
            for x,y in sh.orient_polygons(tri).exterior.coords[:-1]:
                d=0. if wall.covers(sh.Point(x,y)) else 1.
                pts.append(at([x,y],b['底']+b['墙高']-.022-.34*d+gx*(x-cx)+gy*(y-cy)))
            sheet([pts[0],pts[1],pts[2],pts[0]],WOOD*.965)
        for a,c in ((path[0],path[1]),(path[-1],path[-2])):
            d=unit(at(a-c,0))
            for k in range(5):
                t=k*.46
                y=a+.48*sin(t)*d+UP*.39*(1-cos(t))
                x=a+.48*sin(t+.46)*d+UP*.39*(1-cos(t+.46))
                self.stick(y,x,.095-.011*k,WOOD,6,k==4)
        rows=b['叶子几排']
        R=self.seed
        for r in range(rows):
            m=max(5,int(edge.length*(1-.62*r/rows)/.62))
            for j in range(m):
                u=n*(j+.5*(r%2)+R.uniform(-.095,.095))/m
                w=n/m*R.uniform(.62,.77)
                start=(r-R.uniform(.03,.37))/rows
                end=min(1,(r+1.32)/rows)
                def leaf(s,t,h):
                    return S(u+w*s,start+t*(end-start),h)
                half=.08 if style=='叶瓦' else .8 if style=='树皮瓦' else .54
                pts=[leaf(-half,0,0),leaf(half,0,.008),leaf(1,.39,.052),
                     leaf(.68,1,.012),leaf(-.68,1,.014),leaf(-1,.39,.05)]
                if clips and clip.intersects(sh.Polygon(np.array(pts)[:,:2])):continue
                mid=leaf(0,.52,R.uniform(.083,.163) if style!='厚苔' else .218)
                col=tones[R.randrange(len(tones))]*R.uniform(.965,1.058)
                for i,p in enumerate(pts):
                    self.poly([pts[i-1],p,mid],col*(.90 if i in (0,5) else 1.028))
                self.notes['tiles']+=1
        self.notes[style]+=1

    def generate(self,pages):
        for b,f in zip(self.w['屋身'],self.h['里面'],strict=True):
            qs=[q for q in f['门'] if q['种']=='大门']+f['窗']
            ops=[self.opening(q,f) for q in qs]
            for inner in (False,True):
                self.walls(b,f,ops,inner)
            for q,op in zip(qs,ops):
                self.fittings(q,f)
                if q.get('种')=='大门':
                    door=op
                    self.lamps(op)
                    if '门檐' in self.w:self.awning(self.w['门檐'],op)
                if q.get('样')=='店窗' and '店檐' in self.w:
                    self.awning(self.w['店檐'],op)
            if '屋脊' in b:
                self.roof(b)
            else:
                self.terrace(b)
        assert self.notes['doors']==1
        loc=self.h['位置']
        mat=np.array([loc['往右'],loc['往屋里']])
        for solid,(verts,faces,colors) in self.buffer.items():
            v=np.array(verts)
            t=np.array(faces)
            if solid:
                p,u,n,w,h=door
                d=(v-p)@np.stack((u,n,UP)).T
                lo=d[t].min(1)
                hi=d[t].max(1)
                hits=((lo<[.34,.40,1.89])&(hi>[-.34,-.40,.02])).all(1)
                self.notes['blocked']=int(hits.sum())
            v[:,:2]=v[:,:2]@mat+loc['门面正中']
            v[:,2]+=loc['一楼地板海拔']
            pages.add(v,t,colors,solid)
            self.notes['tris']+=len(faces)
        return self.notes


def bake():
    pages=Pages('free')
    rows=[]
    stats=Counter()
    for category in ('住家','公共屋子','店'):
        for h in source('屋子/房子/'+category+'.json'):
            if h['木洞']:continue
            notes=Shell(h).generate(pages)
            stats.update(notes)
            rows.append(dict(id=h['编号'],name=h['名字'],x=h['位置']['门面正中'][0],
                             y=h['位置']['门面正中'][1],z=h['位置']['一楼地板海拔'],
                             levels=h['层数'],roof=h['外观']['屋身'][-1]['屋顶做法'],
                             damage=h['外观'].get('坏掉的',''),**notes))
    print(stats,flush=True)
    assert len(rows)==61 and stats['blocked']==0 and stats['windows']==577
    REPORT.mkdir(parents=True,exist_ok=True)
    with (REPORT/'shells.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,lineterminator='\n',fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)
    pages.save()


if __name__=='__main__':
    bake()
