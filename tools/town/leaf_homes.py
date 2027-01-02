"""Numbers for the homes of 小叶镇 that town/homes/homes.gd builds from the shared kit.
python3 tools/town/leaf_homes.py designs.json id id ...   (designs = the house design list)
Writes game/town/homes/leaf.json: the archive rows each new house replaces, and its measures."""
import json,struct,sys,zlib
from pathlib import Path
import numpy as np
game=Path(__file__).resolve().parents[2]/'game';ids=[int(i) for i in sys.argv[2:]]
designs={h['编号']:h for h in json.load(open(sys.argv[1]))}
def muted(c,to,k):   # keep the pigment of the design, take the shrillness out of it
    a=[int(c.lstrip('#')[i:i+2],16) for i in(0,2,4)];b=[int(to[i:i+2],16) for i in(0,2,4)]
    return ''.join('%02x'%round(x+(y-x)*k) for x,y in zip(a,b))
def rows():
    index=json.load(open(game/'town/leaf/houses.json'))
    for b,owners in enumerate(index['streams']):
        raw=(game/f'town/leaf/houses{b:02d}.bin').read_bytes();p=0
        for mat,who in owners:
            at=p;parts=[]
            for _ in range(4):
                size,packed=struct.unpack_from('<II',raw,p);parts.append(raw[p+8:p+8+packed]);p+=8+packed
            if who in ids:yield mat,who,f'town/leaf/houses{b:02d}.bin',at,np.frombuffer(zlib.decompress(parts[0]),'<f4').reshape(-1,3)
replace={};low={i:0. for i in ids}
for mat,who,source,at,v in rows():
    replace.setdefault(source,{})[at]=[who,mat]
    if mat=='Stone':low[who]=min(low[who],float(v[:,1].min())-designs[who]['位置']['一楼地板海拔'])
# Hedges, pavements and kerbs near these homes get the finer surface as well. Their rows also hold other gardens.
touch={}
centre=[designs[i]['位置']['门面正中'] for i in ids]
def nearby(name,kinds):
    index=json.load(open(game/f'town/leaf/{name}.json'))
    for b,owners in enumerate(index['streams']):
        source=f'town/leaf/{name}{b:02d}.bin';raw=(game/source).read_bytes();p=0
        for mat,_ in owners:
            at=p
            for k in range(4):
                size,packed=struct.unpack_from('<II',raw,p)
                if k==0 and mat in kinds and size:
                    c=np.frombuffer(zlib.decompress(raw[p+8:p+8+packed]),'<f4').reshape(-1,3,3).mean(1)[:,[0,2]]
                    if any((np.hypot(*(c-q).T)<REACH).any() for q in centre):touch.setdefault(source,{})[at]=mat
                p+=8+packed
def ground(x,z,floor):
    """Height of the surveyed ground or step under a point beside the front door."""
    best=[]
    for name in('streets','yards','houses'):
        index=json.load(open(game/f'town/leaf/{name}.json'))
        for b,owners in enumerate(index['streams']):
            raw=(game/f'town/leaf/{name}{b:02d}.bin').read_bytes();p=0
            for mat,who in owners:
                size,packed=struct.unpack_from('<II',raw,p);chunk=raw[p+8:p+8+packed]
                for _ in range(4):p+=8+struct.unpack_from('<II',raw,p)[1]
                if mat in('Shrubs','Leaves') or not size or (name=='houses' and who not in ids):continue
                t=np.frombuffer(zlib.decompress(chunk),'<f4').reshape(-1,3,3).astype(float)
                t=t[(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z)]
                for a,q,c in t:
                    m=np.array([[q[0]-a[0],c[0]-a[0]],[q[2]-a[2],c[2]-a[2]]])
                    if abs(np.linalg.det(m))<1e-7:continue
                    s,r=np.linalg.solve(m,[x-a[0],z-a[2]])
                    if s>=0 and r>=0 and s+r<=1:
                        y=a[1]+s*(q[1]-a[1])+r*(c[1]-a[1])-floor
                        if -1.6<y<.05:best.append((round(y,3),name,mat))
    return max(best)[0] if best else None
REACH=21.
nearby('yards',['Shrubs']);nearby('streets',['Sidewalk','Kerb'])
homes={}
for i in ids:
    h=designs[i];e=h['外观'];p=h['位置'];roof=e['屋顶']
    tile=roof['瓦'].split('#')[1][:6];grey=int(tile[4:],16)>int(tile[:2],16)
    base={l['层']:l['底'] for l in e['层']}
    homes[i]=dict(at=[p['门面正中'][0],p['一楼地板海拔'],p['门面正中'][1]],right=p['往右'],width=h['宽'],depth=h['深'],low=round(low[i],2),
        wall=muted(e['墙颜色'],'ece0ca',.08),shutter=muted(e['窗板颜色'],'8a8064',.40),door=muted(e['门颜色'],'8a7558',.28),tile=muted(tile,'8b8f8e' if grey else 'ad8b74',.34),
        eave=roof['檐口'],ridge=roof['脊高'],hip=roof.get('屋脊两头缩进',0),along=roof['脊']=='跟街平行',
        blocks=[dict(box=b['范围'],eave=b['檐口'],rise=b['升高'],across=b['脊']=='u') for b in e['块屋顶']],
        windows=[[w['面'],w['中'],round(base[w['层']]+w['底'],3),w['宽'],w['高'],w.get('块',0),int(bool(w.get('窗板'))),int(bool(w.get('花箱')))] for w in e['窗']]+[['S',w['中'],w['底'],w['宽'],w['高'],0,0,0] for w in e['山墙窗']],
        doors=[[d['面'],d['中'],d['宽'],d['高']] for d in e['门']],
        chimneys=[[c['u'],c['v'],c['顶']] for c in e['烟囱']],canopy=e['门罩']['高'] if e.get('门罩') else 0,
        lamp=[e['门灯']['中'],e['门灯']['高']] if e.get('门灯') else [],pots=e.get('门边花盆',[]))
    homes[i]['floors']=[l['底'] for l in e['层']]
    if e.get('招牌'):homes[i]['sign']=[dict(灯笼='lantern',刨子='plane').get(e['招牌']['样子'],''),e['招牌']['中'],e['招牌']['铁杆高']]
    spots=[]
    for u in homes[i]['pots']:
        r=np.array(p['往右'],float);r/=np.hypot(*r);out_=np.array([-r[1],r[0]]);inward=np.array(p['往屋里'],float)
        if out_@inward>0:out_=-out_
        door=next(d['中'] for d in e['门'] if d['面']=='S')
        for back in range(0,14):   # no surveyed ground there: nearer to the door, on the landing
            w=u+(door-u)*back/14;x,z=np.array(p['门面正中'],float)+r*w+out_*.30;y=ground(x,z,p['一楼地板海拔'])
            if y is not None:break
        w=w+(0 if back==0 else .14*(1 if door>u else -1))
        print(i,'pot',u,'->',round(w,2),'door',door,y)
        if y is not None and abs(w-door)>.62:spots.append([round(w,2),y])
    homes[i]['pots']=spots
    if '温室' in h['住的人']['谁'] or '种花' in h['住的人']['谁']:homes[i]['climber']=-1
out=game/'town/homes/leaf.json';json.dump(dict(replace=replace,touch=touch,reach=REACH,homes=homes),open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(out,len(homes),out.stat().st_size,low)
