from decor_station import (np, Path, json, zlib, struct, sin, cos, tau, shell, pipe,
                           xyz, normals, paint, triangles, GLAZE, METAL, up, brass)

f=Path(__file__).resolve().parents[2]/'game/town/furnish/leaf.json'
cat=json.loads((f.parent/'catalog.json').read_bytes())
palette=(f.parent/'palette.bin').read_bytes()
from decor_fruit import populate

mapping={"bolts":["货桌_cloth",1152,[31]],"swatches":["柜台_cloth",216,[2235,5771,5772]],
         "harvest":["菜箱斜架_B",5176,[4531]],
         "bushels":["果筐_B",1884,[1430,1431]],
         "prepare":["备菜台_B",2072,[49,465,970,1430,1431,1800,1801,3044,3045]],
         "crateA":["木箱_B",298,[970]],
         "crateB":["木箱_B",298,[970]],
         "copper":["柜台_copper",1920,[5771,5772,2235]],
         "tea":["茶罐柜_A",3082,[8201]],
         "table":["货桌_jars",1846,[31,2023,2024]],
         "jars":["货架_jars",2944,[31,2023,2024]],
         "pots":["柜台_jars",432,[5771,5772,2235,2023,2024]],
         "flowers":["花桶台阶_C",24882,[805,2688,8011,8013,8015]],
         "flowerTable":["货桌_flower",6216,[31,805,2880,3045,2774]],
         "flowerDesk":["柜台_flower",1590,[805,2880,3045,2235,5771,5772]]}

def geos(k):
 a,n,*_=cat[k]
 with (f.parent/('meshes%d.bin'%cat[k][7] if len(cat[k])>7 else 'meshes.bin')).open('rb') as h:
  h.seek(a); b=zlib.decompress(h.read(n))
 i=0
 while i<len(b):
  l,v,t=struct.unpack_from('<3I',b,i);i+=12
  xyz=np.frombuffer(b,'f',v*3,i).reshape(-1,3);i+=v*12
  nn=np.frombuffer(b,'f',v*3,i).reshape(-1,3);i+=v*12
  uv=np.frombuffer(b,'f',v*2,i).reshape(-1,2);i+=v*8
  uv2=np.frombuffer(b,'f',v*2,i).reshape(-1,2);i+=v*8
  ix=np.frombuffer(b,'i',t,i).reshape(-1,3);i+=t*4
  yield l,xyz,nn,uv,uv2,ix
def components(k):
 for _,xyz,_,_,u,ix in geos(k):
  group=list(range(len(xyz))); by={}
  def find(i):
   while group[i]!=i:i=group[i]
   return i
  for i,j,m in ix:group[find(i)]=group[find(j)]=find(m)
  for i in range(len(group)): by.setdefault(find(i), []).append(i)
  for sel in by.values(): x=xyz[sel]; yield int(u[sel[0],0]),x


def blossom(p,r,c,s):
    for a in np.arange(5)*tau/5+s:
        axis=np.array([cos(a),0,sin(a)])
        side=np.cross(axis,up)
        # Roll the lip away from the throat and incline heads independently.
        slope=.65+.23*sin(s+a)
        shell([[p+r*(t*axis+up*(slope*t*t-.22)+w*(cos(b)*side-sin(b)*up*.35))
                for b in np.arange(5)*tau/5]
               for t,w in [(-.04,.1),(.56,.48),(.87,.41),(1,.1)]],c)
    pipe([p+r*up*t for t in [-.46,-.04,.10,.2]],r*np.array([.12,.39,.30,.09]),'f7bd53',GLAZE,7)


def generate(name,key):
    _,n,keep=mapping[name]
    assert len(next(geos(key))[1])==n
    if name in ("bolts","swatches"):
        from decor_bolts import bolts
        bolts(name=="swatches")
        return
    if name in ("harvest","bushels","prepare","crateA","crateB"):
        populate(name)
        return
    for slot,p in components(key):
        if slot in keep or len(p)<20 or slot==8203:continue
        mid=(p.min(0)+p.max(0))*.5
        x,y,z=mid
        w,h,d=np.ptp(p,axis=0)
        r=max(w,d)/2
        y-=h/2
        rgb=np.frombuffer(palette,'f',3,8+slot*48)
        c=''.join('%02x'%v for v in np.round(rgb**(1/2.2)*254).astype(int))
        def turn(profile,color=c,mode=GLAZE):
            shell([[(x+r*b*cos(a),y+h*t,z+r*b*sin(a)) for a in np.arange(24)*tau/24]
                   for t,b in profile],color,mode)
        if name.startswith('flower'):
            blossom(mid,r,c,x*48+y*35)
        elif name=='copper':
            if len(p)!=162:continue
            turn([(0,.61),(.04,.69),(.15,.78),(.36,.97),(.5,1),(.67,.91),(.8,.68),(.83,.57)],c,METAL)
            turn([(.825,.58),(.86,.64),(.89,.61),(.95,.42),(.98,.15)],brass,METAL)
            turn([(.97,.09),(1.05,.1),(1.1,.19),(1.15,.12)],'54342a',METAL)
            turn([(.015,.7),(.04,.73),(.07,.71)],brass,METAL)
            pipe([(x+a,y+b,z) for a,b in [(.059,.048),(.094,.06),(.104,.08),(.111,.108),(.12,.122),(.133,.126)]],
                 [.029,.022,.015,.012,.011,.014],c)
            pipe([(x-.077-.041*cos(a),y+.081+.045*sin(a),z)
                  for a in np.linspace(-1.96,2.13,19)],.007,'553124')
        elif name=='tea' and slot!=871:
            turn([(0,.9),(.05,1),(.88,1),(.96,.9),(1,.9)],c,METAL)
            for a in [.07,.81]: turn([(a,.992),(a+.01,1.02),(a+.025,1.01)],brass,METAL)
            turn([(.97,.97),(1.02,1),(1.10,.98),(1.13,.89),(1.14,.31)],brass,METAL)
        elif h<.067 or slot==871:
            turn([(0,.5),(.1,.51),(.22,.7),(.68,.94),(.97,1),(1,.96),(.95,.89),(.57,.81),(.22,.45)])
        else:
            turn([(0,.51),(.08,.55),(.26,.87),(.48,1),(.67,.93),(.81,.66),(.89,.51),(.97,.61),(1,.53),(.91,.42),(.47,.65)])
            turn([(.45,1.01),(.5,1.015),(.53,1)],'efdcb1')

def build():
    bank, groups = bytearray(), {}
    for name,(key,_,_) in mapping.items():
        xyz.clear()
        normals.clear()
        paint.clear()
        triangles.clear()
        generate(name,key+"@叶")
        assert len(xyz) == len(normals) == len(paint)
        assert np.isfinite(xyz).all() and np.isfinite(normals).all()
        color = np.asarray(paint, 'f')/255
        raw = (np.asarray(xyz,'<f').tobytes()+np.asarray(normals,'<f').tobytes()+
               color.astype('<f').tobytes()+np.asarray(triangles,'<i').tobytes())
        packed = zlib.compress(raw, 9)
        groups[name] = [len(bank),len(packed),len(raw),len(xyz)]
        bank.extend(packed)
    header = json.dumps(groups).encode()
    target = Path(__file__).resolve().parents[2]/'game/terrain/rooms/decor/goods.bin'
    target.write_bytes(struct.pack('<I',len(header))+header+bank)
    print(groups)


if __name__ == '__main__':
    build()
