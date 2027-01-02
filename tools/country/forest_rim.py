"""Rebuild the curved outer rail on #125 and register #137's current facade."""
from pathlib import Path
import json, subprocess
import numpy as np
from entry_corridor import dw, PLACES, GAME, encode
from flight_clearance import meshes, append

def update():
    path="docs/design/world/codex/精灵森林/房子设计/房子/树屋.json"
    source=json.loads(subprocess.check_output(["git","-c","gc.auto=0","show","37e10e89:"+path]))
    houses={r["编号"]:r for r in source}
    with (GAME/"town/interior_data/sylvan.bin").open("rb") as f:
        old=next(q for q in dw.header(f) if q[0]=="137")
    new=houses[137]["位置"]
    offset=np.subtract(new["门面正中"],old[1:4:2])
    assert np.allclose(offset,[2.89,-5.26]) and new["一楼地板海拔"]==old[2]
    changes={}
    materials={"Timber","Stone","Windows","PorchLight"}
    addresses=[]
    for house,mat,addr,data in meshes('sylvan',{125,137},materials):
        if house==137:
            addresses.append(addr[1])
            if mat=="Timber":
                from forest_wells import open_well,settle,landing
                # Cut the old duplicate floor in its source frame, then
                # translate the complete batch when loaded by the game.
                new["门面正中"]=old[1:4:2]
                mask,pieces=open_well(data,landing(houses[137]))
                settle(houses[137],data,mask,pieces)
                append(changes,addr,data,mask,pieces)
            continue
        if mat!="Timber":continue
        p=houses[125]["位置"]
        steps=houses[125]["外观"]["外面的楼梯"]
        mid=np.array(steps["平台"][0]["中线"])@np.asarray([p["往右"],p["往屋里"]])+p["门面正中"]
        # Original straight chord joining two posts goes through the turn.
        # Drive three timber profiles around the outer rim of the landing.
        mask=np.zeros(len(data),dtype=bool)
        pieces=[]
        for a,b in [(76605,76617),(76841,76851),(76957,76965),
                    (76677,76689),(76901,76911),(77005,77013)]:
            segment=data[a:b].copy()
            pos=segment[:,:,:3].astype(float)
            first=a in (76605,76841,76957)
            end=pos[:,:,2]>3721.5 if first else pos[:,:,0]>2949.5
            start=pos[~end].mean(0)
            finish=pos[end].mean(0)
            assert abs(start[0]-(2943.589 if first else 2948.203))<.01
            line=mid if first else np.array(steps["平台"][2]["中线"])@np.asarray([p["往右"],p["往屋里"]])+p["门面正中"]
            knots=[start]
            for u in [0,2,4]:
                at=line[u]
                y=start[1]+(.16 if first else .32)
                knots.append([at[0]-.57,y,at[1]] if first else [at[0],y,at[1]+.57])
            knots.append(finish)
            for x,y in zip(knots,knots[1:]):
                part=segment.copy()
                part[:,:,:3]=np.where(end[:,:,None],pos-finish+y,pos-start+x)
                pieces.extend(part)
            mask[a:b]=True
        append(changes,addr,data,mask,pieces)
    assert addresses==[20684709,20691767,20715475,21893387]
    (PLACES/'sylvan_rim.bin').write_bytes(encode([],changes))

if __name__=="__main__":update()
