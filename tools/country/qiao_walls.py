"""Bridge village, lane 21. Repair only the measured stone wall runs."""
import csv
from pathlib import Path
import numpy as np

import doorway_walk as dw
from entry_finish import encode

ROOT=Path("game/terrain/places")
REPORT=Path("docs/design/godot3d/homes/streets/qiaotou/wall")
SOURCE="wheat/qiaotou/village.bin"
OFFSET=3879743

# No stone pedestal under these panels. Depths measured against the 1m tile.
BED={72409:(11739,.04),83917:(11738,.05),84045:(11738,.045),
     87699:(11741,.024),89931:(11740,.06),95117:(11742,.05),
     99391:(11740,.025),107361:(11736,.025),
     109725:(11735,.035),109853:(11735,.045)}
REVEALS={95211:11737,98279:11741}
# Distinct exposed lengths on the two returns by 11744, and two shorter
# raked ends. Each cap must sit on its own course, not float over it.
CAPS={75757:(11744,6),75937:(11744,4),76081:(11744,4),
      78131:(11743,2),93587:(11740,3)}
UP=np.array([0.,1.,0.])


def load():
    with (Path("game")/SOURCE).open("rb") as f:
        f.seek(OFFSET)
        m=np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,k)
                          for k in (3,3,4)],axis=2)
    assert len(m)==250087
    core=(np.round(m[:,0,6:9]*255)==[146,130,103]).all(1)
    spans=np.flatnonzero(np.diff(np.r_[0,core,0])).reshape(-1,2)
    assert np.all(spans[:,1]-spans[:,0]==10)
    return m,dict(zip(spans[:-1,0],spans[1:,0]))


def ends(m):
    return np.array([(m[0,0,:3]+m[1,2,:3])*.5,(m[0,1,:3]+m[0,2,:3])*.5],float)


def stepped(panel,count):
    # Keep the actual centreline and sloping buried footing. At the shared
    # corner avoid overlapping coplanar tops from the two adjacent panels.
    a,b=ends(panel)
    line=b-a
    length=np.linalg.norm(line[[0,2]])
    unit=line/length
    side=np.cross(unit,UP)
    faces=[]
    def quad(p0,p1,p2,p3,normal,ink):
        points=np.array([[p0,p1,p2],[p0,p2,p3]])
        if np.dot(np.cross(p1-p0,p2-p0),normal)>0:
            points=points[:,::-1,:]
        pair=np.empty((2,3,10),dtype='<f4')
        pair[:,:,:3]=points
        pair[:,:,3:6]=normal/np.linalg.norm(normal)
        pair[:,:,6:]=ink
        faces.append(pair)
    def point(x,y,z):
        p=a+x*unit+y*side
        p[1]=z
        return p
    def course(x0,x1,width,z,base,ink):
        p=[point(x,y,z) for x,y in [(x0,-width),(x1,-width),(x1,width),(x0,width)]]
        quad(*p,UP,ink)
        floor=[point(x,y,base(x)) for x,y in [(x0,-width),(x1,-width),(x1,width),(x0,width)]]
        for j,normal in enumerate([unit-UP*unit[1],side,UP*unit[1]-unit,-side]):
            quad(floor[j-1],floor[j],p[j],p[j-1],-normal,ink)
    # Use the source limestone palette and the same face bevels.
    facade=panel[10:10+8*3:8,0,6:].copy()
    cap=panel[-1,0,6:]
    for k in range(count):
        lo,hi=length*k/count,length*(k+1)/count
        z=a[1]+unit[1]*(lo+hi)*.5
        course(lo+.001,hi-.001,.118,z,lambda x:a[1]+unit[1]*x-1.15,panel[0,0,6:])
        course(lo+.005,hi-.005,.151,z+.091,lambda _:z-.008,cap)
        for row in range(3):
            bottom=z-(3-row)*.303+.006
            top=z-(2-row)*.303-.007
            left,right=lo+.009,hi-.009
            ink=facade[(k+row)%len(facade)]
            upper=ink.copy()
            upper[:3]*=1.07
            for s in [-1,1]:
                def foot(x):
                    return point(x,.135*s,bottom if row else a[1]+unit[1]*x-1.075)
                p=point(left,.135*s,top-.023)
                q=point(right,.135*s,top-.023)
                quad(foot(left),foot(right),q,p,side*s,ink)
                quad(p,q,point(right-.014,.117*s,top),point(left+.014,.117*s,top),side*s+.78*UP,upper)
    return np.concatenate(faces)


def bake():
    full,tails=load()
    doors={int(row[0]):row[1:6] for row in dw.entrances("qiaotou")[0]}
    report=[]
    spans=[]
    replacement=[]
    for index in sorted(BED.keys()|REVEALS.keys()|CAPS.keys()):
        stop=tails[index]
        if index in BED:stop=index+10
        m=full[index:stop].copy()
        a,b=ends(m)
        assert abs(a[1]-m[2,0,1]-1.077)<.001
        updated=a.copy()
        if index in BED:
            key,amount=BED[index]
            assert index not in REVEALS
            # Only deepen the core's bottom two edges, leaving courses alone.
            m[2:10:2,:2,1]-=amount
            m[3:10:2,0,1]-=amount
            action=f"seat core {round(amount*1000)} mm"
        elif index in REVEALS:
            key=REVEALS[index]
            x,y,z,c,s=doors[key]
            lane=np.array([c,0,s])
            start=lane@(a-[x,y,z])
            t=(.86-start)/(lane@(b-a))
            assert 0<t<.51
            updated=a+t*(b-a)
            forward=(b-a)[[0,2]]
            distance=(m[:,:,[0,2]]-a[[0,2]])@forward/(forward@forward)
            m[:,:,:3]+=(1.-distance[:,:,None])*(updated-a)
            assert np.min((m[:,:,:3]-[x,y,z])@lane)>.847
            action="trim step reveal"
        else:
            key,count=CAPS[index]
            action=f"{count} level courses"
            m=stepped(m,count)
        spans.extend([int(index),int(stop)])
        replacement.append(m)
        report.append([key,index,action,*np.round(a[[0,2]],4),*np.round(updated[[0,2]],4),*np.round(b[[0,2]],4)])
    mesh=np.concatenate(replacement)
    assert np.isfinite(mesh).all()
    body=encode([],{(SOURCE,OFFSET):(spans,[(-1,mesh)])})
    (ROOT/"qiao_walls.bin").write_bytes(body)
    REPORT.mkdir(parents=True,exist_ok=True)
    with (REPORT/"changes.csv").open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(["near","first_face","action","start_x","start_z","new_start_x","new_start_z","end_x","end_z"])
        out.writerows(report)
    print(len(report),len(mesh),len(body))


if __name__=="__main__":
    bake()
