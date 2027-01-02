"""Select surveyed lamps and remove only recognized complete legacy fixture spans.
Args: #740 codex directory, raw output of district_lamp_dump.gd, district id/name JSON.
"""
import json,sys,struct
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
def detect(folder, targets):
    spans=defaultdict(list)
    for slug,rows in targets.items():
        if not rows:continue
        path=folder/(slug+'.poles')
        if not path.exists(): continue
        tree=cKDTree([(r[0],r[2]) for r in rows])
        with path.open("rb") as fp:
            while head:=fp.read(4):
                name=fp.read(int.from_bytes(head,"little")).decode()
                off,size=struct.unpack('<II',fp.read(8))
                v=np.frombuffer(fp.read(size),'<f4').reshape(-1,3,3)
                if not ('traffic' in name or 'fixtures' in name or 'junctions' in name or 'island' in name):continue
                mean=v.mean(axis=1)
                dist,who=tree.query(mean[:,[0,2]],distance_upper_bound=1.1)
                keep=np.flatnonzero(dist<=1.1)
                if not len(keep):continue
                for ix in np.split(keep,np.where((np.diff(keep)!=1)|(np.diff(who[keep])!=0))[0]+1):
                    row=rows[who[ix[0]]]
                    x,y,z,kind,_,scale,*_=row
                    limit=.62*scale if kind==1 else .79
                    rel=v[ix]-[x,y,z]
                    # Separate the lamp from walls, signs and street furniture.
                    ok=(np.max(np.abs(rel[:,:,[0,2]]),axis=(1,2))<limit)&(rel[:,:,1].min(axis=1)>-1.85)&(rel[:,:,1].max(axis=1)<6.5)
                    part=ix[ok]
                    if len(part)==0:continue
                    for seq in np.split(part,np.where(np.diff(part)!=1)[0]+1):
                        pos=v[seq].reshape(-1,3)
                        spans[row[-1]].append((name,off,len(v),int(seq[0]),len(seq),round(float(pos[:,1].min()-y),2),round(float(pos[:,1].max()-y),2)))
    return spans


F = Path("game/terrain/places")
def read(p):
    return json.loads(p.read_bytes())


