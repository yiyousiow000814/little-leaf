"""B17. Run with the #740 codex directory on the room_windows path.
Read only the surveyed 864 wall openings, curtains, furniture and step.
"""
import sys, struct, json, zlib, math
from pathlib import Path
import numpy as np
import room_windows  # configure the local survey mesh library
import facades5 as fac
import interior_bake as ib
import furnish

base = Path(__file__).resolve().parents[2]/'game'
houses = Path(sys.argv[1])/'小叶镇/房子设计/房子/没有街名.json'
h = next(q for q in json.loads(houses.read_bytes()) if q['编号']==864)
e = h['外观']
site = h['位置']
step = site['屋里台阶']
rise = step['门槛比一楼低']
assert step['级数']==1 and len(e['窗'])==13
e['加的东西'] = [dict(名='门里台阶',级数=1,每级高=rise,踏面=step['占屋里'])]
e['门'][0]['底'] = -rise
inside,stats = ib.Home(h,'leaf').export()
assert stats==[2,9,7,18]
layout = furnish.items(h)
# Retain the hand-built window tables, pendant lights and cafe curtains.
layout[0] = [q for q in layout[0] if q[2]>2.9 or q[3]<-1.70]
layout[1] = [q for q in layout[1] if q[1]>3. or q[2]<-.41]
assert all(q[0] in json.loads((base/'town/furnish/catalog.json').read_bytes()) for q in layout[0])

angle = math.atan2(*site['往右'][::-1])
front = fac.Local(*site['门面正中'],site['一楼地板海拔'],angle,'Walls')
options = dict(leaf=True,flags=[False]*4,door=e['门颜色'])
hinges = []
for q in e['窗']:
    if '窗板' not in q:continue
    x,z,y = front.at(q['中'],0,e['层'][q['层']-1]['底']+q['底'])
    hinges.append(['864',-1,x,y,z,angle,*q['窗板每扇'],q.pop('窗板'),1])
assert len(hinges)==2
fac.WALLS['pl0'] = e['墙颜色']
for j,level in enumerate(e['层']):
    fac.walls(front,h,options,(-h['宽']/2,h['宽']/2,0.,h['深']),0,j,dict(level,料='pl0'),level['底']+level['高'])
# Rebate the jamb returns to avoid coplanar faces. The glass door is
# already attached to the entry pivot, independent of these windows.
from jambs import locate
data = bytearray()
def block(b):
    data.extend(struct.pack('<I',len(b)))
    data.extend(b)
block(json.dumps([hinges,layout],ensure_ascii=False).encode())
block(inside)
for key in ['Walls','Pane5']:
    rows = np.array(fac.mesh.groups[key],'<f4')
    # bend_shop.apply maps the original shop paint to the surveyed colour
    # on the south elevation and stucco on all other faces.
    shop = np.array(list(bytes.fromhex(e['店面']['颜色'].strip('#'))))
    rows[(rows[:,3]==shop).all(1),3]=[74,128,105]
    v = rows[:,:3,[0,2,1]].copy()
    if key=='Walls':
        q = v.reshape(-1,3)
        trim = locate(q)
        assert len(trim)==15
        for k in trim:
            along = q[k+12]-q[k+2]
            along *= .012/np.linalg.norm(along)
            q[k+np.r_[1,2,5,6,7,8,9,10,11,30,33,34]] += along
            q[k+np.r_[12,15,16,18,19,20,21,22,23,31,32,35]] -= along
        # Lower only the front door head and jamb, not the display glazing.
        local = (q-[front.x,front.h,front.y]) @ np.array([[front.c,0,front.s],[0,1,0],[front.s,0,-front.c]])
        hit = (abs(local[:,0]-.07)<.64)&(local[:,2]<.42)&(local[:,1]<2.31)
        q[hit,1] -= rise
    else:
        assert v.shape[0]==28
        v,rows = v[2:],rows[2:]
    n = np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
    n /= np.linalg.norm(n,axis=1)[:,None]
    assert np.isfinite(n).all()
    colors = np.column_stack([rows[:,3]/255.,np.ones(len(n))])
    for arr in [v,np.repeat(n,3,axis=0),np.repeat(colors,3,axis=0)]:
        block(arr.astype('<f4').tobytes())
(base/'terrain/places/restaurant864.bin').write_bytes(struct.pack('<I',len(data))+zlib.compress(data,9))
