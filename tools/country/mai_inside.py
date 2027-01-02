"""#740 麦丘 1–8, 10. PYTHONPATH=tools/town;tools/wheat python tools/country/mai_inside.py <codex>"""
from pathlib import Path
from collections import Counter
import json,sys,zlib,math
import decor_bake as db
import interior_bake as ib

# Distance from front wall to first joist. Keep 1.25 m centres, phase
# the first beam to miss each home's fixed light and hanging rails.
START = {11091:.78,11092:.42,11093:.68,11094:.53,11095:.78,
         11096:.56,11097:.69,11098:.47,11099:.72}


# Window numbers below refer to the fixed authored furniture stream (0 based).
# Worktop ledges, kettles, logs, bedposts & the pressing board sit ABOVE
# the registered bounding height. A recess rod behind the shelving protects
# the linen; the other values are measured minimum clear hem elevations.
RECESS={11091:[1],11092:[2],11093:[2,6],11094:[3],11095:[1],
        11096:[9],11097:[5],11098:[0],11099:[1,3]}
HEM={11091:{3:1.00,7:.90},11092:{5:1.04,8:1.13},11093:{1:1.07,7:.95},
     11094:{4:.95,5:.95,8:1.02},11096:{3:1.04,6:.90,7:.90},
     11097:{6:1.04,7:.95},11098:{3:.95,9:1.13,11:1.05},11099:{0:1.07,5:1.13}}


class Wheat(db.Finish):
    def __init__(self,h,rooms):
        super().__init__(h,rooms)
        self.district='wheat'
        self.emitted=set()

    def board(self,rect,z,h,*colors,solid=False):
        if h!=.12 or colors[0]!=self.h['天花'][1]:
            return super().board(rect,z,h,*colors,solid=solid)
        x,_,u,_=rect
        if x in self.emitted:return
        self.emitted.add(x)
        top=z+h
        _,b,_,d=next((q['范围'] for q in self.h['旁边的块'] if q['范围'][0]==x),[x,0,u,self.h['深']])
        y=b+START[self.h['编号']]
        while y<d-.38:
            super().board([x,y-.095,u,y+.095],top-.17,.17,*colors)
            y+=1.25


def panels(home,r,floor,z):
    a,b,c,d=r['范围']
    w=home['宽']/2
    annex=a>=w-.001 or c<=-w+.001 or b>=home['深']-.001
    # Eight of the nine plans have a side/back room beyond the main
    # footprint. Its connecting opening goes through a 40 cm wall and
    # therefore isn't among the .12 m partitions used in the regular bake.
    skins={'S':.4,'N':home['深']-.4,'W':.4-w,'E':w-.4}
    for side,pos,lo,hi,sign in [('S',b,a,c,1),('N',d,a,c,-1),('W',a,b,d,1),('E',c,b,d,-1)]:
        along=side in 'SN'
        exterior=annex or abs(pos-skins[side])<.01
        spans=[]
        gaps=[]
        if exterior:
            spans=[(lo,hi)]
            gaps=[q for kind in ['门','窗'] for q in home['外观'][kind] if q['面']==side and bool(q.get('块'))==annex]
        else:
            for l,t,u,v in floor['隔墙']:
                if not along:l,t,u,v=t,l,v,u
                if abs((v if sign>0 else t)-pos)<.002 and u>lo and l<hi:
                    spans.append((max(lo,l),min(u,hi)))
        gaps.extend(q for q in floor['内门'] if q['向']==('u' if along else 'v')
                    and abs(q['在']-(pos-sign*(.20 if exterior else .06)))<.004)
        cuts=[(q['中']-q['宽']/2,q.get('底',0),q['中']+q['宽']/2,q.get('底',0)+q['高']) for q in gaps]
        assert r['墙']['只画']=='四面'
        for l,u in spans:
            for rect in ib.cut((l,.002,u,floor['净高']),cuts):
                yield [r['墙']['图案'],side,pos+sign*.005,z,*rect]


