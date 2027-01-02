"""Pack 星川 interiors and placements in the same local space as the city facades."""
from pathlib import Path
import json,sys,struct,zlib
from collections import Counter
import shapely as sh
import interior_bake as ib
import furnish as fu
from star_homes import designs
import star_junctions as fit


def floor(h,r,f):
    if '每层' in h:
        tier=h['每层'][f]
        return tier['地板'],tier['净高']
    return r['地板高'],r['层高']-.12


def furniture(h):
    levels=[]
    for f,r in enumerate(h['里面']):
        z,height=floor(h,r,f)
        loose=[dict(k,东西=k['型号'].split('_')[0]) for k in r.get('家具',[]) if '型号' in k]
        levels.append(dict(r,底=z,净高=height,房间=r['房间']+[{'家具':loose}]))
    arrangements,drapes=fu.items({'外观':{},'里面':levels})
    # Windows are measured from the first endpoint of a contour, not the
    # building origin. Recover wall-local centres before matching each room.
    for win in h.get('外观',{}).get('窗',[]):
        side=win['面']
        if side not in fu.FACING:continue
        r=levels[win['层']-1]
        x,y,u,v=win['墙']
        k=win['中']/max(.001,((u-x)**2+(v-y)**2)**.5)
        cx,cy=x+(u-x)*k,y+(v-y)*k
        along=side in 'NS'
        options=[]
        for room in r['房间']:
            if '窗帘' not in room or not room['窗帘']:continue
            a,b,c,d=room['范围']
            off={'S':(cx,b),'N':(cx,d),'W':(a,cy),'E':(c,cy)}[side]
            if not (a-.01<=off[0]<=c+.01 and b-.01<=off[1]<=d+.01):continue
            distance=abs(cx-off[0])+abs(cy-off[1])
            if distance<.74:options.append((distance,off,room['窗帘']))
        if not options:continue
        _,(u,v),style=min(options)
        top=min(win['底']+win['高']+.13,r['净高']-.12)
        drapes.append([u,round(r['底']+top,4),-v,round(fu.FACING[side],6),win['宽'],round(top-win['底']+.15,4),style,False])
    return arrangements,drapes


class Apt(ib.Home):
    def flat(self,r,f):
        h=self.h
        self.z,height=floor(h,r,f)

        stairs,lids=[],[]
        if '每层' not in h:
            stairs,lids=fit.public_openings(self,r,f,height)
        else:
            for st in h.get('楼梯',[]):
                if f<st['通到'] and st['每段']:
                    fit.turn(self,st,f)
                    stairs.append(st['范围'])
                    if f+1<st['通到']:lids.append(st['范围'])
                    else:self.board(st['范围'],height,.06,'f6f3ea',ib.PLASTER)
        paint=[]
        rugs=[]
        for room in r['房间']:
            if '范围' not in room: continue
            a,b,c,d=room['范围']
            face=room.get('地面',{})
            style={'木地板':ib.WOOD if c-a>d-b else ib.VERTICAL,'地毯':ib.RUG,
                   '水磨石':ib.PLASTER,'水泥':ib.PLASTER}.get(face.get('料'),ib.TILE)
            tint=face.get('颜色','#d5cdc0')
            ceil=room.get('天花','#f8f4ee')
            if '形' in room or '形状' in room:
                base=sh.Polygon(room['形']).buffer(0) if '形' in room else fit.large_plan.polygon(room['形状'])
                deck=top=base
                for rect in stairs:deck=deck.difference(sh.box(*rect))
                for rect in lids:top=top.difference(sh.box(*rect))
                self.slab(deck,0,.08,tint,style)
                self.slab(top,height+.06,.06,ceil,ib.PLASTER,solid=False)
            else:
                for shape in ib.cut([a,b,c,d],stairs):
                    self.board(shape,-.08,.08,tint,style,solid=True)
                for shape in ib.cut([a,b,c,d],lids):
                    self.board(shape,height,.06,ceil,ib.PLASTER)
            if room.get('地毯'):rugs.append(room['地毯'])
            paint.extend(room.get('画',[]))
            for light in room.get('灯',[]):
                points=light['位置']
                for u,v in points if points and isinstance(points[0],list) else [points]:
                    z=height-.074
                    if light['种']=='长条灯':
                        self.box(u,v,z,1.2,.14,.08,light['光'],ib.GLOW)
                    elif '吊灯' in light['种']:
                        z=light['底']
                        self.rod((u,v,height),(u,v,z+.24),.011,'544940')
                        self.box(u,v,z+.16,.53,.53,.3,light.get('颜色','#9f734c'),kind=4)
                        self.box(u,v,z,.24,.24,.15,light['光'],ib.GLOW,kind=3)
                    else:
                        self.box(u,v,z,.4,.4,.13,light['光'],ib.GLOW,kind=1)
                    self.lights.append([u,z-.09+self.z,-v])
            if room.get('吊灯'):
                nx,ny=room['吊灯']
                for i in range(nx):
                    for j in range(ny):
                        x,y=a+(i+.5)*(c-a)/nx,b+(j+.5)*(d-b)/ny
                        if '形状' in room and not sh.contains_xy(top,x,y):continue
                        if not any(l<x<o and s<y<t for l,s,o,t in lids):
                            self.lamp(x,y,height)
        all_doors=[dict(k,种='门') if k['种'] in ('住户大门','公司大门','房门','店的后门')
                   else k for k in r.get('内门',[])]
        for rect in r.get('隔墙',[]):
            x,y,u,v=rect
            near=[q for q in r['房间'] if '范围' in q and q['范围'][0]<u+.02 and q['范围'][2]>x-.02
                  and q['范围'][1]<v+.02 and q['范围'][3]>y-.02]
            tint=near[0].get('墙色','#f2ede0') if near else '#f2ede0'
            self.wall(rect,all_doors,height,tint,False)
            for q in near:
                if not q.get('墙砖'): continue
                tile=q['墙砖']
                a,b,c,d=q['范围']
                along=u-x>v-y
                span=(max(a,x),min(u,c)) if along else (max(b,y),min(v,d))
                offset=(y-.006 if d<=y+.02 else v+.006) if along else (x-.006 if c<=x+.02 else u+.006)
                axis='u' if along else 'v'
                cut=[[k['中']-k['宽']/2,0,k['中']+k['宽']/2,k['高']] for k in r['内门']
                     if k['向']==axis and abs(k['在']-offset)<.155]
                for l,s,o,t in ib.cut([span[0],0,span[1],tile['到']],cut):
                    p=(l+o)/2
                    self.box(p if along else offset,offset if along else p,(s+t)/2,o-l,.01,t-s,tile['颜色'],ib.TILE,
                             ang=0 if along else 1.57079632679)
        for art in paint:fit.gallery(self,art)
        for rug in rugs:
            self.board(rug['范围'],0,.01,rug['颜色'],ib.RUG)
        if '外观' in h:fit.balconies(self,f+1,r['内门'])
        for door in r.get('内门',[]):
            u,v=door['中'],door['在']
            along=door['向']=='u'
            x,y=(u,v) if along else (v,u)
            if door['种']=='阳台的趟门':continue
            self.box(x,y,-.045,door['宽'],.20,.083,'b9a990',ib.STONE,
                     ang=0 if along else 1.57079632679,solid=True)
            if door['种']=='电梯门':
                for sign in (-1,1):
                    a=u+sign*door['宽']*.25
                    self.box(a if along else v,v if along else a,1.05,
                             door['宽']*.5-.014,.048,2.10,'a6b4bb',ib.COPPER,
                             ang=0 if along else 1.57079632679,solid=True)
        if '每层' not in h:fit.public_objects(self,r,f)
        for panel in r.get('墙',[]):
            for block in panel['块']:
                for rings in block['形']:
                    self.slab(sh.Polygon(rings[0],rings[1:]),panel['顶'],panel['顶']-panel['底'],r['墙色'],ib.PLASTER)


