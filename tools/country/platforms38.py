"""#740 3.6m platforms. Coordinates (east,south,height), in metres."""
from pathlib import Path
import json,struct,subprocess as sp,zlib,math,collections
import numpy as np
import shapely as sh

REV='3a768287'
T=Path('game/terrain')
DOC=Path('docs/design/godot3d/homes/rail38/platform')
EDGES=json.loads(sp.check_output(['git','-c','gc.auto=0','show',REV+':docs/design/world/codex/共用/火车加宽/月台边.json']))['月台边']
STONE='b8af9c'
SIDE='998677'
YELLOW='ddb053'
JOINT='85786a'
IRON='384744'
ITEMS=collections.defaultdict(dict)
SOIL=collections.defaultdict(dict)
MEAS=[]
LOCAL={}
def packed(b):
    c=zlib.compress(b,8)
    return struct.pack('<II',len(b),len(c))+c

class Work:
    def __init__(self):self.p=[];self.c=[];self.posts=set()
    def tri(self,a,b,c,tone=STONE):
        self.p.append((a,b,c))
        self.c.append([*bytes.fromhex(tone),255] if isinstance(tone,str) else tone)
    def quad(self,a,b,c,d,tone=STONE):
        self.tri(a,b,c,tone);self.tri(a,c,d,tone)
    def rail(self,a,b,w,h,tone=IRON):
        a=np.array(a);b=np.array(b)
        t=b-a
        d=np.array([-t[1],t[0],0])
        d*=.5*w/np.linalg.norm(d)
        z=np.array([0,0,h])
        p=[a-d,b-d,b+d,a+d]
        self.quad(*[v+z for v in p],tone)
        self.quad(*p[::-1],tone)
        for i,q in enumerate(p):
            r=p[i-1];self.quad(r,q,q+z,r+z,tone)
    def balustrade(self,a,b):
        a=np.array(a);b=np.array(b)
        for t in np.linspace(0,1,1+math.ceil(np.linalg.norm(a-b)/1.8)):
            p=a*(1-t)+b*t
            key=tuple(np.round(p,4))
            if key in self.posts:continue
            self.posts.add(key)
            self.rail(p+[-.027,0,-.04],p+[.027,0,-.04],.054,1.038)
        for h in (.25,.61,.97):
            self.rail(a+[0,0,h],b+[0,0,h],.045,.046,IRON if h<.9 else '6c786d')
    def submit(self,path,offset,remove=()):
        p=np.array(self.p,dtype='<f4').reshape(-1,3,3)[:,:,[0,2,1]]
        n=np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        length=np.linalg.norm(n,axis=1)
        valid=length>1e-7
        p=p[valid];n=n[valid]/length[valid,None]
        c=np.array(self.c,dtype='f4').reshape(-1,4)[valid]/255
        ids=([ -1,len(p),-2] if len(p) else [-2])+[int(v) for r in remove for v in r]
        raw=struct.pack('<I',len(ids))+np.array(ids,dtype='<i4').tobytes()
        raw+=p.tobytes()+n.repeat(3,axis=0).tobytes()+c.repeat(3,axis=0).tobytes()
        assert offset not in ITEMS[path]
        ITEMS[path][offset]=packed(raw)

def store():
    data=bytearray()
    info={}
    for path,rows in ITEMS.items():
        info[path]=[]
        for off,val in rows.items():
            info[path].extend([off,len(data)])
            data+=val
    m=json.dumps([{},info],separators=(',',':')).encode()
    save(T/'places/platforms.bin',struct.pack('<I',len(m))+m+data)
    grade=bytearray()
    for page,cells in sorted(SOIL.items()):
        grade+=struct.pack('<16sI',page.encode(),len(cells))
        for pos,h in sorted(cells.items()):grade+=struct.pack('<If',pos,h)
    save(T/'places/platform_grade.bin',grade)
    DOC.mkdir(parents=True,exist_ok=True)
    (DOC/'measure.csv').write_text('station,deck,line,x,z,height,marker_x,marker_z,marker_height\n'+'\n'.join(MEAS)+'\n',encoding='utf-8-sig')

