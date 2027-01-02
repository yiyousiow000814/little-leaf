"""Build #740's targeted exterior deltas, without repacking the district archives.
Run from a checkout containing e91446e8: python tools/country/wear.py.
"""
from pathlib import Path
from collections import defaultdict
from math import sin, cos, pi, hypot
import subprocess
import json
import sys
import re
import zlib
import struct
import tempfile
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / 'game'
REV = 'e91446e85f993489198faba125dc986b5d695a5e'
TREE = 'docs/design/world/codex'
SPECIAL = {17235:'湿地木脚下沉，空棚向一侧倾斜', 17241:'风掀半边椰叶顶，檐下放新叶',
           17256:'树枝压顶，苔藓附着', 17188:'竹子顶起地板，门已拆下'}
V14 = dict(zip('潮见村 染井村 杉下村 麦笛村 竹里村 风渡村 东角村 枫脚村 东望港 极光湾 松林牧场 北角渔港 雪口驿 雾松哨'.split(),
               'nori indigo cedar barley bamboo sail plum persimmon oyster aurora dairy fishnet snowgate resin'.split()))
V21 = dict(zip('东岔口 半山驿 南灯村 南麦村 桥头村 椰影岛 海门村 渡口村 湖尾村 盐湾 盐田村 石滩 苔径口 茶坡 落羽村 西湾村 长滩村 青榄村 风沙驿 风草村 鹭湾村'.split(),
               'dongcha ridge lantern nanmai qiaotou coconut seagate dukou huwei brine pans shingle moss tea luoyu westbay strand olive sandpost windgrass heron'.split()))


def source(path, before=False):
    rev = REV + ('^' if before else '')
    return subprocess.check_output(['git','show',rev+':'+TREE+'/'+path], cwd=ROOT)


def brief(name):
    old = source(name+'/说明.md',True).decode()
    now = source(name+'/说明.md').decode()
    ident = re.search(r'屋顶塌了一半，窗钉了木板。编号 (\d+)',old)
    xy = re.search(r'一盏路灯歪了.*?坐标约 \((\d+), (\d+)\)',old)
    x,y = map(float,xy.groups())
    lights = json.loads(source(name+'/地图/小物件.geojson'))['features']
    candidates = [row['geometry']['coordinates'] for row in lights if row['properties']['kind']=='lamp']
    # Road furniture has no house ID. The old brief rounds the actual fixture.
    near = [(u,v) for u,v in candidates if hypot(x-u,y-v)<1.]
    assert len(near)==1,(name,near)
    return int(ident[1]) if ident else None,near[0],next((line for line in now.splitlines() if '路灯' in line and '坐标约' in line),'')


def reference(group,tmp):
    # Use the same pinned modelling implementation as the original villages.
    for key in ['造型','zaoxing','wk'] + (['lao'] if group=='二十一个' else []):
        (tmp/(key+'.py')).write_bytes(source(f'共用/{group}村的房子/参考程序/{key}.py'))
        sys.modules.pop(key,None)
    sys.path.insert(0,str(tmp))
    import 造型
    return 造型


def read(fp, skip=False):
    size,n=struct.unpack('<II',fp.read(8))
    if skip:
        fp.seek(n,1)
        return
    data=zlib.decompress(fp.read(n))
    assert len(data)==size
    return np.frombuffer(data,'<f4')


def records(folder, layer, layer_id=None):
    wheat = folder.parent.name=='wheat'
    meta=json.loads((folder/('village.json' if wheat else layer+'.json')).read_bytes())
    for j,stream in enumerate([meta['homes']] if wheat else meta['streams']):
        path=folder/('homes.bin' if wheat else layer+f'{j:02}.bin')
        with path.open('rb') as fp:
            if wheat:read(fp,True)
            for part,i in stream:
                if wheat:
                    part,_,i=part.partition('#')
                    i=int(i or -1)
                offset=fp.tell()
                needed = (part in ('lampglass','traffic') if layer=='town_traffic' else i==layer_id)
                v,n,c=(read(fp,not needed) for k in range(3))
                if not wheat:read(fp,True)
                if needed:
                    yield part,path.relative_to(GAME).as_posix(),offset,v.reshape(-1,3,3),c.reshape(-1,3,4)
            assert fp.tell()==path.stat().st_size