def build(base,local):
    catalog=json.loads((fu.TARGET/'catalog.json').read_bytes())
    index={}
    refs=Counter()
    entries=[]
    raw=bytearray()
    total=Counter()
    local.mkdir(exist_ok=True,parents=True)
    temporary=fu.TARGET/'star.bin.new'
    with temporary.open('wb') as out:
        for h in designs(base):
            if not h.get('里面'):continue
            for i,record in enumerate(h['里面']):
                if '跟哪一层一样' in record:
                    h['里面'][i]={**h['里面'][record['跟哪一层一样']-1],**record}
            key=str(h['编号'])
            assert key not in index,key
            try:
                data=furniture(h)
                home=Apt(h,'star')
                payload,counts=home.export()
                total.update(home.totals)
                if '每层' not in h and counts[-1]:
                    # Extend public landings across short gaps where a
                    # stairwell and the next room have separate contours.
                    payload=fit.indoor_stairs.extend(payload,'star',key)
                if key in fit.entry_rooms.FRONTS or key=='7263':
                    payload=fit.threshold(key,payload)
            except Exception:
                print(key,h.get('名字'),flush=True)
                raise
            refs.update(entry[0] for entry in data[0])
            items=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
            compressed=zlib.compress(items)
            index[key]=[out.tell(),len(compressed),len(items)]
            out.write(compressed)
            packed=zlib.compress(payload,4)
            site=h['位置']
            x,y=site['门面正中']
            rects=[q['范围'] for r in h['里面'] for q in r['房间'] if '范围' in q]
            rects.extend(t['范围'] for t in h.get('体量',[]) if '范围' in t)
            if '宽' in h:rects.append([-h['宽']/2,0,h['宽']/2,h['深']])
            a,b,c,d=[fn(q[i] for q in rects) for i,fn in enumerate((min,min,max,max))]
            entries.append([key,x,site['一楼地板海拔'],y,*site['往右'],d-b,c-a,len(raw),len(packed),len(payload),*counts,a,b,c,d])
            raw.extend(packed)
            if len(index)%250==0: print(len(index),flush=True)
    assert not refs.keys()-catalog.keys(),list(refs.keys()-catalog.keys())[:12]
    temporary.replace(fu.TARGET/'star.bin')
    print(total)
    fu.save('star.json',index)
    head=json.dumps(entries,separators=(',',':')).encode()
    (ib.OUT/'star.bin').write_bytes(struct.pack('<I',len(head))+head+raw)
    print(len(entries),[sum(row[i] for row in entries) for i in range(11,15)],sum(refs.values()),len(refs))
    (local/'star_models.json').write_text(json.dumps(refs,ensure_ascii=False),'utf8')
    (local/'star_regions.json').write_text(json.dumps(sorted({n for key in refs for n in catalog[key][6]})))


if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
