"""Surveyed public buildings in Deer Plain. World coordinates are east, south, up."""
import io
import json
import struct
from functools import lru_cache
from math import atan2, ceil, pi, cos, sin, tau
from random import Random

import numpy as np
from PIL import Image
import antler_homes as homes
from antler_homes import BEAM, WOOD, TRIM, PAPER, PALE, STONE, Local, face
from streets import _geometry


@lru_cache(None)
def survey(D):
    folder = D / '房子设计/公共房子'
    slots = {}
    if folder.is_dir():
        for h in json.loads((folder / '公共房子.json').read_bytes()):
            slots.setdefault(h['编号'], []).append(h)
        assert sum(map(len, slots.values())) == 44 and len(slots) == 43
    return slots, {int(p.stem.split('_')[0]): p for p in (folder/'特别').glob('*.json')}


def triangles(path):
    """The supplied GLBs contain a single untransformed metric mesh each."""
    raw = path.read_bytes()
    magic, ver, size, n, kind = struct.unpack_from('<4sIII4s', raw)
    assert magic == b'glTF' and ver == 2 and size == len(raw) and kind == b'JSON'
    glb = json.loads(raw[20:20+n])
    assert len(glb['nodes']) == 1 and set(glb['nodes'][0]) <= {'name','mesh'}
    buf = memoryview(raw)[28+n:]

    def view(i):
        b = glb['bufferViews'][i]
        j = b.get('byteOffset', 0)
        assert 'byteStride' not in b
        return buf[j:j+b['byteLength']]

    def data(i):
        a = glb['accessors'][i]
        dtype = {5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']), dtype, offset=a.get('byteOffset',0)).reshape(a['count'],-1)

    for p in glb['meshes'][0]['primitives']:
        m = glb['materials'][p['material']]
        pbr = m['pbrMetallicRoughness']
        attr = p['attributes']
        # Swapping Y/Z reverses handedness. Reverse the triangle order too.
        ix = data(p['indices']).reshape(-1,3)[:,::-1]
        tri = data(attr['POSITION'])[:,[0,2,1]][ix]
        c = np.array(pbr.get('baseColorFactor',[1]*4)[:3])
        col = 255*np.where(c <= .0031308, 12.92*c, 1.055*c**(1/2.4)-.055)
        if 'baseColorTexture' in pbr:
            tex = pbr['baseColorTexture']
            im = glb['images'][glb['textures'][tex['index']]['source']]
            src = path.parent/im['uri'] if 'uri' in im else io.BytesIO(view(im['bufferView']))
            scale = tex.get('extensions',{}).get('KHR_texture_transform',{}).get('scale',(1,1))
            with Image.open(src) as img:
                pix = np.asarray(img.convert('RGB'))
                uv = data(attr['TEXCOORD_0'])[ix].mean(1)*scale
                u,v = np.floor((uv % 1)*img.size).astype(int).T
                col = pix[v,u]*(col/255)
        yield m.get('name',''), tri, np.rint(col)


def scatter(f, part, rng, holes=()):
    grid = np.asarray(part['点'])
    moss = part['料']=='苔藓'
    a,b,c,d = (grid[:-1,:-1],grid[1:,:-1],grid[1:,1:],grid[:-1,1:])
    tri = np.stack((a,b,c,a,c,d),2).reshape(-1,3,3)
    e = tri[:,1:,:2]-tri[:,:1,:2]
    area = abs(np.linalg.det(e))*.5
    r = np.random.default_rng(rng.randrange(1<<32))
    count = round(area.sum()*(8 if moss else 26))
    chosen = tri[r.choice(len(area),count,p=area/area.sum())]
    pts = np.einsum('ki,kij->kj',r.dirichlet([1,1,1],count),chosen)
    for l,m,n,b in holes:
        x,y,_ = pts.T
        pts = pts[(x<l-.07)|(x>n+.07)|(y<m-.07)|(y>b+.07)]
    if moss:
        x,y,_ = pts.T
        pts = pts[(np.hypot(x,y)>4.1)&(abs(x)>1.75)&(abs(y)>1.75)]
        pts = np.repeat(pts,3,axis=0)
    angles = r.uniform(0,tau,len(pts))
    u,v = np.cos(angles)*.038,np.sin(angles)*.038
    shape = np.stack([u,v,np.zeros(len(u))],1)
    tip = np.stack([-v*2+.04,u*2,r.uniform(.76,1.11,len(u))*(.25 if moss else .34)],1)
    blades = np.stack([pts-shape,pts+shape,pts+tip],1)
    if isinstance(f,Local):
        blades = blades @ np.array([[f.c,f.s,0],[f.s,-f.c,0],[0,0,1]])
    blades += np.array([f.x,f.y,f.h-.011])
    _geometry('Sedge',blades,np.asarray([[147,184,92],[163,194,114]])[r.integers(2,size=len(pts))])
    if moss:return
    for x,y,z in pts[::260]:homes.blossom(f.sub(0,0,key='Linen'),rng,x,y,z)
    edge = f.sub(0,0,key='Sedge')
    # A closed ring is an eave. Its radial seam is not.
    edges = [grid[0],grid[-1]]
    if np.linalg.norm(grid[0,0]-grid[0,-1])>.1:edges.extend([grid[:,0],grid[:,-1]])
    for line in edges:
        for p,q in zip(line,line[1:]):
            n = round(np.linalg.norm(q-p)*17)
            for i in range(n):
                x,y,z = p+(q-p)*(i+rng.random())/n
                dx,dy = (q[:2]-p[:2])/(n*1.55)
                edge.tri((x-dx,y-dy,z),(x+dx,y+dy,z),
                         (x+dy*2,y-dx*2,z-rng.uniform(.19,.37)),rng.choice(homes.LEAF))


def crown(f, cloud, rng):
    leaves = f.sub(0,0,key='LivingRoof')
    for x,y,z,r in cloud['团']:
        leaves.ball(x,y,z,r*.8,'7fae4e',1,.91,n=11)
        for i in range(46):
            t = i*2.399963
            a = 2*(i+.5)/46-1
            d = r*(1-a*a)**.5*rng.uniform(.65,.81)
            col = rng.choice(('a8bb53','b9c25a','afc260') if a>.1 else ('7fae4e','80a64b','99b756'))
            X,Y,Z = x+d*cos(t),y+d*sin(t),z+r*a*.69
            rad = r*rng.uniform(.234,.367)
            leaves.ball(X,Y,Z,rad,col,1.02,.82,n=7)
            for j in range(22):
                theta = rng.random()*tau
                u,v = cos(theta),sin(theta)
                p = X+.87*rad*u,Y+.87*rad*v,Z+rng.uniform(-.23,.31)
                U,V,H = p
                leaves.q(p,(U+.26*u-.13*v,V+.26*v+.13*u,H+.10),
                         (U+.54*u,V+.54*v,H-.10),(U+.26*u+.13*v,V+.26*v-.13*u,H+.08),col)


def special(k,D):
    path = survey(D)[1][k]
    j = json.loads(path.read_bytes())
    x,y = j['中心']
    z = j['地面海拔']
    origin = np.array([x,y,z])
    rng = Random(k)
    for mat,tri,col in triangles(path.with_suffix('.glb')):
        key = {'草':'LivingRoof','窗纸':'RicePaper','灯纸':'PorchLight','玻璃':'StationPane',
               '苔藓':'LivingRoof','浅砂岩':'Stone','青石':'Stone','卵石':'Stone'}.get(mat,'Timber')
        solid = mat in {'草','浅砂岩','青石','木地板','木地板深','木地板浅','木板墙','树干','老树皮','苔藓','卵石','玻璃'}
        _geometry(key,tri+origin,col,solid)
    for item in j['家具']:
        a = item['转']-pi/2
        rot = np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
        shift = origin+[item['东'],item['南'],item['高']]
        for _,tri,col in triangles(D.parent/'共用/家具'/(item['型号']+'.glb')):
            _geometry('Linen',tri@rot+shift,col)
    # These point grids use south-positive coordinates. Frame leaves them intact.
    from mesh import Frame
    world = Frame(x,y,z,0,'Timber')
    for part in j['部件']:
        if '点' in part and part['料'] in ('草','苔藓'):scatter(world,part,rng)
    if j.get('树冠'):crown(world,j['树冠'],rng)
    finish(world,j)
    if k==342:
        bridge_base(world,j)
    if k==13387:
        for part in j['部件']:
            if part['料']=='树干' and part['组']=='水管和水槽':
                a,b,_ = part['从']
                world.sub(0,0,key='Stone').rod((a,b,-.47),(a,b,.08),.24,STONE,.183,n=10,solid=True)
    return lamps(j)


def bridge_base(f,j):
    # Rail platform datum and stair datum are different. Meet the first tread
    # without shifting the 32 risers, the two lift shafts or the track clearance.
    from reg_track import DATUM
    low = DATUM['鹿鸣原']-j['地面海拔']
    for label in ('东边的','西边的'):
        stairs = [o for o in j['部件'] if o['组']==label+'楼梯' and o['料']=='木地板']
        a = min(stairs,key=lambda o:o['中心'][2])
        x,y,_ = a['中心']
        deck = f.sub(x,0,key='Stone')
        start,end = y-a['大小'][1]/2-.1,4.04
        deck.b(0,(start+end)/2,(low-.10)/2,2.37,end-start,.10-low,STONE,True)
        for y,t in ((start,start-4.4),(end,end+4.2)):
            deck.q((-1.185,y,0),(1.185,y,0),(1.185,t,low),(-1.185,t,low),STONE,True)
            for v in (-1.185,1.185):
                deck.tri((v,y,0),(v,t,low),(v,y,low),PALE,True)


def finish(f,j):
    """Fine joinery on top of the supplied component meshes, without moving them."""
    for o in j['部件']:
        if o['组']=='补过的柱子' and o['料']=='绳子':
            x,y,h = o['从']
            def pt(t):
                return x+.232*cos(t),y+.232*sin(t),h+.005+.49*t/(tau*12)
            for i in range(240):
                f.rod(pt(i*tau/20),pt((i+1)*tau/20),.021,'c19d70' if i//20%3 else 'b28d5c',n=6)
            for u in (.32,.39):
                f.rod((x+.25*cos(u),y+.25*sin(u),h-.01),(x+.25*cos(u),y+.25*sin(u),h+.50),.022,'d6b986',n=7)
        elif o['组']=='漏水的地方' and o['料']=='桶木':
            x,y,h = o['到']
            for t,r in ((h-.25,.215),(h-.044,.233)):
                f.rod((x,y,t),(x,y,t+.024),r,'694d36',n=18)
            f.rod((x,y,h),(x,y,h+.014),.215,'634428',n=18)
            f.rod((x,y,h+.014),(x,y,h+.021),.193,'79a8a7',n=18)
        elif o['料']=='蓝布':
            # Curve the loose cloth around the stave instead of clipping into it.
            cloth = f.sub(0,0,key='Linen')
            r = np.asarray(o['点'])
            def fold(s,t):
                u,v,h = ((r[0]*(1-t)+r[1]*t)*np.array([[1-s],[s]])).sum(axis=0)
                d = .061*sin(s*pi)+.01*cos(8*pi*s)
                return u-.87*d,v+.5*d,h
            for i in range(17):
                a,b = i/17,(i+1)/17
                cloth.q(fold(a,0),fold(b,0),fold(b,1),fold(a,1),'639cc4' if i%5 else '6ca2c6')
        elif o['料']=='那片叶子':
            g = f.sub(0,0,key='Linen')
            grid = np.asarray(o['点'])
            mid = grid.mean(1)+[0,0,.005]
            for i in range(3):
                g.rod(mid[i],mid[i+1],.0035,'ecb868',n=5)
                for j in (0,1):
                    g.rod((mid[i]+mid[i+1])/2,mid[i+1]*.24+grid[i+1,j]*.76+[0,0,.003],.0023,'efbd70',n=4)


def lamps(j):
    origin = np.array([*j['中心'], j['地面海拔']])
    return [[*(origin+l['位置']).tolist(), l['亮']] for l in j['灯']]


def canopy(f,h,z,rng):
    e = h['外观']
    holes = [o['范围'] for o in e['天窗']]
    turf = f.sub(key='LivingRoof')
    x0,x1 = z.u[0],z.u[-1]
    y0,y1 = z.v[0],z.v[-1]
    w,d = h['宽']/2,h['深']
    soil = e['屋顶'].get('左右实土从')
    # Extend only roofs marked as descending to ground. The other rear eaves
    # (notably both platforms) must be open, even at a matching house depth.
    slope = max(z.grid[-1])<.12
    t = z.thickness
    for l,r in homes.intervals(z.u,[-w,w]+[i for a,b,c,j in holes for i in (a,c)]):
        spans = [(b,j) for a,b,c,j in holes if a<(l+r)*.5<c]
        for m,n in homes.intervals(z.v,[0,d]+[k for pair in spans for k in pair]):
            if any(p<(m+n)*.5<q for p,q in spans):continue
            corners = [(l,m),(r,m),(r,n),(l,n)]
            turf.q(*(z.pt(*pt) for pt in corners),homes.LEAF[0],True)
            f.q(*(z.pt(*pt,-t) for pt in reversed(corners)),h['天花'][0])
        for a in (y0,y1):
            f.q(z.pt(l,a),z.pt(r,a),z.pt(r,a,-t),z.pt(l,a,-t),'946742')
            f.rod(z.pt(l,a,-t+.055),z.pt(r,a,-t+.055),.079,TRIM,n=6)
            if soil and abs(l+r)*.5>soil:
                b = min(d,max(0,a))
                f.sub(key='Stone').q((l,b,-.38),(r,b,-.38),z.pt(r,b,-.3),z.pt(l,b,-.3),STONE,True)
        if slope:
            def toe(x):return (x,y1+.22,homes.topo.ground(*f.at(x,y1+.22)[:2])-f.h-.025)
            turf.q(z.pt(l,y1),z.pt(r,y1),toe(r),toe(l),homes.LEAF[0],True)
    for x in (x0,x1):
        for a,b in zip(z.v,z.v[1:]):
            f.q(z.pt(x,a),z.pt(x,b),z.pt(x,b,-t),z.pt(x,a,-t),WOOD,True)
            if soil or (slope and a>=d-.01):
                f.sub(key='Stone').q((x,a,-.75),(x,b,-.75),z.pt(x,b,-.22),z.pt(x,a,-.22),STONE,True)
    for x in np.linspace(x0+.1,x1-.1,ceil(x1-x0)+1):
        for a,b in zip(z.v,z.v[1:]):
            if any(l-.07<x<r+.07 and m<b and n>a for l,m,r,n in holes):continue
            if z(x,a)>t:f.rod(z.pt(x,a,-t),z.pt(x,b,-t),.063,BEAM,n=6)
    part = {'点':[[z.pt(i,j) for i in z.u] for j in z.v],'料':'草'}
    scatter(f,part,rng,holes)
    homes.skylights(f,e,z)


def supports(f,h,z):
    k,w,d = h['编号'],h['宽'],h['深']
    if k in (340,341):posts = [(x,1.95,.13) for x in np.arange(-w/2+1.3,w/2,4.3)]
    elif k in (13560,13561):posts = [(x,2.2,.11) for x in np.arange(-9.0,w/2,3.6)]
    elif k==13559:posts = [(0,d/2,.58)]
    else:posts = [(x,y,.13) for x in (-w*.5+.19,w*.5-.19) for y in (.2,d-.2)]
    for x,y,r in posts:
        peak = z(x,y)-z.thickness
        f.rod((x,y,-.21),(x,y,peak),r*1.24,WOOD,r,n=10,solid=True)
        for s in (-1,1):
            dy = s*min(d*.39,1.45)
            f.rod((x,y,peak-.97),z.pt(x,y+dy,-z.thickness),r*.92,WOOD,r*.6,n=7)


def greenhouse(f,h):
    w,d = h['宽']/2,h['深']
    data = h['外观']['屋顶']
    def top(y):return data['脊高']-abs(2*y/d-1)*data['升高']
    glass = f.sub(key='StationPane')
    for y0,y1 in [(0,d/2),(d/2,d)]:
        rows = np.linspace(y0,y1,ceil(d/1.8)+1)
        for a,b in zip(rows,rows[1:]):
            glass.q((-w,a,top(a)),(w,a,top(a)),(w,b,top(b)),(-w,b,top(b)),'a4cac8',True)
            f.b(0,a,top(a),w*2,.065,.064,TRIM)
            for x in np.linspace(-w,w,ceil(2*w/.9)+1):f.rod((x,a,top(a)),(x,b,top(b)),.046,WOOD,n=4)
            for x in (-w,w):
                glass.q((x,a,0),(x,b,0),(x,b,top(b)),(x,a,top(a)),'a4cac8',True)
                f.b(x,a,top(a)/2,.065,.065,top(a),WOOD)
                for t in (.85,1.7,2.5):
                    f.b(x,(a+b)/2,t,.062,b-a,.056,TRIM)
    for side in ('N','S'):
        g,l,r,s = face(f,-w,w,0,d,side)
        cuts = [o for o in h['外观']['门'] if o['面']==side]
        h0 = data['檐口']
        for a,b in homes.intervals(np.linspace(l,r,ceil(2*w/.9)+1).tolist(),[o['中']*s+u*o['宽']/2 for u in (-1,1) for o in cuts]):
            low = max([o['高'] for o in cuts if abs((a+b)/2-o['中']*s)<o['宽']/2]+[0])
            g.sub(key='StationPane').q((a,0,low),(b,0,low),(b,0,h0),(a,0,h0),'a4cac8',True)
            for t in (.85,1.7,h0):
                if t>low:g.b((a+b)/2,0,t,b-a,.065,.065,TRIM)
            for x in (a,b):g.b(x,0,(h0+low)/2,.052,.052,h0-low,WOOD)
        for o in cuts:g.b(o['中']*s,0,o['高'],o['宽'],.068,.067,WOOD)


def facade(f,h,z,side):
    w,d = h['宽']/2,h['深']
    e = h['外观']
    g,l,r,s = face(f,-w,w,0,d,side)
    stone = g.sub(key='Stone')
    if side in ('N','S'):
        top = lambda x:z(s*x,0 if side=='S' else d)-z.thickness+.01
        grid = [s*x for x in z.u]
    else:
        top = lambda x:z(s*w,s*x)-z.thickness+.01
        grid = [s*y for y in z.v]
    holes = []
    for o in e['窗']:
        if o['面']!=side:continue
        x,a,b,y = s*o['中'],o['宽'],o['高'],o['底']
        homes.paper(g,x,y,a,b)
        holes.append((x-a/2,x+a/2,y,y+b))
    for o in e['门']:
        if o['面']!=side:continue
        x,a,b = s*o['中'],o['宽'],o['高']
        holes.append((x-a/2,x+a/2,0,b))
        if e.get('门帘') or '推门' in o['种']:
            homes.door(g,dict(o,中=x),e)
        else:
            for u in (-1,1):g.b(x+u*(a+.10)/2,0,b/2,.10,.19,b,BEAM)
            g.b(x,0,b+.055,a+.25,.2,.11,BEAM)
            if '木门' in o['种']:
                leaf = g.sub(x-a/2,.11,a=pi/2)
                for i in range(6):leaf.b((i+.5)*a/6,0,b/2,a/6-.008,.061,b,WOOD)
                for t in (.22,b-.22):leaf.b(a/2,.041,t,a,.045,.13,BEAM)
    paper = e.get('檐下纸窗')
    if paper and (side=='S' or side=='N' and paper.get('后面也有')):
        a,b = sorted((s*paper['从'],s*paper['到']))
        pts = np.linspace(a,b,ceil((b-a)/.36)+1)
        for u,v in homes.intervals(pts.tolist(),[i for p,q,_,_ in holes for i in (p,q)]):
            low = max([t+.115 for p,q,_,t in holes if p<(u+v)/2<q]+[paper['底']])
            if min(top(u),top(v))<=low:continue
            def pt(x,t):return x,0,low+(top(x)-low)*t
            g.sub(key='RicePaper').q(pt(u,0),pt(v,0),pt(v,1),pt(u,1),PAPER,True)
            g.rod(pt(u,0),pt(u,1),.023,TRIM,n=4)
            for t in (0,1/3,2/3,1):g.rod(pt(u,t),pt(v,t),.05 if t in (0,1) else .02,TRIM,n=4)
            holes.append((u,v,low,100))
    for a,b in homes.intervals([l,r],grid+[i for p,q,_,_ in holes for i in (p,q)]):
        start = -.65
        for low,high in sorted([(y,t) for p,q,y,t in holes if p<(a+b)/2<q]+[(100,100)]):
            left,right = min(low,top(a)),min(low,top(b))
            if min(left,right)>start:
                for y in (-.02,.045):
                    stone.q((a,y,start),(b,y,start),(b,y,right),(a,y,left),PALE if side=='S' else STONE,True)
                if start<.03 and min(left,right)>.55:stone.b((a+b)/2,-.034,.24,b-a,.06,.59,PALE)
            start = max(start,high)
    for a,b,y,t in holes:
        if t==100:continue
        for x in (a,b):stone.q((x,-.02,y),(x,.045,y),(x,.045,t),(x,-.02,t),PALE)
        if y>.1:stone.b((a+b)/2,0,y-.02,b-a,.2,.045,TRIM)
    for x in (l+.085,r-.085):
        if top(x)>.3:g.rod((x,-.059,-.27),(x,-.059,top(x)),.092,WOOD,n=8)


def station_porch(f,d,z):
    # Both platforms have a centered, 8 x 1.5 m grass return over the opening.
    # Keep the two through-door paths free and overlap the front annex roof.
    # Match the annex's 0.10 m higher apron with a continuous threshold.
    g = f.sub(key='Stone')
    g.q((-2.8,-1.32,.094),(2.8,-1.32,.094),(2.8,.01,0),(-2.8,.01,0),STONE,True)
    for x in (-2.8,2.8):g.tri((x,-1.32,.094),(x,.01,0),(x,-1.32,-.12),STONE)
    for side in ('S','N'):
        g,_,_,_ = face(f,-4,4,0,d,side)
        grid = []
        for y in (-1.5,-.75,0):
            row = []
            for x in range(-4,5):
                u,v = (x,y) if side=='S' else (-x,d-y)
                row.append((x,y,z(u,v)+.03+.035*y))
            grid.append(row)
        for a,b in zip(grid,grid[1:]):
            for i in range(8):
                p = (a[i],a[i+1],b[i+1],b[i])
                g.sub(key='LivingRoof').q(*p,homes.LEAF[0],True)
                g.q(*[(x,y,t-.3) for x,y,t in p],WOOD)
        for a in (grid[0],[b[0] for b in grid],[b[-1] for b in grid]):
            for u,v in zip(a,a[1:]):
                g.q(u,v,(*v[:2],v[2]-.31),(*u[:2],u[2]-.31),BEAM)
        for x,y,t in (grid[0][0],grid[0][-1]):
            g.rod((x,y,-.21),(x,y,t-.26),.143,WOOD,.116,n=10,solid=True)
            g.rod((x,y,t-1.12),(.75*x,y,t-.26),.082,BEAM,n=7)
        scatter(g,{'点':grid,'料':'草'},Random(339))


def public(h,base,lights):
    e = h['外观']
    loc = h['位置']
    f = Local(*loc['门面正中'],base,atan2(*loc['往右'][::-1]),'Timber')
    w,d = h['宽'],h['深']
    deck = h['里面'][0]['地面']
    f.sub(key='Stone' if '砂岩' in deck else 'Timber').b(0,d/2,-.361,w-.04,d-.04,.7,deck.split('#')[1][:6],True)
    if e['层'][0]['料']=='玻璃':
        greenhouse(f,h)
        return
    z = homes.Roof(e['屋顶'])
    canopy(f,h,z,Random(h['编号']))
    if e['层'][0]['料']=='没有墙':
        supports(f,h,z)
    else:
        if h['编号']==13559:supports(f,h,z)
        for side in 'SNWE':facade(f,h,z,side)
    if h['编号']==339:
        station_porch(f,d,z)
    if e.get('招牌'):homes.disc(f,e['招牌'],z)
    for o in e.get('矮灯',[]):
        x,y,t = o['中'],-o['离墙'],o['高']
        f.rod((x,y,-.71),(x,y,t-.06),.057,BEAM,.046,n=7)
        f.rod((x,y,t-.11),(x,y,t),.215,'644a38',.074,11)
        f.sub(key='PorchLight').rod((x,y,t-.183),(x,y,t-.11),.12,'ffc96d',.146,10)
        lights.append([*f.at(x,y,t-.15),1.68])


def build(k,base,D,lights):
    rooms,specials = survey(D)
    if k in specials:lights.extend(special(k,D))
    # The bridge itself streams with the railways. Register its lights only
    # once, alongside the attached station, even if layers are baked separately.
    if k==339 and 342 in specials:lights.extend(lamps(json.loads(specials[342].read_bytes())))
    for h in rooms.get(k,[]):public(h,base,lights)
    return k in rooms or k in specials