def triangles(poly):
    return [(poly[0],poly[j],poly[j+1]) for j in range(1,len(poly)-1)]


class Mesh:
    def __init__(self):
        self.layers=defaultdict(list)

    def face(self, color, poly, layer="Joinery"):
        for tri in triangles(poly):
            self.layers[layer].append((tri,color))

    def stick(self, a,b,r,t,color, sides=9):
        start=np.array(a)
        end=np.array(b)
        u=end-start
        u=u/np.linalg.norm(u)
        s=np.cross(u,(0,1,0) if abs(u[1])<.95 else (1,0,0))
        s=s/np.linalg.norm(s)
        normal=np.cross(u,s)
        basis=[s*cos(2*pi*k/sides)+normal*sin(2*pi*k/sides) for k in range(sides)]
        lo=[start+r*e for e in basis]
        hi=[end+t*e for e in basis]
        for j in range(sides):
            self.face(color,[lo[j-1],lo[j],hi[j],hi[j-1]])
        self.face(color,lo[::-1])
        self.face(color,hi)

    def assemble(self,slot,base,angle):
        triangles,colors=zip(*self.layers[slot])
        c,s=cos(angle),sin(angle)
        matrix=np.array([[c,0,s],[-s,0,c],[0,1,0]])
        points=np.array(triangles)@matrix+base
        paint=np.array([list(bytes.fromhex(c.lstrip('#')))+[255] for c in colors],dtype='f')/255.
        return points,np.repeat(paint[:,None,:],3,axis=1)


