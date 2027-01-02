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
         "flowers":["花桶台阶_C",24882,[2688]],
         "flowerTable":["货桌_flower",6216,[31]],
         "flowerDesk":["柜台_flower",1590,[2235,5771,5772]],
         "oven":["大烤炉_C",96,[3301]],"bread":["面包斜架_C",2204,[2252]],
         "ironTable":["货桌_iron",4944,[31]],"rings":["货架_iron",7792,[31]],
         "ironDesk":["柜台_iron",1272,[5771,5772,2235]]}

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


def generate(name,key):
    _,n,keep=mapping[name]
    assert len(next(geos(key))[1])==n
    if name in ('oven','bread','ironTable','rings','ironDesk'):
        from decor_shop import bakehouse,bread,fittings
        if name=='oven':bakehouse()
        elif name=='bread':
            _,verts,_,_,slots,_=next(geos(key))
            bread(verts,slots[:,0])
        else:fittings(name,components(key))
        return
    if name=='tea':
        # station.gd fits the first five boards and last board inside the stiles.
        _,verts,_,_,slots,_=next(geos(key))
        assert np.all(slots[:192,0]==8201) and not np.any(slots[192:,0]==8201)
        boards=verts[:192].reshape(8,24,3)
        assert np.allclose(np.ptp(boards,axis=1),
            [[1.2,.025,.35]]*5+[[.03,1.95,.35]]*2+[[1.2,1.95,.02]],atol=1e-6)
    if name.startswith('flower'):
        from decor_flowers import arrangement
        arrangement(name,components(key),palette)
        return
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
        if name=='copper':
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
            # Rolled feet, a short shoulder and a fitted, recessed brass lid.
            # Keep the recorded 170 mm body + 30 mm lid for each canister.
            shoulder={8202:.78,8204:.87,8205:.72,8206:.82}[slot]
            neck={8202:.77,8204:.84,8205:.73,8206:.8}[slot]
            turn([(0,.82),(.012,.91),(.029,.94),(.049,.94),(.065,.91),
                  (.087,.965),(.13,.99),(.24,1),(shoulder,1),
                  (shoulder+.05,.972),(.954,neck),(.98,neck-.03),(1,neck-.03)],c,METAL)
            turn([(1,neck),(1.012,neck+.035),(1.046,neck+.035),(1.055,neck),
                  (1.126,neck),(1.15,neck-.028),(1.16,neck-.1),
                  (1.14,neck-.16),(1.14,.31),(1.17647,.21),(1.17647,.14)],'bc884d',METAL)
        elif name=='tea':
            # Porcelain foot ring, flaring lip, and an actual concave interior.
            turn([(0,.42),(.03,.46),(.12,.46),(.16,.52),(.27,.69),
                  (.47,.82),(.78,.93),(.96,1),(1,.99),(1,.95),
                  (.95,.925),(.75,.87),(.48,.76),(.32,.61),(.24,.4),(.23,.15)])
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
