"""Pack 星川 interiors and placements in the same local space as the city facades."""
from pathlib import Path
import json,sys,struct,zlib
from collections import Counter
import shapely as sh
import interior_bake as ib
import furnish as fu
from star_homes import designs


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
        stairs=[]
        for st in h.get('楼梯',[]):
            seg=st['每段']
            if f<st['通到'] and seg:
                self.stairs(dict(st,每层=[seg[min(i,len(seg)-1)] for i in range(st['通到']-1)]),f)
                stairs.append(st['范围'])
        for st in r.get('楼梯',[]):
            if '范围' not in st:continue
            stairs.append(st['范围'])
            if st.get('往上') and st.get('级数',0)>3:
                self.stairs(dict(st,种=st['式'],每层=[dict(升=st['升高'],级数=st['级数'])]),0)
        for room in r['房间']:
            if '范围' not in room: continue
            a,b,c,d=room['范围']
            face=room.get('地面',{})
            style=ib.WOOD if '木' in face.get('料','') else ib.TILE
            if room.get('形'):
                poly=sh.Polygon(room['形']).buffer(0)
                for rect in stairs:poly=poly.difference(sh.box(*rect))
                self.slab(poly,0,.08,face.get('颜色','#d5cdc0'),style)
                self.slab(poly,height+.06,.06,room.get('天花','#f8f4ee'),ib.PLASTER,solid=False)
            else:
                for shape in ib.cut([a,b,c,d],stairs):
                    self.board(shape,-.08,.08,face.get('颜色','#d5cdc0'),style,solid=True)
                    self.board(shape,height,.06,room.get('天花','#f8f4ee'),ib.PLASTER)
            for picture in room.get('画',[]):
                side=picture['墙']
                x,y=picture['中'],picture['在']
                w,t=picture['宽'],picture['高']
                horizontal=side in ('后','前')
                x,y=(x,y) if horizontal else (y,x)
                ang=0 if horizontal else 1.57079632679
                z=picture['中高']
                self.box(x,y,z,w,.052,t,picture['框'],ang=ang)
                self.box(x,y,z,w-.06,.054,t-.06,'e4d2a5',ang=ang)
                self.box(x,y,z-.09*t,w-.08,.056,t*.37,'819c9a',ang=ang)
                self.box(x,y,z+.22*t,.16*w,.057,t*.18,'e07a4b',ang=ang)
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
            if '吊灯' in room:
                self.lamp((a+c)/2,(b+d)/2,height)
        for rect in r.get('隔墙',[]):
            x,y,u,v=rect
            near=[q for q in r['房间'] if '范围' in q and q['范围'][0]<u+.02 and q['范围'][2]>x-.02
                  and q['范围'][1]<v+.02 and q['范围'][3]>y-.02]
            tint=near[0].get('墙色','#f2ede0') if near else '#f2ede0'
            self.wall(rect,r['内门'],height,tint,False)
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
    with (fu.TARGET/'star.bin').open('wb') as out:
        for h in designs(base):
            if not h.get('里面'):continue
            for i,record in enumerate(h['里面']):
                if '跟哪一层一样' in record:
                    h['里面'][i]={**h['里面'][record['跟哪一层一样']-1],**record}
            key=str(h['编号'])
            assert key not in index,key
            try:
                data=furniture(h)
                payload,counts=Apt(h,'star').export()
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
    fu.save('star.json',index)
    head=json.dumps(entries,separators=(',',':')).encode()
    (ib.OUT/'star.bin').write_bytes(struct.pack('<I',len(head))+head+raw)
    print(len(entries),[sum(row[i] for row in entries) for i in range(11,15)],sum(refs.values()),len(refs))
    (local/'star_models.json').write_text(json.dumps(refs,ensure_ascii=False),'utf8')
    assert not refs.keys()-catalog.keys(),list(refs.keys()-catalog.keys())[:12]
    (local/'star_regions.json').write_text(json.dumps(sorted({n for key in refs for n in catalog[key][6]})))


if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
