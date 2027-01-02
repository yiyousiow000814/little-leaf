"""#740 f26bba94, Road 21. Reconcile the existing wall/door/furniture survey.
PYTHONPATH=tools/town;tools/wheat python tools/country/qiaotou_inside.py <codex>
"""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import json,sys,zlib,math
import decor_bake as db
import interior_bake as ib
import furnish
from mai_inside import panels
from luoyu_quills import Library
import qiaotou_detail

# Fixed opening order within each individual interior. Hem elevations above
# each floor, measured against the actual top of the objects at that window.
HEM={
    11735:{1:1.15,8:.99,9:1.79,10:1.05,13:.93,14:.82,17:1.94,18:1.32,19:1.79,21:1.02},
    11736:{4:1.05},
    11737:{0:1.60,2:2.04,3:1.05,5:1.69,10:1.05,11:1.04,13:1.61,15:1.03,16:.95,19:.91,22:1.06,24:1.04,25:1.05},
    11738:{0:1.76,1:1.32,5:1.98,7:1.06,9:1.76,10:.92,12:1.05},
    11739:{2:1.07,5:1.05,8:1.09,10:1.05},
    11740:{5:.91,6:1.03,8:1.04,10:.92,11:.91},
    11741:{1:.95,3:1.76,4:1.76,6:1.05},
    11742:{0:1.96,3:1.77,7:1.76,10:1.77,11:.95,12:1.05},
    11743:{0:1.33,1:.91,2:1.79,5:1.05,7:1.05,8:.92},
    11744:{0:.94,4:1.96,12:1.74},
}
# At sinks a short panel sits behind the fixture, within the 40 cm reveal.
RECESS={11736:[7],11737:[20],11739:[6],11740:[1,4]}


# Old wall hardware competing with later display panels. Keep the
# fixings in the same horizontal location; reserve a clear vertical strip.
RETURNS={
11735:[(-2.65,1.45,-2.63,2.18,.45),(2.65,4.25,-.47,5.05,.19)],
11736:[(-3.43,1.45,-5.23,1.45,.77),(-5.63,1.45,-2.94,2.14,.50),(3.05,1.45,-2.90,2.05,.90)],
11737:[(-1.72,1.45,-3.67,2.02,.65),(-5.41,1.45,-3.56,2.08,.85),(2.92,1.45,-3.57,2.07,.59),
       (2.92,1.45,-6.9,2.08,.85),(-2.93,4.25,-.44,4.90,.54),(3.02,4.15,-.47,4.83,.47),
       (-2.93,4.25,-10.26,4.72,.76),(2.92,4.25,-10.23,4.77,.55)],
11739:[(-2.06,1.45,-2.87,1.99,.71),(2.75,1.45,-4.72,2.07,.87)],
11740:[(-2.75,1.45,-.47,1.45,.77),(3.33,1.35,-3.06,2.06,.61),(-3.84,1.45,-3.13,2.01,.88)],
11741:[(-1.22,1.45,-.47,1.45,.77)],
11742:[(1.35,4.25,-.44,4.83,.73),(3.61,4.25,-7.,4.81,.82)],
11743:[(-2.63,1.45,-.98,2.04,.64)],
11744:[(-1.22,1.45,-.47,1.45,.77),(2.90,1.45,-5.52,2.24,.34)]}

def layer(home,k,z):
    item=dict(home,外观=deepcopy(home['外观']))
    for field in ('门','窗'):
        item['外观'][field]=[w for w in item['外观'][field] if w['层']==k]
        for w in item['外观'][field]:
            if '底' in w:w['底']-=z
    return item

def openings(home,r,floor,z):
    return panels(layer(home,r['层'],z),r,floor,z)

class Stone(db.Finish):
    def __init__(self,h,rooms):
        super().__init__(h,rooms)
        self.district='qiaotou'
        self.rooms=rooms

    def flat(self,r,f):
        super().flat(r,f)
        for room in self.rooms:
            if room['层']!=f+1:continue
            for kind,u,v,z,angle,_ in room['东西']:
                if kind.startswith('挂_小旗'):
                    # The authored bunting cord begins 23 mm below the pole.
                    # Return it to two hanging loops on the original rail.
                    for sign in (-1,1):
                        a=math.radians(angle)
                        xy=u+sign*.44*math.cos(a),v+sign*.44*math.sin(a)
                        self.rod((*xy,z-.031),(*xy,z+.005),.0038,'8a6041')