def build(root):
    def load(name):
        return {p['编号']:p for p in json.loads((root/'麦丘村'/name/'麦丘.json').read_bytes())}
    homes=load('房子设计/房子')
    decor=load('装修')
    bank=(ib.OUT/'wheat.bin').read_bytes()
    base=4+int.from_bytes(bank[:4],'little')
    ix={int(p[0]):p for p in json.loads(bank[4:base]) if p[0].isdigit()}
    plans=ib.OUT.parent/'furnish'
    furniture=(plans/'wheat.bin').read_bytes()
    furniture_ix=json.loads((plans/'wheat.json').read_bytes())
    lib=db.Library(root)
    totals=Counter()
    for n in START:
        home=homes[n]
        p=ix[n]
        raw=zlib.decompress(bank[base+p[8]:base+p[8]+p[9]])
        db.make(lib,home,decor[n],raw,district='wheat',finish_type=Wheat,panel_fn=panels)
        plan=lib.index['plans'][str(n)]
        plan['regions']=[[-home['宽']/2,0,home['宽']/2,home['深']]]+[q['范围'] for q in home['旁边的块']]
        a,b,_=furniture_ix[str(n)]
        furn,curtains=json.loads(zlib.decompress(furniture[a:a+b]))
        actual=Counter(q[0] for q in furn)
        expected=Counter(q['型号'] for r in home['里面'][0]['房间'] for q in r['家具'])
        assert expected==actual,(expected-actual,actual-expected)
        assigned=furn.copy()
        for r in home['里面'][0]['房间']:
            for prop in r['家具']:
                x,y,u,v=prop['范围']
                slot=next(j for j,piece in enumerate(assigned) if piece[0]==prop['型号']
                          and abs((x+u)/2-piece[1])<.015 and abs((y+v)/2+piece[3])<.015)
                assigned.pop(slot)
        assert not assigned
        # Adjust the hem where a worktop is higher than the authored full
        # drop. Never translate the worktop / stove or its collision.
        plan['rails']=[]
        for ordinal,(x,y,z,rot,width,drop,_,short) in enumerate(curtains):
            rooms=[r for r in plan['curtains'] if r[0]-.005<=x<=r[2]+.005 and r[1]-.005<=-z<=r[3]+.005]
            if not rooms:continue
            assert len(rooms)==1
            rx,rv,ru,rt,_,code=rooms[0]
            obstacles=[q for r in home['里面'][0]['房间'] if r['范围']==[rx,rv,ru,rt] for q in r['家具']]
            sill=HEM.get(n,{}).get(ordinal,0)
            for q in obstacles:
                l,t,u,v=q['范围']
                mx,my=(width/2+.1,.085) if abs(rot-1.570796)>.001 and abs(rot+1.570796)>.001 else (.085,width/2+.1)
                if l-mx<x<u+mx and t-my<-z<v+my and q['高']<1.1:sill=max(sill,q['高']+.04)
            inset=ordinal in RECESS[n]
            lower=.16 if inset and not short else 0
            span=width-.32 if inset else width
            if inset:
                sill=max(1.01,sill)
                for model,px,py,pz,angle,ink,box in plan['items']:
                    along=(px-x)*math.cos(rot)-(pz-z)*math.sin(rot)
                    inward=(px-x)*math.sin(rot)+(pz-z)*math.cos(rot)
                    if model.startswith('台_') and abs(along)<width*.5+.08 and abs(inward)<.22:
                        sill=max(sill,py+lib.info[model]['盒'][5]+.035)
            fall=min(drop,round(y-lower-sill,4))
            assert fall>.14,(n,ordinal,fall)
            plan['rails'].append([x,y,z,rot,span,fall,code,short,inset,lower])
        counts=Counter(items=len(plan['items']),lights=len(plan['lights']),rugs=len(plan['rugs']),
                       rails=len(plan['rails']),furniture=len(furn),solids=sum(bool(q[-1]) for q in plan['items']))
        print(n,dict(counts))
        totals+=counts
    assert totals['items']==530 and totals['rugs']==28 and totals['lights']==35
    dest=db.DEST.with_name('mai.bin')
    header=json.dumps(lib.index,separators=(',',':'),ensure_ascii=False).encode()
    dest.write_bytes(len(header).to_bytes(4,'little')+header+lib.data)
    print('nine homes',totals,'models',len(lib.index['models']),'bytes',dest.stat().st_size)

if __name__=='__main__':build(Path(sys.argv[1]))