def save(p,b):
    tmp=p.with_suffix('.tmp')
    tmp.write_bytes(b)
    import time
    for trial in range(240):
        try:tmp.replace(p);return
        except PermissionError:time.sleep(.25)
    tmp.replace(p)

def chunk(f):
    n,k=struct.unpack('<II',f.read(8));return zlib.decompress(f.read(k))
def ground():
    with (T/'archipelago.bin').open('rb') as f:
        meta=json.loads(chunk(f));return np.frombuffer(chunk(f),dtype='f4').reshape(meta['rows'],meta['width'])
DEM=ground()
def lower(x,y,h):
    i=(x-3)//768;j=(y-3)//768
    page=f'{i}_{j}.bin'
    cells=SOIL[page]
    u,a=divmod(x-3,6);v,b=divmod(y-3,6)
    h0=((6-a)*((6-b)*DEM[v,u]+b*DEM[v+1,u])+a*((6-b)*DEM[v,u+1]+b*DEM[v+1,u+1]))/36.
    idx=(y-3-j*768)*769+(x-3-i*768)
    if page not in LOCAL:
        tile=T/'atlas'/page
        if tile.exists():
            with tile.open('rb') as f:LOCAL[page]=np.frombuffer(chunk(f),dtype='<f4')
        else:LOCAL[page]=np.zeros(769*769)
    if h0+LOCAL[page][idx]<=h:return
    cells[idx]=min(cells.get(idx,1e6),h-h0)

def parts(slug='leaf',name='town_traffic',station='station'):
    ds=Path('game/town')/slug;info=json.loads((ds/f'{name}.json').read_bytes())
    for i,st in enumerate(info['streams']):
        with (ds/f'{name}{i:02}.bin').open('rb') as f:
            for part,key in st:
                off=f.tell()
                if station and station!=part:
                    for _ in range(4):
                        n,k=struct.unpack('<II',f.read(8));f.seek(k,1)
                    continue
                p,n,c,ix=[np.frombuffer(chunk(f),dtype='<f4') for _ in range(4)]
                yield i,part,key,off,p.reshape(-1,3,3),c.reshape(-1,3,4)

def edge_data(row):
    p=np.asarray(row['边'])
    return p[np.r_[True,np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)>.005]]

def interp(p,z):
    return np.interp(z,p[:,1],p[:,0]),np.interp(z,p[:,1],p[:,2])

def survey(row,sign):
    q=edge_data(row)
    normals=np.gradient(q[:,:2],axis=0)[:,::-1]*[1,-1]
    normals*=sign*np.sign(normals[0,0])/np.linalg.norm(normals,axis=1)[:,None]
    for (x,z,h),(a,b) in zip(q,normals):
        MEAS.append(f"{row['站']},{row['月台']},{row['轨道编号']},{x:.2f},{z:.2f},{h:.2f},{x+a*.6:.4f},{z+b*.6:.4f},{h:.3f}")

