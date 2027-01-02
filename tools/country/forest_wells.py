"""Open #740's surveyed interior stair wells in the duplicate outer shell."""
from pathlib import Path
import csv
import json
import subprocess
import numpy as np
import shapely as sh
from flight_clearance import meshes, open_well, append, encode, PLACES

REV="fcb84282189b6f5a164e5988619fcac5545e4450"
SPEC=REV+":docs/design/world/codex/精灵森林/房子设计/房子/树屋.json"
REPORT=Path("docs/design/godot3d/homes/round19/forest")
def landing(h):
    p=h['位置']
    axes=np.array([p['往右'],p['往屋里']])
    bounds={}
    for level in h['里面'][1:]:
        if not '楼梯口' in level:continue
        spec=level['楼梯口']
        theta=np.linspace(spec['起'],spec['止'],spec['级数']+1)*np.pi/180
        unit=np.stack([np.cos(theta),np.sin(theta)],axis=1)
        rect=spec['心']+np.concatenate((unit*spec['外'],unit[::-1]*spec['内']))
        cut=sh.Polygon(rect@axes+p['门面正中'])
        bounds[p["一楼地板海拔"]+level["底"]]=cut
    return bounds

def settle(h,data,mask,ren):
    # chdi emits bark first, then 6–8 twelve-section roots in the same
    # colour. Refit only the parts directly beneath the inhabited floor.
    if len(data)<50000:return
    p=h['位置']
    t=h["外观"]["树"]
    color=np.asarray(list(bytes.fromhex(t["树皮"][1:])))/255
    n=int(np.argmax((abs(data[:,0,6:9]-color)>.003).any(1)))
    z=data[:n,:,1]-p["一楼地板海拔"]
    start=np.where((z>h["外观"]["树冠"]["从"]*.5).any(1))[0][-1]+1
    assert 6*192<=n-start<=8*192 and z[start:].max()<2.
    raw=data[start:n].copy()
    uv=(raw[:,:,[0,2]]-p["门面正中"])@np.array([p["往右"],p["往屋里"]]).T
    poly=sh.Polygon(h["里面"][0]["里面的边"]).buffer(.20)
    inside=sh.contains_xy(poly,uv[:,:,0],uv[:,:,1])
    collapse=inside & (z[start:]>-.17)
    raw[:,:,1][collapse]=p["一楼地板海拔"]-.17+(z[start:][collapse]+.17)*.05
    mask[start:n]|=collapse.any(1)
    ren.extend(raw[collapse.any(1)])
    # In the two tallest houses the original bark bulges into the last
    # flight. Return it to the designed trunk radius below the roof only.
    if h['编号'] in (147,148):
        roof=max(r['底']+r['墙高'] for r in h['外观']['屋身'])
        center=np.asarray(t['心'])@np.array([p['往右'],p['往屋里']])+p["门面正中"]
        dist=data[:start,:,[0,2]]-center
        length=np.linalg.norm(dist,axis=2)
        scale=np.minimum(1.,(t['半径']+.033)/np.maximum(.01,length))
        weight=np.clip((z[:start]-6.)/1.5,0.,1.)*np.clip((roof+2.-z[:start])/2.,0.,1.)
        final=1.-(1.-scale)*weight
        selected=(final<1.).any(1)
        trunk=data[:start].copy()
        trunk[:,:,[0,2]]=center+dist*final[:,:,None]
        mask[:start]|=selected
        ren.extend(trunk[selected])
    # Specific bridgehead support rods (seven or eight sides) pass
    # through head height inside these homes. Arch toward the ceiling.
    supports={135:(88556,140,140),136:(89765,112,112),141:(92684,280,140)}
    if h['编号'] in supports:
        j,count,span=supports[h['编号']]
        rods=data[j:j+count].copy()
        assert (abs(rods[:,0,6:9]-color)<.003).all()
        height=rods[:,:,1]-p["一楼地板海拔"]
        assert 3.40<height.min()<4.05 and 6.2<height.max()<6.5
        # Remain joined inside the unmoved living trunk and flatten the
        # arc underneath the deck. Keep the outside end elevation fixed.
        for n in range(0,count,span):
            rings=rods[n:n+span]
            v=rings[:,:,[0,2]]
            first=v[:14].mean((0,1))
            delta=v[-14:].mean((0,1))-first
            f=np.clip(((v-first)@delta)/(delta@delta),0.,1.)
            rings[:,:,1]+=1.88*(1.-f)**1.9
        mask[j:j+count]=True
        ren.extend(rods)

def main():
    source=json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",SPEC]))
    ids={124,126,130,131,132,135,136,138,139,140,141,143,144,145,147,148,149}
    homes={r['编号']:r for r in source if r['编号'] in ids}
    changes=[]
    updates={}
    for owner,mat,addr,data in meshes("sylvan",homes,{"Timber"}):
        b=landing(homes[owner])
        mask,ren=open_well(data,b)
        if owner==124:
            # The green awning's closing fan lies 12 cm above the inner
            # landing. Trim its interior only, keeping the outer drip edge.
            q=homes[owner]["位置"]
            u=np.asarray([q["往右"],q["往屋里"]])
            rim=sh.Polygon(np.asarray(homes[owner]["里面"][1]["里面的边"])@u+q["门面正中"])
            step=next(iter(b))
            b[step]=b[step].union(rim.intersection(b[step].buffer(1.12)))
            sel=(abs(data[:,0,1]-(step+.12))<.001)&(np.ptp(data[:,:,1],axis=1)<.001)
            mask[sel],green=open_well(data[sel],b)
            ren=[f for f in ren if abs(f[0,1]-(step+.12))>.001]+green
        settle(homes[owner],data,mask,ren)
        if mask.any():
            append(updates,addr,data,mask,ren)
            changes.append([owner,*addr,int(mask.sum()),len(ren),*homes[owner]["位置"]["门面正中"]])
    assert {r[0] for r in changes}==ids
    target=PLACES/"sylvan_wells.bin"
    tmp=target.with_suffix(".part")
    tmp.write_bytes(encode([],updates))
    tmp.replace(target)
    REPORT.mkdir(parents=True,exist_ok=True)
    with (REPORT/"cuts.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["id","mesh","offset","cut","kept_fragments","front_x","front_z"])
        writer.writerows(changes)
if __name__=="__main__":main()