def shed_details(mesh,key):
    rod=mesh.stick
    if key==17256:
        # A fallen bough follows the roof fall. Lichen hugs the upper arc.
        twig=[(-.07,-2.46,3.04), (.25,-1.81,2.89), (.56,-1.14,2.65),
              (.67,-.51,2.55),(.93,.23,2.36)]
        for j in range(4):
            a,b=twig[j:j+2]
            rod(a,b,.134-.016*j,.118-.016*j,'76523b',11)
            for k in range(3):
                p=np.array(a)+(np.array(b)-a)*(.11+.31*k)+[.047,0,.087-.013*j]
                rod(p,p+[0,0,.052],.093-.009*k,.046,['86a148','92ae58','617c42'][k],8)
        rod(twig[2],(.38,-.69,2.86),.052,.029,'77533d')
        rod((.38,-.69,2.86),(.14,-.34,3.01),.03,.013,'826143')
        rod(twig[1],(.75,-1.44,2.78),.046,.026,'76523b')
        rod((.75,-1.44,2.78),(1.12,-1.4,2.56),.027,.01,'986b40')
    elif key==17241:
        # Front thatch gone. The rafters, battens and the broken edge stay.
        for j in range(6):
            x=-1.33+j*.532
            rod((x,-1.05,2.821),(x,.18,1.966),.05,.045,'704329',8)
        for slope in [.2,.61,.99]:
            y=slope-1.05
            z=2.882-.70*slope
            rod((-1.418,y,z),(1.418,y,z),.026,.023,'b68a55')
        for j in range(16):
            x=-1.426+.179*j
            length=.045+.12*(.5+.5*sin(j*7.36))
            mesh.face('c89b52',[(x,-1.05,2.931),(x+.179,-1.05,2.931),
                                (x+.15,-1.05+length,2.933-length*.7),(x+.016,-1.05+length*1.21,2.932-length*.85)])
        for j in range(6):
            # Fresh fronds lean on the wall beside the doorway.
            x=.79+.062*j
            base=np.array([x,.39+.026*sin(j),-.086])
            tip=np.array([x+.09*sin(j*2),.058,1.14+.19*cos(j*5)])
            rod(base,tip,.017,.007,'91a94f')
            for k in range(8):
                t=.21+.096*k
                p=base+t*(tip-base)
                w=.12*sin(pi*t)
                for sign in (-1,1):
                    mesh.face(['719a44','8ab353','74a366'][j%3],
                              [p,p+[sign*w,.026,.14],p+[sign*w*.98,.04,.194],p+[0,-.004,.063]])
        rod((.71,.348,.32),(1.18,.347,.32),.019,.017,'cfaa73')
    elif key==17188:
        # The base is a raised 80 cm stone sill in the regional reference.
        # Lift only the two front boards bordering the emerging culms.
        # The front woven panel is missing, leaving the back of the hut
        # visible through a bamboo frame with the two hinge pins still fixed.
        for side in (-1,1):
            x=side*.48
            rod((x,-.45,.76),(x,-.45,1.98),.05,.046,'956444')
            for z in (.87,1.33,1.84):
                rod((x,-.45,z),(x,-.45,z+.028),.056,.054,'c99b63')
        for x in (-.98,-.47,.025,.52,.98):
            rod((x,.096,.02),(x,.096,.80),.026,.023,'957d61')
        for h in (.25,.511,.767):
            rod((-.998,.102,h),(.998,.102,h),.022,.022,'857358')
        for z in (.98,1.76):
            rod((.469,-.397,z),(.469,-.397,z+.072),.016,.016,'635641')
        rod((-.49,-.45,1.934),(.49,-.45,1.934),.037,.037,'b18452')
        for j in range(11):
            x=-.91+.166*j
            lift=[0,.08,.196,.073,0,0,0,0,0,0,0][j]
            for a,b,lo,hi in [(-2.15,-.49,.814,.815),(-.49,-.187,.815,.82+lift),(-.187,.085,.82+lift,.815)]:
                mesh.face('ac7d54' if j%2 else 'bd915f',[(x,a,lo),(x+.16,a,lo),(x+.16,b,hi),(x,b,hi)])
        for j,(x,y,h) in enumerate([(-.32,-.124,1.92),(-.475,-.204,1.68),(-.678,-.17,1.46)]):
            for k in range(5):
                z=.782+(h-.78)*k/5
                p=[x,y,z]
                rod(p,(x,y,z+(h-.78)/5),.041,.039,'61854c')
                rod(p,(x,y,z+.028),.047,.045,'a0b762')
            for k in range(4):
                side=(-1)**k
                p=np.array([x,y,h-.17*k])
                tip=p+[.214*side,.111,.19]
                rod(p,tip,.009,.003,'78964c',6)
                mesh.face('759946',[tip,tip+[.114*side,.029,.106],tip+[.33*side,.09,.091],tip+[.09*side,.066,.025]])
    elif key==17235:
        for x in (-1.26,1.26):
            for y in (.06,-2.13):
                rod((x,y,-.62),(x,y,1.927),.07,.069,'815a3f',8)
                rod((x,y,-.6),(x,y,.27),.084,.079,'594937',8)
        for x in (-1.15,-.866,-.326,.46,.836):
            rod((x,.013,.22),(x,.013,1.966),.012,.012,'966840',6)


def finish_boards(mesh, model, key, palette):
    # Give each timber seam its own narrow face. Do not touch the outline,
    # the surveyed opening or the independently modelled metal roof types.
    rod=mesh.stick
    if 'dr0' in model or 'dr1' in model:
        label='dr0' if 'dr0' in model else 'dr1'
        face=np.array(model[label][0])
        low,high=face.min(axis=0),face.max(axis=0)
        if low[1]>.02 and high[1]-low[1]<.001:
            z=low[1]+.015
            color=np.array(list(bytes.fromhex(palette[label][1:])))
            seam=bytes((color*.69).astype('u1')).hex()
            for k in range(1,6):
                x=low[0]+k*(high[0]-low[0])/6
                rod((x,z,low[2]+.025),(x,z,high[2]-.023),.006,.006,seam,5)
            for h in (.259,1.522):
                rod((low[0]-.039,z+.018,h),(low[0]+.21,z+.018,h),.023,.011,'46463c',7)
                rod((low[0]-.045,z+.013,h-.042),(low[0]-.045,z+.013,h+.042),.017,.016,'55483b',9)
                for dx in (.052,.147):
                    rod((low[0]+dx,z+.019,h),(low[0]+dx,z+.044,h),.009,.009,'c1a066',7)
    for name in ('ro0','ro1'):
        for face in model.get(name,[]):
            corners=np.array(face)
            if len(face)!=4 or np.ptp(corners[:,2])<.39:continue
            along=np.ptp(corners,axis=0)
            axis=int(along[1]>along[0])
            if min(along[:2])<.81:continue
            base=corners[np.argsort(corners[:,axis])[:2]]
            a,b=sorted(base,key=lambda p:p[2])
            if b[2]-a[2]<.37:continue
            if key==17241 and b[1]<a[1]:continue
            # Ridge, shadowed fascia and hand laid battens stop just before the verge.
            delta=np.eye(3)[axis]
            shift=delta*along[axis]
            for level in (.12,.34,.56,.78):
                p=a+(b-a)*level+[0,0,.004]
                tint=np.array(list(bytes.fromhex(palette[name][1:])))
                rod(p+.045*delta,p+shift-.045*delta,.009,.009,bytes((tint*.79).astype('u1')).hex(),6)


