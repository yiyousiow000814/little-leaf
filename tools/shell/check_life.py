"""Check the actual Godot sweep, including both bumpers, while the scene runs."""
from itertools import combinations
import json
import sys
import os
from pathlib import Path
import shapely as sh
import numpy as np
from drive_test import edges, newroad, swept, models, area
from markings import paints

def audit(file):
    data = json.loads(file.read_bytes())
    assert not data["misses"]
    edges3d = edges()
    dividers = sh.union_all(list(paints(dividers_only=True)))
    routes=json.loads((Path(__file__).resolve().parents[2]/'game/shell/junctions.json').read_bytes())
    covered=set()
    weather=any(scene['name']=='sunrise' for scene in data['scenes'])
    results=[]
    for scene in data['scenes']:
        tag=scene['name']
        if tag=='inspect':continue
        bodies={}
        gaps={}
        row={"name":tag,"wait":scene['delay']}
        def measure(name,value):
            gaps[name]=round(min(gaps.get(name,9999.),float(np.min(value))),5)
        for k,t in scene["trace"].items():
            trace=np.array(t)
            h=swept(k,trace[:,:3])
            bodies[k]=h
            parking=tag.startswith(('bay','back')) and models[int(tag[-1])]==k
            road=newroad
            if parking:
                road=area(int(tag[-1])).union(newroad)  # Include travel past the 18 m bay test fixture.
            measure("stone",edges3d.query_nearest(h,return_distance=True)[1])
            measure("line",sh.distance(h,dividers))
            measure("edge",sh.distance(h,road.boundary) if sh.covers(road,h).all() else -1.)
            speed,steer,lamps,brake,reverse,signal=np.array(scene['states'][k]).T
            assert np.all((speed<-.001)==reverse.astype(bool))
            assert np.all(brake[np.abs(speed)<.02])
            if parking:
                covered.add(tag)
                assert np.any(signal)
                b=routes['bays'][int(tag[-1])]
                link=str(int(b['link'])*(-1 if tag.startswith('back') else 1))
                lane=np.array(routes['paths'][link]['points'])
                dist=np.linalg.norm(lane[:,:2]-trace[-1,:2],axis=1)
                angle=abs(np.angle(np.exp(1j*(lane[dist.argmin(),2]-trace[-1,2]))))
                row['lane']=link
                row['arrival_error_m']=round(float(dist.min()),4)
                assert dist.min()<.25 and angle<.08,(tag,dist.min(),angle)
                if tag.startswith('back') and file.stem!='solo':
                    assert len(scene['trace'])==3
                if tag.startswith('bay') and file.stem!='solo':
                    following=np.array(scene['states']['Honey'])[:b['stop'],0]
                    row['following_min_mps']=round(float(following.min()),3)
                    assert following.min()>1.5
                # In the two reverse-in examples the following car is
                # clear before the resident requests to leave.
                assert (scene['delay']==0)==(file.stem=="solo" or tag in ('bay3','bay4')),tag
                # Re-check the lane-side gear change under passing traffic.
                backwards=np.flatnonzero(speed < -1e-5)
                if tag in ('back3','back4'):
                    assert not reverse.any()
                    start=stop=hold=0
                elif tag in ('bay3','bay4'):
                    stop=backwards[0]
                    start=np.flatnonzero(speed[:stop]>1e-5)[-1]+1
                    hold=15
                else:
                    start=backwards[-1]+1
                    stop=start+np.flatnonzero(speed[start:]>1e-5)[0]
                    hold=7
                if hold:
                    assert stop-start==hold and abs(speed[start:stop]).max()<1e-5
                    assert np.ptp(trace[start-1:stop,:2],axis=0).max()<.004
                row["hold"]=int(stop-start)
                # A lane can end in a queue. Require an actual departure
                # followed by a connected lane, not a particular final speed.
                row["departed"]=bool(speed[-1]>1.5 or (
                    np.linalg.norm(trace[-1,:2]-np.array(b['space']))>9.
                    and speed[-90:].max()>1.5 and brake[-1]))
                assert row["departed"]
            assert np.max(abs(np.diff(speed)))*30 < 2.6 and np.max(abs(steer))<.74
            assert np.max(abs(np.diff(trace[:,7:],axis=0)))<.052 and np.max(trace[:,6])<.11
            row[k]=[round(float(a),4) for a in (max(abs(np.diff(speed)))*30,max(abs(steer)),max(abs(np.diff(steer))),np.max(abs(np.diff(trace[:,7:],axis=0))),max(trace[:,6]))]
        for a,b in combinations(bodies,2):
            measure("traffic",sh.distance(bodies[a],bodies[b]))
        row.update(gaps)
        print(tag, gaps,flush=True)
        results.append(row)
    directions=('bay',) if weather else ('bay','back')
    assert covered=={prefix+str(i) for prefix in directions for i in range(6)}
    for r in results:
        for name,minimum in dict(stone=.04,line=.055,edge=0.,traffic=.55).items():
            assert r.get(name,99.)>minimum,(name,r)
    file.with_suffix('.check.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__ == '__main__':
    audit(Path(os.environ["CAFE_OUT"])/("scout.json" if "--scout" in sys.argv else ("solo.json" if "--solo" in sys.argv else "film.json")))
