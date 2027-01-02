"""#740 落羽村 20 号路. python tools/country/luoyu_inside.py <codex> [<common codex>]"""
from pathlib import Path
from collections import Counter
import json,sys,zlib,math
import decor_bake as db
import interior_bake as ib
from mai_inside import panels
from luoyu_quills import Library

# Window stream ordinals. Recess behind tall cases; raise the cloth hem
# only where the stove, bedding or worktop extends beyond its footprint.
RECESS={12309:[3,9,10],12310:[8],12311:[],12312:[2],12313:[0,1],12314:[],12315:[0],12316:[5]}
HEM={12309:{0:.90,1:.85,2:1.34,11:1.025},12310:{10:1.04,11:1.025},12311:{0:.86,3:1.04,8:.86,9:1.68,10:1.04},
     12312:{1:.89},12313:{7:1.04},12314:{0:1.04,5:1.025,7:1.025,8:1.04,10:1.04,11:1.77,12:1.04},
     12315:{2:1.04,3:1.75,5:1.04,8:.86,10:1.04,13:.86},12316:{2:1.33,3:.85}}


class Feathers(db.Finish):
    def __init__(self,h,rooms):
        super().__init__(h,rooms)
        self.district='luoyu'
        self.front=rooms[0]

    def box(self,x,y,z,w,d,h,*args,**kwargs):
        # Replace the old exposed pendant tie at 2.43, not the ceiling.
        if h==.112 and abs(z-(2.43-.056))<.001:return
        return super().box(x,y,z,w,d,h,*args,**kwargs)

    def flat(self,r,f):
        super().flat(r,f)
        a,b,c,d=self.front['范围']
        # The flag and kite rods run parallel to the ridge. Suspend each
        # from a beam, using two ties at the actual eyelet line.
        lamps=[p for p in self.front['东西'] if p[0].startswith("灯_")]
        bars=[p for p in self.front['东西'] if p[0].startswith("大_横杆")]
        _,x,y,h,_,_=lamps[0]
        self.rod((x,y,h-.008),(x,y,2.79),.007,'554231')
        for _,u,v,z,angle,_ in (bars or lamps):
            along=(angle==0) if bars else c-a<=d-b
            self.box(u if not along else (a+c)/2, v if along else (b+d)/2,2.82,
                     c-a+.08 if along else .108, .108 if along else d-b+.08,.12,'826145')
            # Return the beam ends to the original partition head.
            for edge in ([a,c] if along else [b,d]):
                x0,y0=(edge,v) if along else (u,edge)
                self.box(x0,y0,2.59,.083,.083,.36,'826145')
            if bars:
                for end in [-1.68,1.68]:
                    xy=(u+end,v) if along else (u,v+end)
                    self.rod((*xy,z),(*xy,2.79),.008,'78512e')


def build(root):
    homes={h['编号']:h for h in ib.designs(root,'luoyu')}
    decor={r['编号']:r for r in json.loads((root/'落羽村/装修/落羽村.json').read_bytes())}
    bank=(ib.OUT/'luoyu.bin').read_bytes()
    base=4+int.from_bytes(bank[:4],'little')
    ix={int(p[0]):p for p in json.loads(bank[4:base]) if p[0].isdigit()}
    plans=ib.OUT.parent/'furnish'
    furniture=(plans/'luoyu.bin').read_bytes()
    furniture_ix=json.loads((plans/'luoyu.json').read_bytes())
    lib=Library(Path(sys.argv[2]) if len(sys.argv)>2 else root)
    lib.index['quills']=[lib.feather(False),lib.feather(True)]
    totals=Counter()
    for n in RECESS:
        home=homes[n]
        p=ix[n]
        raw=zlib.decompress(bank[base+p[8]:base+p[8]+p[9]])
        db.make(lib,home,decor[n],raw,district='luoyu',finish_type=Feathers,panel_fn=panels)
        plan=lib.index['plans'][str(n)]
        plan['id']=n
        plan['regions']=[[-home['宽']/2,0,home['宽']/2,home['深']]]+[q['范围'] for q in home['旁边的块']]
        a,b,_=furniture_ix[str(n)]
        furn,curtains=json.loads(zlib.decompress(furniture[a:a+b]))
        actual=Counter(q[0] for q in furn)
        expected=Counter(q['型号'] for r in home['里面'][0]['房间'] for q in r['家具']+r.get('墙上',[]))
        assert expected==actual,(expected-actual,actual-expected)
        assigned=furn.copy()
        for r in home['里面'][0]['房间']:
            for prop in r['家具']+r.get('墙上',[]):
                x,y,u,v=prop['范围']
                slot=next(j for j,piece in enumerate(assigned) if piece[0]==prop['型号']
                          and abs((x+u)/2-piece[1])<.015 and abs((y+v)/2+piece[3])<.015)
                assigned.pop(slot)
        assert not assigned
        # Adjust the hem where a worktop is higher than the authored full
        # drop. Never translate the worktop / stove or its collision.
        plan['rails']=[]
        # Old wall textiles and dried bouquets behind the new shelves.
        # Trim only their vertical fall. All source anchors remain fixed.
        plan["returns"]=[]
        control={
            12310:[(-3.87,-3.77,.63),(-3.82,-1.06,.5)],
            12311:[(2.84,-3.25,.29)],
            12315:[(-4.67,-3.565,.63),(-1.7,-8.12,.5)],
            12316:[(2.525,-.43,.63)]}
        for key,x,y,z,*_ in furn:
            for u,v,scale in control.get(n,[]):
                if abs(x-u)<.001 and abs(z-v)<.001:
                    assert key.startswith(("墙上的小架子","挂毯","倒挂"))
                    plan['returns'].append([x,y,z,scale])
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
    assert totals['items']==324 and totals['lights']==34
    dest=db.DEST.with_name('luoyu.bin')
    header=json.dumps(lib.index,separators=(',',':'),ensure_ascii=False).encode()
    dest.write_bytes(len(header).to_bytes(4,'little')+header+lib.data)
    print('eight homes',totals,'models',len(lib.index['models']),'bytes',dest.stat().st_size)

if __name__=='__main__':build(Path(sys.argv[1]))