def leaf():
    rows=[r for r in EDGES if r['站']=='小叶车站']
    a,b,c,d=[edge_data(r)[::1 if r['边'][0][1]<r['边'][-1][1] else -1] for r in rows]
    for row,sign in zip(rows,[-1,1,-1,1]):survey(row,sign)
    t=Work()
    # The west entrance and existing footbridge retain their survey heights.
    # The boarding apron is lower, with a stepped return and one long ramp.
    stairs=[(7063,7068),(7106,7112),(7157,7163),(7191,7196)]
    end=np.vstack([a,[9321.8,7180.76,65.06],[9321.8,7205.,65.06]])
    def west(z):
        x,h=interp(end,z)
        return [(9311.4,66.37),(9318.28,66.37),(9318.28,h),(x-.74,h),(x-.46,h),(x,h)]
    def mid(z):
        xl,hl=interp(b,z);xr,hr=interp(c,z)
        return [(xl,hl),(xl+.46,hl),(xl+.74,hl),(xl+1.1,hl),(xr-1.1,hr),(xr-.74,hr),(xr-.46,hr),(xr,hr)]
    def rise(x,z):
        s=mid(z)
        return np.interp(x,*np.transpose(s))
    def east(z):
        x,h=interp(d,z)
        r=np.interp(z,[7082.,7089.89,7089.93,7100.77],[9367.43,9369.42,9369.42,9372.])
        return [(x,h),(x+.46,h),(x+.74,h),(x+.87,h),(9357.,65.70),(r,65.70)]
    for fn,lo,hi,curves,marks,j in [
            (west,7060.,7205.,[end],{3:[(7099.48,7102.56),(7180.71,7205)]},7061),
            (mid,7059.03,7205.04,[b,c],{1:[],5:[(7099.45,7102.52)]},7061),
            (east,7082.,7152.55,[d],{1:[(7102.25,7102.95),(7115.,7115.8)]},7083)]:
        zs={lo,hi}
        for curve in curves:zs.update(curve[:,1])
        for holes in marks.values():
            for pair in holes:zs.update(pair)
        if fn==west:
            for l,r in stairs:zs.update((l,r))
            zs.update([7127,7143])
        if fn==east:zs.update([7089.89,7089.93,7100.77,7100.75,7117.04])
        for y in range(j,int(hi),2):zs.update((y-.0125,y+.0125))
        X=sorted(zs)
        def path(z):return [(x,z,h) for x,h in fn(z)]
        for s,e in zip(X,X[1:]):
            pp,qq=path(s),path(e)
            z=(s+e)*.5
            joint=abs((z-j+1)%2-1)<.01251
            for i in range(len(pp)-1):
                col=JOINT if joint else STONE
                if i in marks and not any(l<z<r for l,r in marks[i]):col=YELLOW
                if fn==west and i==1:
                    if any(l<z<r for l,r in stairs):continue
                    col=SIDE
                if fn==east and 7100.75<z<7117.04:
                    # As in forecourts.freight, keep both station 13310 and its steps clear.
                    poly=sh.Polygon([v[:2] for v in (pp[i],pp[i+1],qq[i+1],qq[i])])
                    hole=sh.union_all([sh.box(9355.10,7100.75,9365.04,7117.04),sh.box(9364.74,7107.46,9367.10,7110.34)])
                    for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly-hole)):
                        t.tri(*[(x,y,np.interp(x,*np.transpose(fn(y)))) for x,y in sh.orient_polygons(tri).exterior.coords[:-1]],col)
                else:t.quad(pp[i],pp[i+1],qq[i+1],qq[i],col)
            for l,r in ((qq[0],pp[0]),(pp[-1],qq[-1])):
                t.quad((*l[:2],l[2]-3.42),(*r[:2],r[2]-3.42),r,l,SIDE)
        for z in [lo,hi]:
            points=path(z)
            if z==hi:points.reverse()
            for l,r in zip(points,points[1:]):
                if l[0]!=r[0]:t.quad((*l[:2],l[2]-3.42),(*r[:2],r[2]-3.42),r,l,SIDE)
    t.balustrade((9318.24,7127,66.37),(9318.24,7143,66.37))
    for start,stop in stairs:
        x=9318.28
        for i in range(8):
            for y in [start,stop]:
                h=66.37+(interp(end,y)[1]-66.37)*(i+1)/8
                a0=(x,y,h);a1=(x+.27,y,h)
                d0=(x,y,66.37+(interp(end,y)[1]-66.37)*i/8)
                if y==start:front,forward,prev=a0,a1,d0
                else:
                    t.quad(front,forward,a1,a0,'d0bfa5' if i%2==0 else STONE)
                    t.quad(prev,front,a0,d0,SIDE)
                p1=(*a0[:2],interp(end,y)[1]);p2=(*a1[:2],p1[2])
                if y==start:t.quad(p1,p2,a1,a0,SIDE)
                else:t.quad(p2,p1,a0,a1,SIDE)
            x+=.27
    for v,u in zip([7060]+[s[1] for s in stairs]+[7143],[s[0] for s in stairs]+[7205,7157]):
        if v==7112:u=7125
        t.balustrade((9318.24,v,66.37),(9318.24,u,66.37))
    x=9318.28
    u=9319.98
    h=65.08
    # Longitudinal ramp joins the raised terrace on a flat turning landing.
    # The retaining face is below the sloped paving, facing the tracks.
    t.quad((x,7125,66.37),(u,7125,66.37),(u,7127,66.37),(x,7127,66.37))
    t.quad((x,7127,66.37),(u,7127,66.37),(u,7143,h),(x,7143,h))
    t.quad((x,7125,h),(u,7125,h),(u,7125,66.37),(x,7125,66.37),SIDE)
    t.quad((u,7125,h),(u,7127,h),(u,7127,66.37),(u,7125,66.37),SIDE)
    t.tri((u,7127,h),(u,7143,h),(u,7127,66.37),SIDE)
    t.balustrade((u-.04,7125,66.37),(u-.04,7127,66.37))
    t.balustrade((u-.04,7127,66.37),(u-.04,7143,h))
    t.balustrade((x,7125,66.37),(u-.04,7125,66.37))

    # The original middle flights, roof posts and lamp plinths stay in plan.
    # Additional risers at the toe keep the maximum step under 18.1 cm.
    source='town/leaf/town_traffic00.bin'
    original=next(p for i,part,key,o,p,col in parts() if o==1098088)
    assert len(original)==4451
    for xl,xr,z,direction in [(9331.9,9335.3,7186.5,1),(9329.6,9332.4,7121.93,1),(9329.6,9332.4,7096.07,-1)]:
        n=math.ceil((66.06-rise(xl,z))/.181)
        def tread(x,i):return (x,z+direction*.29*i,66.06+(rise(x,z+direction*.29*n)-66.06)*i/n)
        for i in range(n):
            a1=tread(xl,i);b1=tread(xr,i);a2=tread(xl,i+1);b2=tread(xr,i+1)
            q1=(*a2[:2],a1[2]);q2=(*b2[:2],b1[2])
            face=[a1,b1,q2,q1]
            riser=[a2,q1,q2,b2]
            if direction<0:face.reverse();riser.reverse()
            t.quad(*face,STONE if i%2 else 'd0bfa5')
            t.quad(*riser,SIDE)
            for l,r,s in [(a1,q1,-direction),(b1,q2,direction)]:
                side=[(*l[:2],65),(*r[:2],65),r,l]
                if s<0:side.reverse()
                t.quad(*side,SIDE)
        for x in (xl+.086,xr-.086):
            t.balustrade(tread(x,0),tread(x,n))
    # Extrude the existing centre-line supports without shifting the roofs.
    p=original[2890:3711]
    posts=p[(p[:,:,0].mean(1)>9330)&(p[:,:,1].min(1)<66.04)]
    lo=posts[posts[:,:,1].max(1)<66.04]
    for v in lo[::2]:
        x0,y,z0=v.min(0);x1,_,z1=v.max(0)
        x=(x0+x1)*.5;z=(z0+z1)*.5
        bottom=rise(x,z)-.03
        t.rail((x0-.012,z,bottom),(x1+.012,z,bottom),z1-z0+.024,66.055-bottom,'36594d')
    for z in (7066,7080,7094,7122,7136,7150,7164,7178,7192):
        x=9336.8
        bottom=rise(x,z)-.06
        t.rail((x-.18,z,bottom),(x+.18,z,bottom),.36,65.855-bottom,'998677')
        t.rail((x-.204,z,65.838),(x+.204,z,65.838),.408,.047,'c5b29a')
    for z in range(7060,7206):
        for x in range(9318,9322):lower(x,z,65.0)
        for x in range(9330,9337):lower(x,z,rise(x,z)-.16)
    for z in range(7082,7154):
        for x in range(9355,9363):lower(x,z,min(65.50,65.25+max(0,x-9355)*.10))
    # The earlier freight trim removed three old deck faces and appended 21.
    # Drop those too. Retain the overbridge structure, open its two stair
    # mouths through the original continuous south parapet and glazing.
    t.rail((9318.04,7173.985,70.52),(9331.96,7173.985,70.52),.212,.994,'d4c4aa')
    t.quad((9318.04,7173.985,71.514),(9318.04,7173.985,73.5975),
           (9331.96,7173.985,73.5975),(9331.96,7173.985,71.514),'8aa9ab')
    t.submit(source,1098088,[(0,1280),(1438,1452),(4448,4469)])
    Work().submit(source,1127500,[(0,50)])