def dress(lib,home,plan,furn,existing):
    n=home['编号']
    plan['id']=n
    plan['fit']=[p[:4] for p in furn if p[0] in lib.index['craft']]
    plan['returns']=RETURNS.get(n,[])
    for x,y,z,dest,scale in plan['returns']:
        src,=[p for p in furn if p[1:4]==[x,y,z]]
        assert src[0].startswith(('墙钟','排着','挂着的辣椒'))
    for obj in plan['items']:
        # Keep lamps on both floors, without passing the first pendant's
        # upper cable end through the upstairs boards.
        if n==11735 and obj[0]=='灯_高低三盏':
            obj[2]=2.789
    plan['regions']=[[-home['宽']/2,0,home['宽']/2,home['深']]]+[q['范围'] for q in home['旁边的块']]
    plan['rails']=[]
    plan['extra']=[]
    plan['doors']=[]
    for i,floor in enumerate(home['里面']):
        z=home['层'][i]['地板高']
        for gate in floor['内门']:
            x,y=(gate['中'],gate['在']) if gate['向']=='u' else (gate['在'],gate['中'])
            plan['doors'].append([x,z+.91,-y])
        rows=list(furnish.curtains(layer(home,i+1,z),floor,z))
        if i==0:
            assert rows==existing,(rows,existing)
        for j,row in enumerate(rows):
            x,h,t,rot,width,drop,_,short=row
            ordinal=j+(len(existing) if i else 0)
            rooms=[r for r in plan['curtains'] if abs(r[4]-z)<.01 and r[0]-.005<=x<=r[2]+.005 and r[1]-.005<=-t<=r[3]+.005]
            if not rooms:continue
            assert len(rooms)==1
            code=rooms[0][-1]
            inset=ordinal in RECESS.get(n,[])
            span=width-.32 if inset else width
            fall=min(drop,round(h-z-HEM[n].get(ordinal,0),4))
            assert fall>.068,(n,ordinal,fall)
            plan['rails'].append([x,h,t,rot,span,fall,code,short,inset,0])
            if i:plan['extra'].append(row)
    # Include all floors in the match, not merely an ID and a horizontal projection.
    expected=furnish.items(home)[0]
    assert len(expected)==len(furn)
    for a,b in zip(expected,furn):
        assert a[0]==b[0] and all(abs(x-y)<.001 for x,y in zip(a[1:5],b[1:5])),(n,a,b)
    return Counter(items=len(plan['items']),lights=len(plan['lights']),rugs=len(plan['rugs']),
                   rails=len(plan['rails']),extra=len(plan['extra']),furniture=len(furn),
                   solids=sum(bool(q[-1]) for q in plan['items']),openings=len(plan['doors']))

def build(root):
    homes={h['编号']:h for h in ib.designs(root,'qiaotou')}
    decor={r['编号']:r for r in json.loads((root/'桥头村/装修/桥头村.json').read_bytes())}
    bank=(ib.OUT/'qiaotou.bin').read_bytes()
    base=4+int.from_bytes(bank[:4],'little')
    ix={int(p[0]):p for p in json.loads(bank[4:base]) if p[0].isdigit()}
    plans=ib.OUT.parent/'furnish'
    furniture=(plans/'qiaotou.bin').read_bytes()
    furniture_ix=json.loads((plans/'qiaotou.json').read_bytes())
    lib=Library(Path(sys.argv[2]) if len(sys.argv)>2 else root)
    qiaotou_detail.build(lib)
    totals=Counter()
    for n in HEM:
        home=homes[n]
        p=ix[n]
        raw=zlib.decompress(bank[base+p[8]:base+p[8]+p[9]])
        db.make(lib,home,decor[n],raw,district='qiaotou',finish_type=Stone,panel_fn=openings)
        plan=lib.index['plans'][str(n)]
        a,b,_=furniture_ix[str(n)]
        furn,curtains=json.loads(zlib.decompress(furniture[a:a+b]))
        counts=dress(lib,home,plan,furn,curtains)
        print(n,dict(counts))
        totals+=counts
    assert totals['items']==474 and totals['lights']==40
    dest=db.DEST.with_name('qiaotou.bin')
    header=json.dumps(lib.index,separators=(',',':'),ensure_ascii=False).encode()
    dest.write_bytes(len(header).to_bytes(4,'little')+header+lib.data)
    print('ten homes',totals,'models',len(lib.index['models']),'bytes',dest.stat().st_size)

if __name__=='__main__':build(Path(sys.argv[1]))