def assign(src, raw, names):
    r=read(F/'world_lamps.json')
    current=read(F/'lamp_styles.json')
    villages=set()
    for p in F.glob('*_survey.json'):
        if 'styles' not in read(p): continue
        villages.add(p.stem.split('_')[0])
        current.update(read(p)['styles'])
    rows={row[-1]: row for row in r['old']+r['new'] if row[-1] not in r['skip']}
    fresh={row[-1] for row in r['new']} | set(r['missing'])
    matches={}
    for slug,place in names.items():
        path=src/place/'地图/小物件.geojson'
        if not path.is_file():continue
        props=[(a['geometry']['coordinates'],a['properties']) for a in read(path)['features']
               if 'style' in a['properties'] and 'face' in a['properties']]
        if not props:continue
        tree=cKDTree([q[:2] for q,p in props])
        selected=set()
        nearby=[]
        for uid,row in rows.items():
            if row[6]!=slug:continue
            distance,j=tree.query([row[0],row[2]])
            if distance>2.:continue
            info=props[j][1]
            if bool(info.get("on_wall"))!=(str(uid) in r['wall']):continue
            if r['kinds'][row[3]]!=info['kind']:continue
            style=info['style']
            if style=="白鹤城_大街":style+="_低" # 12 legacy height tags on lanes
            assert (src/'共用/路灯/款式/模型'/(style+'.glb')).is_file(),style
            nearby.append((distance,uid,j,style,info['face']))
        for distance,uid,j,style,face in sorted(nearby):
            if j in selected:continue
            selected.add(j)
            if str(uid) in current or slug in villages:continue
            matches[uid]=[style,face]
    target=defaultdict(list)
    for uid in matches:
        if uid not in fresh and str(uid) not in r['wall']:
            row = rows[uid].copy()
            if uid in (10952,10955):  # rail_halls.gd LAMP_MOVE
                row[0] -= .9394*2.7
                row[2] += .3429*2.7
            if uid==12757:row[2]-=1.8 # rail_fixtures.gd platform stairs
            if uid==12007:row[2]+=1.
            target[row[6]].append(row)
    scans=detect(raw,target)
    masks={}
    unresolved=[]
    accepted={}
    profiles={0:[(24,258),(24,252),(12,258),(24,336),(18,153),(24,282),(12,282),(18,80)],
              1:[(108,),(24,201),(24,197)],2:[(12,258),(12,282)],3:[(80,258)]}
    for uid,style in matches.items():
        row=rows[uid]
        if uid not in fresh and str(uid) not in r['wall']:
            spans=scans[uid]
            lengths=Counter(x[4] for x in spans)
            candidates=[p for p in profiles[row[3]] if all(lengths[n]==1 for n in p)]
            if uid in (11970,12038,12699):
                # Broken heads split or hang beyond the pole radius. Remove
                # their full contiguous replacement including the hanging arm.
                start,count={11970:(1008,351),12038:(0,717),12699:(2500,1278)}[uid]
                post,=[x for x in spans if x[3]==start and x[4]>=100]
                chosen=[post[:4]+(count,)+post[5:]]+[x for x in spans if x[1]==0 and x[4]==24]
                assert str(uid) in r["wear"]
            elif uid in (10043,12906,12225,12241):
                # Adjacent street furniture shares the same material. The
                # pole starts at the base and precedes the additional prop.
                count=336 if row[6]=='coast' else 258
                post,=[x for x in spans if x[4]>=count and x[5]<0]
                lens,=[x for x in spans if x[4]==24 and x[5]>2]
                chosen=[post[:4]+(count,)+post[5:],lens]
            elif uid in (10279,10949,12223,12229,12303,12875,12971,13007,13092,13400,13455):
                # The pre-existing weak or failed heads have extra wear
                # geometry. Keep their state in world_lamps, not two posts.
                assert str(uid) in r['wear']
                if uid==10949:
                    chosen=[x for x in spans if x[4]==426 or (x[1]==0 and x[4]==12)]
                    assert len(chosen)==2
                else:
                    chosen=spans
            elif uid==13502:
                chosen=[x for x in spans if x[4]!=10]
                assert sum(x[4] for x in chosen)==282
            elif row[6]=="shell" and lengths[141]==1:
                # Island posts are one continuous bank, including the top.
                chosen=[x for x in spans if x[4]==141]
            elif len(candidates)==1:
                chosen=[x for x in spans if x[4] in candidates[0]]
            elif sum(lengths.elements()) in {sum(p) for p in profiles[row[3]]}:
                # A cell boundary can split one post between two packets.
                chosen=spans
            else:
                unresolved.append([row[6],uid,[x[4] for x in spans]])
                continue
            for path,at,total,start,count,low,high in chosen:
                record=masks.setdefault(path,{}).setdefault(at,[total,[]])
                assert total==record[0]
                record[1].append([start,count,uid,[]])
        accepted[uid]=style
    # Shared boundary posts are in two traffic packets. Each extra copy
    # includes the 72 pedestal faces as well as its shaft and glass.
    for slug, uid, expected in [
        ("crane", 11135, {(4013, 0, 12), (1871151, 0, 258)}),
        ("cedar", 11463, {(0, 0, 24), (176640, 2700, 258)}),
    ]:
        if uid not in accepted:
            continue
        copies = detect(raw, {slug: [rows[uid]]})[uid]
        assert {(at, start, count) for _, at, _, start, count, _, _ in copies} == expected
        for path, at, total, start, count, _, _ in copies:
            size, spans = masks[path][at]
            assert size == total
            spans.append([start, count, uid, []])
    for name,parts in masks.items():
        for at,(total,spans) in parts.items():
            end=0
            spans.sort()
            for start,count,uid,_ in spans:
                assert end<=start and start+count<=total, (name,at,uid)
                end=start+count
    for name,obj in [('district_styles',accepted),('district_cuts',masks)]:
        (F/(name+'.json')).write_bytes((json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    (raw/'held.json').write_bytes(json.dumps(unresolved).encode())
    print(len(current),len(accepted),len(unresolved),len(set(rows[u][6] for u in accepted)))
    print(Counter(u[0] for u in unresolved).most_common(12))


if __name__=='__main__':
    assign(Path(sys.argv[1]),Path(sys.argv[2]),read(Path(sys.argv[3])))