def shed(group,gen,name,key,folder):
    spec=json.loads(source(f'共用/{group}村的房子/造型输入/{name}.json'))
    design=next(s for s in json.loads(source(f'{name}/房子/{name}.json')) if s['编号']==key)
    main=next(p for p in spec['房子'] if p['id']==key and p['main'])
    assert main['kind']=='shed' and spec['塌的小棚']==(key if key in SPECIAL else None)
    if key in SPECIAL:
        # The supplied ruined() still draws the old generic wreck. Start from
        # an intact local frame, then apply the damage described by this ID.
        spec['塌的小棚']=None
        main['ok']='1'*90
    assert key==next(gen.build(spec,{key}))
    parts=list(records(folder,'houses',key))
    panel=next((row[0] for row in parts if row[0].startswith('Panel_')),None)
    mesh=Mesh()
    for material,faces in gen.wk.M.items():
        for face in faces:
            if key==17188 and material=='wa0' and np.mean(face,axis=0)[1]>-1.0:continue
            if key==17241 and material in ('ro0','sof') and np.mean(face,axis=0)[1]>-1.05:continue
            slot='Timber' if material in ('wood','woodd','sof','rim','bm1','bal') else 'Joinery'
            if panel and material.startswith('ro'):slot=panel
            mesh.face(spec['颜色'][material],face,slot)
    finish_boards(mesh,gen.wk.M,key,spec['颜色'])
    shed_details(mesh,key)
    # Ground height in the game includes approved grade fixes. Orientation is
    # door-relative in the new brief, not necessarily the legacy pivot angle.
    meta='village' if folder.parent.name=='wheat' else 'houses'
    anchor=json.loads((folder/(meta+'.json')).read_bytes())['anchors'][str(key)]
    x,y=design['位置']['门面正中']
    assert hypot(anchor[0]-x,anchor[2]-y)<1.6
    assert set(mesh.layers)=={row[0] for row in parts},(key,mesh.layers.keys())
    for slot,path,offset,old,_ in parts:
        v,c=mesh.assemble(slot,[x,anchor[1],y],main['a'])
        if key==17235:
            # Grounded left post, 21 cm subsidence on the saturated side.
            t=(v[:,:,0]-x)*cos(main['a'])+(v[:,:,2]-y)*sin(main['a'])
            v[:,:,1]-=.21*(t/2.6+.5)
        put(path,offset,old,0,len(old),v,c,key)
    return x,y

LAMP={'oyster':'修复货车擦碰处，凹痕配双铁箍', 'sail':'常年风向，轻倾 2.4°',
      'snowgate':'积雪挤压，向下层海堤步道外侧倾 1.7°', 'shingle':'埋浅，脚下加石圈，倾 1.3°'}
changes=defaultdict(list)
bulbs={}
payload=bytearray()


def put(path,offset,old,start,count,v,c,owner):
    v=np.asarray(v,dtype='<f4')
    normal=np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
    length=np.linalg.norm(normal,axis=1)
    ok=length>1.e-8
    n=np.repeat((normal[ok]/length[ok,None])[:,None,:],3,axis=1)
    assert ok.any() and np.isfinite(v).all() and np.isfinite(n).all()
    changes[path].append([offset,len(old),start,count,len(payload),int(ok.sum()),
                          old[start,0].tolist(),owner])
    for channel in (v[ok],n,c[ok]):payload.extend(channel.astype('<f4').tobytes())