GROUPS={
    'snow':(1,), 'cherry':(2,3),'canopy':(5,6),'coast':(7,8),'oldcity':(9,10,11),
    'oasis':(12,13,14),'star':(15,16,17),'fogport':(18,19),'crane':(20,21),
    'onsen':(22,), 'antler':(23,24),'sheaves':(25,), 'viaduct':(26,27,28)}
FRAMES={
    'oldcity':([9881.99,9859.27],[.9394,-.3429],[-.3429,-.9394]),
    'coast':([6131.18,10851.77],[.1205,.9927],[.9927,-.1205]),
    'fogport':([24451.5,13360],[-.0002,1],[1,.0002]),
}
def frame(slug,rows):
    if slug in FRAMES:
        o,a,b=FRAMES[slug];return np.array(o),np.array([a,b])/np.linalg.norm(a)
    p=np.array(rows[0]['边'])
    a=np.ptp(p[:,:2],axis=0)
    d=np.argmax(a);b=p[np.argmax(p[:,d]),:2]-p[np.argmin(p[:,d]),:2]
    b=b/np.linalg.norm(b)
    if min(abs(b))<.001:b=np.round(b)
    c=b[::-1]*[1,-1] if d==1 else b[::-1]*[-1,1]
    origins={'snow':[11374,3361.04],'cherry':[21513.15,13104.],'canopy':[3986.,7906.],'oasis':[14163.22,8198.],'star':[25758.,10245.86],'crane':[26288.,11969.13],'onsen':[23047.9,7077.68],'antler':[26002.,9258.42],'sheaves':[23125.8,14370.67],'viaduct':[21290.,7562.]}
    o=np.array(origins[slug])
    return o,np.array([b,c])

