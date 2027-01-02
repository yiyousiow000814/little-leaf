"""Verify the two 星川 streaming banks against #740 without running the baker.

Usage: python tools/town/check_star_rooms.py PATH_TO_CODEX [QA_DIRECTORY]
Doors are measured open. The 58 cm x 182 cm clearance probe covers the
interior wall, sill and first 34 cm of each balcony, not a whole route.
"""
from collections import Counter
import json
from pathlib import Path
import sys
import zlib

import numpy as np

import interior_check
import furnish
from star_junctions import indoor_stairs,entry_rooms


def check(base,qa=None):
    verified,plans=interior_check.verify(base,'star')
    catalog=json.loads((furnish.TARGET/'catalog.json').read_bytes())
    palette=set(json.loads((furnish.TARGET/'regions.json').read_bytes())['star'])
    items=json.loads((furnish.TARGET/'star.json').read_bytes())
    assert items.keys()==plans.keys()
    furniture=(furnish.TARGET/'star.bin').read_bytes()
    for name in ('stair_fixes','entry_rooms'):
        old,_=entry_rooms.header((entry_rooms.ROOT/(name+'.bin')).read_bytes())
        for k,patch in old.items():
            if k.startswith('star/'):
                assert verified[k[5:]][9:11]!=patch[3:5][::-1],(k,name)
    counts=Counter()
    models=set()
    cameras=[]
    for _,row,bank in indoor_stairs.houses(['star']):
        key=row[0]
        h=plans[key]
        p,n,size=items[key]
        data=zlib.decompress(furniture[p:p+n])
        assert len(data)==size
        packed,curtains=json.loads(data)
        expected=[]
        for level,r in enumerate(h['里面']):
            z=h['每层'][level]['地板'] if '每层' in h else r['地板高']
            for room in r['房间']+[r]:
                for item in room.get('家具',[])+room.get('墙上',[]):
                    if '型号' not in item:continue
                    expected.append(item['型号'])
                    if '范围' in item:
                        a,b,c,d=item['范围']
                        item_z=z+room.get('抬高',0)+item.get('离地',0)
                        center=packed[len(expected)-1][1:4]
                        assert max(abs(x-y) for x,y in zip(center,[(a+c)*.5,item_z,-(b+d)*.5]))<1e-5,key
        assert expected==[q[0] for q in packed],key
        models.update(expected)
        raw=zlib.decompress(bank[row[8]:row[8]+row[9]])
        if row[14]:
            flights,_,flags=indoor_stairs.inspect(raw)
            assert flights and not flags,(key,flags)
            counts['stair_runs']+=flights
        counts.update(plans=1,floors=row[11],rooms=row[12],doorways=row[13],steps=row[14],
                      furnishings=len(packed),curtains=len(curtains))
        if not h.get('外观',{}).get('阳台'):continue
        solids,tags,*_=indoor_stairs.decode(raw)
        solid=solids[tags[:,0]==0]
        # All the partition solids and all balcony decks are axis aligned.
        x,y,z=solid[:,3],-solid[:,11],solid[:,7]
        dx=(abs(solid[:,0])+abs(solid[:,2]))/2
        dy=(abs(solid[:,8])+abs(solid[:,10]))/2
        dz=solid[:,5]/2
        for b in h['外观']['阳台']:
            floor=b['层']-1
            z0=h['每层'][floor]['地板']
            ox,oy,ex,ey=b['墙']
            axis=np.array([ex-ox,ey-oy],float)
            axis/=np.linalg.norm(axis)
            out=np.array([axis[1],-axis[0]])
            sill=np.array([ox,oy])+axis*b['趟门打开的位置']
            if b['式']=='凹进屋里':
                sill-=out*b['深']
            height=z+dz-z0
            can_hit=(height>.18)&(z-dz-z0<1.82)
            # Cover the entire crossing with the axis-aligned bounds of
            # its axis segment expanded by the 29 cm character radius.
            # This is conservative for the 210 slightly skewed openings.
            mid=sill+out*.045
            ex,ey=np.abs(out)*.295
            gap=np.maximum(0.,abs(x-mid[0])-dx-ex)**2+np.maximum(0.,abs(y-mid[1])-dy-ey)**2
            assert not (can_hit & (gap<.29**2)).any(), (key,b)
            tx,ty=sill-out*.125
            crossing=(abs(x-tx)<.022)&(abs(y-ty)<.022)&(abs(height+.011)<.001)
            sx,sy=(np.amax(b['范围'],axis=0)+np.amin(b['范围'],axis=0))/2
            deck=(abs(x-sx)<.001)&(abs(y-sy)<.001)&(abs(height+.058)<.001)
            assert crossing.any() and deck.any(),(key,b)
            counts['balconies']+=1
            counts[b['式']]+=1
            if qa and floor<5:
                def world(point):
                    x1,v1=point
                    return [row[1]+x1*row[4]+v1*row[5],row[2]+z0+1.55,row[3]+x1*row[5]-v1*row[4]]
                cameras.append([key,b['层'],b['式'],world(sill-1.6*out),world(sill+.48*out)])
    assert all(set(catalog[m][6])<=palette for m in models)
    counts['models']=len(models)
    counts['ordinary_plans']=sum('每层' in h for h in plans.values())
    assert counts['ordinary_plans']==1909 and counts['balconies']==7531
    print(dict(counts))
    if qa:
        qa.mkdir(parents=True,exist_ok=True)
        (qa/'balconies.json').write_text(json.dumps(cameras,ensure_ascii=False),encoding='utf8')


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