def lamp(group,name,folder,xy):
    slug=folder.name
    if group!='十四个' and slug!='shingle':
        wheat=folder.parent.name=='wheat'
        info=json.loads((folder/('village.json' if wheat else 'town_traffic.json')).read_bytes())
        lamps=info['lights' if wheat else 'lamps']
        assert any(p[0]==xy[0] and p[2 if wheat else 1]==xy[1] for p in lamps)
        return '核对原灯直立，保留'
    info=json.loads((folder/'town_traffic.json').read_bytes())
    x,y=xy
    index,light=min(enumerate(info['lamps']),key=lambda p:hypot(p[1][0]-x,p[1][1]-y))
    dx,dy=light[0]-x,light[1]-y
    radius=hypot(dx,dy)
    # The unmodified metal foot is the first 24 triangles of the exact
    # fixture. Lantern and emissive glass were exported in two batches.
    selected={}
    for slot,path,offset,v,c in records(folder,'town_traffic'):
        hit=np.flatnonzero((np.linalg.norm(v[:,:,[0,2]]-xy,axis=2).max(axis=1)<.86)&
                           (v[:,:,1].min(axis=1)>light[2]-4.2))
        if not hit.size:continue
        assert slot not in selected and len(hit)==hit[-1]-hit[0]+1
        assert len(hit)==(258 if slot=='traffic' else 24)
        selected[slot]=(path,offset,v,c,hit)
    assert len(selected)==2
    _,_,v,_,ix=selected['traffic']
    base=float(v[ix[:24],:,1].min())+.44
    origin=np.array([x,base+.19,y])
    old=np.array([dx,light[2]-origin[1],dy])
    height=np.linalg.norm(old)
    assert radius < .0001 or abs(radius/height-sin(.113))<.0001
    lateral=np.array([dx/radius,0.,dy/radius]) if radius>.0001 else np.array([1.,0.,0.])
    angle={'shingle':1.3,'sail':2.4,'snowgate':1.7}.get(slug,0.)*pi/180
    if slug=='snowgate':
        from shapely.geometry import shape,Point
        roads=json.loads(source(name+'/地图/道路.geojson'))['features']
        p=Point(x,y)
        line=min((shape(f['geometry']) for f in roads if f['geometry']['type']=='LineString'),
                 key=lambda g:g.distance(p))
        target=line.interpolate(line.project(p))
        # On the lower quay the drifts sit against the wall. The road above
        # is over 10 m away, so lean toward the open side of the promenade.
        lateral=np.array([target.x-x,0.,target.y-y])/p.distance(target)
        if p.distance(target)>10.:lateral=-lateral

    def orient(u,theta):
        axis=np.array([0,1.,0])
        return (np.eye(3)+(np.outer(axis,axis)+np.outer(u,u))*(cos(theta)-1)+
                (np.outer(axis,u)-np.outer(u,axis))*sin(theta))
    # Row vectors; undo the old rotation exactly about the socket.
    undo=orient(np.array([dx,0,dy])/radius,-.113) if radius>.0001 else np.eye(3)
    lean=orient(lateral,angle)
    bulbs[slug]=[index,(old@undo@lean+origin).tolist()]
    for slot,(path,offset,v,c,hit) in selected.items():
        start=int(hit[0])
        points=(v[hit]-origin)@undo@lean+origin
        paints=c[hit]
        if slot=='traffic':
            points[:24]=v[hit[:24]]
            if slug in ('oyster','shingle'):
                mesh=Mesh()
                if slug=='shingle':
                    for i in range(9):
                        a=2*pi*i/9
                        pos=np.array([.284*cos(a),.284*sin(a),-.09])
                        mesh.stick(pos,pos+[0,0,.207+.032*sin(i*7.26)],.11,.084,
                                   ['c1a98d','94826e','b7a588'][i%3],7)
                else:
                    # A crushed section of metal between two collars, with
                    # independent bolt heads on the flanges.
                    col=bytes(np.rint(paints[24,0,:3]*255).astype('u1')).hex()
                    rings=[(0,.157,.099),(0,.708,.095),(-.024,.815,.081),(-.036,.906,.078),
                           (-.012,.973,.084),(0,1.046,.092),(0,height+.19-.269,.074)]
                    for (u,z,r),(u2,z2,r2) in zip(rings,rings[1:]):
                        mesh.stick((u,0,z),(u2,0,z2),r,r2,col,12)
                    for z in (.716,1.045):
                        mesh.stick((0,0,z-.052),(0,0,z+.052),.119,.119,'53636b',16)
                        mesh.stick((.111,0,z),(.139,0,z),.025,.023,'b6b8ab',6)
                    points=np.concatenate((points[:24],points[48:]))
                    paints=np.concatenate((paints[:24],paints[48:]))
                extra,paint=mesh.assemble('Joinery',[x,base,y],0.)
                points=np.concatenate((points,extra))
                paints=np.concatenate((paints,paint))
        else:
            # The midpoint of the two glass rings is the light pivot.
            aligned=(points-origin)@lean.T
            pivot=(aligned.min((0,1))+aligned.max((0,1)))*.5
            assert np.linalg.norm(pivot-[0,height,0])<.003,(slug,pivot,height)
        put(path,offset,v,start,len(hit),points,paints,'lamp:'+slug)
    return LAMP.get(slug,'扶正原灯')