# Retain stairs, canopies, bridge and signals in place. Ranges are half-open
# and address old physical top, underside, coping and warning tiles together.
CUTS={
    'snow':[(345044,0,1151),(354642,0,32)],
    'cherry':[(392354,0,1262),(401092,3160,4750)],
    'canopy':[(334567,0,1178),(344415,1508,2966)],
    'oasis':[(1143248,0,3156),(1185836,0,2160)],
    'star':[(1014945,0,1669),(1028505,0,605),(1033736,0,3346),(1060576,0,1218)],
    'crane':[(844149,0,662),(849749,1388,3354)],'onsen':[(406412,0,938)],
    'antler':[(533330,0,506),(537835,0,1786)],'sheaves':[(214600,0,625),(223280,0,313)],
    'viaduct':[(1046278,0,3413),(1070307,0,4073)],
    # rail_halls.gd strips the previous station at these three. Append only.
    'coast':[(351321,0,0)],'oldcity':[(1223748,0,0)],'fogport':[(892463,0,0)],
}
# Rear kerb in the local cross section. A second surveyed edge replaces
# this value on island platforms. Old faces measured in town_traffic00.
KERB={1:5.70,2:-5.70,3:9.90,5:-6.30,7:9.70,9:13.,12:-6.30,15:-6.30,
      18:11.55,19:26.,20:-5.70,21:9.90,22:-5.69,23:5.70,24:-9.90,25:5.70,26:6.30}
DATUM={1:256.37,2:46.40,3:46.40,5:76.58,15:22.60,20:21.48,21:21.48,22:81.8,23:33.,24:33.,25:29.45,26:15.92}
NOTCH={9:[(-6,6.2,14.8),(6.2,19.,14.6)],18:[(-4.1,4.1,13.05)]}
# Retain the original platform ends on the wraparound break in the loop.
EXTEND={26:(-115,115),27:(-115.71,115.)}
def line(row,o,basis):
    p=np.array(row['边'],float)
    uv=(p[:,:2]-o)@basis.T
    points=collections.defaultdict(list)
    for (u,v),h in zip(uv,p[:,2]):points[round(float(u),7)].append([v,h])
    return np.array([(u,*np.mean(v,0)) for u,v in sorted(points.items())])