def main():
    rows=[]
    for villages,group in [(V14,'十四个'),(V21,'二十一个')]:
        with tempfile.TemporaryDirectory() as tmp:
            mod=reference(group,Path(tmp))
            for name,slug in villages.items():
                key,xy,description=brief(name)
                assert bool(description)==(slug in LAMP),name
                folder=GAME/('wheat' if (GAME/'wheat'/slug).exists() else 'town')/slug
                if key:
                    x,y=shed(group,mod,name,key,folder)
                    title=f'{key} ({x}, {y})'
                    job=SPECIAL.get(key,'按村屋造型恢复')
                else:title=job='—'
                reason=lamp(group,name,folder,xy)
                rows.append(f'| {name} | {title} | {job} | ({xy[0]}, {xy[1]}) | {reason} |')
    assert len(rows)==35 and len(bulbs)==15
    # Four border sheds were also exported in the neighbouring city bank.
    # Hide only those records in the combined world, not in a standalone town.
    duplicate=defaultdict(dict)
    for slug,key in [('cherry',17157),('crane',17183),('maple',17175),('antler',17182)]:
        for _,path,offset,vertices,_ in records(GAME/'town'/slug,'houses',key):
            duplicate[path][offset]=[key,len(vertices),0,len(vertices)]
        # The same four border lights were also packed by the city exporter.
        home={17157:'nori',17183:'cedar',17175:'persimmon',17182:'barley'}[key]
        district=GAME/'town'/slug
        coords=json.loads((district/'town_traffic.json').read_bytes())['lamps']
        _,(x,_,y)=bulbs[home]
        lights=[q for q in coords if hypot(q[0]-x,q[1]-y)<.06]
        assert len(lights)==1
        x,y,z=lights[0]
        slots=[]
        for slot,path,offset,v,_ in records(district,'town_traffic'):
            mask=np.linalg.norm(v[:,:,[0,2]]-[x,y],axis=2).max(axis=1)<.78
            hit=np.flatnonzero(mask & (v[:,:,1].min(axis=1)>z-4.2))
            if not len(hit):continue
            assert len(hit)==hit[-1]-hit[0]+1
            assert len(hit) in ((12,24) if slot=='lampglass' else (252,258))
            duplicate[path][offset]=['lamp:'+home,len(v),int(hit[0]),len(hit)]
            slots.append(slot)
        assert slots==['lampglass','traffic']
    assert sum(map(len,duplicate.values()))==30
    meta=json.dumps([changes,bulbs,duplicate],separators=(',',':')).encode()
    dest=GAME/'terrain/places/wear.bin'
    dest.write_bytes(struct.pack('<II',len(meta),len(payload))+meta+zlib.compress(payload,9))
    print('wear',len(changes),sum(map(len,changes.values())),dest.stat().st_size)
    print('\n'.join(sorted(rows)))


if __name__=='__main__':
    main()