def regional(slug,ids):
    rows=[r for r in EDGES if r['月台'] in ids]
    if slug=="star":
        # #740's track 13 platform edge drops by 3.5 m, but the running
        # rails here stay level. Preserve all plan points, follow actual rail.
        import csv
        field=DOC.parent.parent/'rail36/envelope/edge-heights.csv'
        with field.open(encoding="utf-8-sig") as f:
            elev={(float(r[3]),float(r[4])):(float(r[5]),float(r[7])) for r in list(csv.reader(f))[1:] if r[1:3]==["16","13"]}
        row=next(r for r in rows if r["月台"]==16 and r["轨道编号"]==13)
        assert len(elev)==len(row["边"])
        for q in row["边"]:
            expected,physical=elev[tuple(q[:2])]
            assert q[2]==expected
            q[2]=physical
    origin,basis=frame(slug,rows)
    flip=np.linalg.det(basis)<0
    cuts=CUTS[slug]
    parts_by_offset={off:Work() for off,a,b in cuts}
    streams={o:(p,c) for i,part,key,o,p,c in parts(slug) if o in parts_by_offset}
    # Verify each archive before applying offsets. Separate partitions are
    # kept under their original cells to keep the moving camera's load ring.
    for off,a,b in cuts:
        p,c=streams[off]
        colors={bytes(v).hex() for v in (c[a:b,0,:3]*255+.5).astype('u1')}
        palette={'857d72','9d7045','d1bfa8','e6b857','f6e9cc'} if slug!='oasis' else {
            'dcc097','ddc19a','dec39d','aa835e','cc953e','a96a31','e5c89b','98704e'}
        assert len(c)>=b and colors<=palette,(slug,off,colors-palette)
    def point(u,v,h):
        return (*((u*basis[0]+v*basis[1])+origin),h)
    for no in ids:
        spec=[r for r in rows if r['月台']==no]
        lines=sorted([(line(r,origin,basis),r) for r in spec],key=lambda q:q[0][:,1].mean())
        first=lines[0][0];last=lines[-1][0]
        if len(lines)==1:
            left=first[:,1].mean()<KERB[no]
            right=not left
        else:left=right=True
        for i,(p,r) in enumerate(lines):
            sign=1 if left and not i else -1
            for u,v,h in p:
                x,z,_=point(u,v,h)
                a,b,_=point(u,v+.60*sign,h)
                MEAS.append(f"{r['站']},{no},{r['轨道编号']},{x:.2f},{z:.2f},{h:.4f},{a:.4f},{b:.4f},{h:.3f}")
        lo=min(first[0,0],last[0,0]);hi=max(first[-1,0],last[-1,0])
        lo,hi=EXTEND.get(no,(lo,hi))
        def span(u):
            x,h1=interp_uv(first,u)
            y,h2=interp_uv(last,u)
            if not left:x=KERB[no]
            if not right:y=KERB[no]
            return x,h1,y,h2
        def section(u,probe):
            x,h1,y,h2=span(u)
            for a,b,v in NOTCH.get(no,()):
                if a<probe<b:x=v
            a0=x+.90 if left else x
            b0=y-.90 if right else y
            if not left and no in DATUM:
                h1=DATUM[no]
            if not right and no in DATUM:
                h2=DATUM[no]
            if no==12:
                h1=np.interp(u,[0.,40.,78.,130.],[86.953,86.30,85.90,85.81])
            L=[(x,h1)]
            if left:L += [(x+.46,h1),(x+.74,h1),(a0,h1)]
            if no in {22,23,24,25}:
                # A flight between two level aprons. The grade changes only
                # in the longitudinal axis, so every riser keeps its tread.
                count={22:10,23:8,24:8,25:7}[no]
                start=(x+y)*.5-(count-1)*.148
                for k in range(count):
                    v=start+.296*k
                    L.extend([(v,h1+(h2-h1)*i/count) for i in (k,k+1)])
            if right:L += [(b0,h2),(y-.74,h2),(y-.46,h2)]
            return L+[(y,h2)]
        def sink(u,v):
            sec=section(u,u)
            if v<sec[0][0]-.45 or v>sec[-1][0]+.45:return
            h=np.interp(v,*np.transpose(sec))
            if no in {7,9,18} and v<sec[0][0]+.10:return
            x,z,_=point(u,v,0)
            lower(round(x),round(z),h-.17)
        for u in np.arange(math.floor(lo),math.ceil(hi)+.5,.68):
            a0,_,b0,_=span(u)
            for v in np.arange(a0-.25,b0+.39,.68):sink(u,v)
        xs={lo,hi}
        for p,r in lines:xs.update(p[:,0])
        for a,b,_ in NOTCH.get(no,[]):xs.update([a,b])
        for x in np.arange(math.ceil(lo/2)*2,hi,2.):xs.update([x,x+.023])
        spans=sorted(x for x in xs if lo<=x<=hi)
        def select(u):
            if slug=="oasis":return int(u>=77.95)
            if no in (15,16,17):return [0,1][int(u>107.)] if no==15 else [2,3][int(u>146.)]
            return min(len(cuts)-1,int((u-lo)/(hi-lo)*len(cuts)))
        def faces(t,a,b,c,d,color):
            if flip:t.quad(d,c,b,a,color)
            else:t.quad(a,b,c,d,color)
        def wall(t,a,b):
            foot=4.5 if no in (7,8,15,16,17) else 3.42
            topa=(*a[:2],a[2]-.14);topb=(*b[:2],b[2]-.14)
            faces(t,(*a[:2],a[2]-foot),(*b[:2],b[2]-foot),topb,topa,'aa835e' if slug=='oasis' else '857d72')
            faces(t,topa,topb,b,a,'e5c89b' if slug=='oasis' else 'f6e9cc')
        last_section=None
        for i,(u,v) in enumerate(zip(spans,spans[1:])):
            s=(u+v)*.5
            t=parts_by_offset[cuts[select(s)][0]]
            p=[point(u,z,h) for z,h in section(u,s)]
            q=[point(v,z,h) for z,h in section(v,s)]
            for j in range(len(p)-1):
                tone='dcc097' if slug=='oasis' else 'd8c6aa' if slug=='coast' else 'd1bfa8'
                warn=(left and j==1) or (right and j==len(p)-3)
                if warn:tone='cc953e' if slug=='oasis' else 'e6b857'
                if no in {22,23,24,25} and abs(p[j][2]-p[j+1][2])>.001:tone='988372'
                if s%2<.023:tone='ab8239' if warn else 'a99783'
                faces(t,p[j],q[j],q[j+1],p[j+1],tone)
            wall(t,p[0],q[0]);wall(t,q[-1],p[-1])
            if i==0:
                for a,b in zip(p,p[1:]):wall(t,b,a)
            if i==len(spans)-2:
                for a,b in zip(q,q[1:]):wall(t,a,b)
            if last_section and np.linalg.norm(np.subtract(p[0][:2],last_section[:2]))>.02:
                wall(t,last_section,p[0])
            last_section=q[0]
    if slug=='crane':
        # The original bridge (first 1,388 faces) approached from the
        # wrong end. Replace it with station 222 in the same streamed cell.
        import crane222
        crane222.build(parts_by_offset[849749],EDGES)
        cuts=[cuts[0],(849749,0,3354)]
    for off,start,stop in cuts:
        parts_by_offset[off].submit(f'town/{slug}/town_traffic00.bin',off,[(start,stop)] if stop>start else [])

def interp_uv(p,u):
    return np.interp(u,p[:,0],p[:,1]),np.interp(u,p[:,0],p[:,2])

def onsen_eaves():
    # Raise the whole low hood and its trim as one unit, keeping feet fixed.
    # The original eave leaves less than one metre at the highest tread.
    parts_at={8551279:1836,8584139:1178,8601606:4}
    for i,part,key,off,p,c in parts('onsen','houses',None):
        if off not in parts_at:continue
        assert len(p)==parts_at.pop(off)
        q=p.copy()
        q[:,:,1]+=(q[:,:,1]>84)*1.25
        assert np.allclose(c,c[:,:1,:])
        t=Work()
        t.p=q[:,:,[0,2,1]]
        t.c=np.rint(c[:,0]*255)
        t.submit(f'town/onsen/houses{i:02}.bin',off,[(0,len(p))])
    assert not parts_at

if __name__=='__main__':
    leaf()
    for slug,ids in GROUPS.items():regional(slug,ids)
    onsen_eaves()
    store()
