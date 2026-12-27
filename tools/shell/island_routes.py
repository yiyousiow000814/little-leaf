"""Build spatial turn connections and short parking actions, never film timing."""
import json
import numpy as np
from drive_test import (root, track, route, axes, frontage, models, control, bay_path,
                        path_sample, dist, profiles, fleet, Point, CubicSpline,
                        m, parking, speedpath, stationary, swept, sh)

def departure(index,key,link):
    """Cross the near lane once and merge tangentially into the returning lane."""
    _,x,y,a,*_=profiles[index]
    origin=np.array([x,y])
    if index not in (2,4):
        row=next(car for car in m['cars'] if car[0]==key)
        origin=np.array([row[1],row[3]])
    nose_out=index in (3,4)
    # Leave most of the turn to reverse, then unwind under forward power.
    setup=None if nose_out else (np.deg2rad(24),1.6*fleet[key]['B'],0.)
    path,_,exit=parking(track(-link),origin,a,fleet[key]['rear'],
                        1 if nose_out else -1,3.95,0.,pull_away=setup)
    exit[:,2]+=2*np.pi*round((path[-1,2]-exit[0,2])/(2*np.pi))
    if nose_out:
        full=np.vstack([path,exit[1:]])
        return speedpath(full,round((dist(full)[-1]/2.96+1.)*30)/30,2.,0)
    back=speedpath(path,round((dist(path)[-1]/1.85+1.52)*30)/30,1.48,1.56)
    forward=speedpath(exit,round((dist(exit)[-1]/2.25+.95)*30)/30,1.9,0)
    return np.vstack([back,stationary(back[-1],7/30),forward[1:]])

def build():
    paths = {}
    def save(name, p, turn=None):
        poses = path_sample(p, .81 if turn else .52)
        s = dist(poses)
        step = np.linspace(0, s[-1], int(s[-1]*5)+1)
        q = CubicSpline(s, poses)(step)
        data = dict(points=q.round(5).tolist(), length=s[-1])
        if turn:
            data['junction']=float(step[np.linalg.norm(q[:,:2]-turn,axis=1).argmin()])
        paths[name] = data

    for link in [9,10,11,12,14]:
        for signed in [link,-link]:
            t=track(signed)
            save(str(signed), np.array(t.coords))
    # All branches retain the validated tangent and radius, even when a
    # vehicle joins from a different distance or has to stop before entry.
    for name,source,target,node in [('west',11,-9,frontage.tee),
                                    ('north',9,12,frontage.west),
                                    ('east',-11,9,axes[11].coords[0]),
                                    ('grocer',-10,9,axes[10].coords[0])]:
        incoming,outgoing=track(source),track(target)
        start=incoming.interpolate(max(.5,incoming.project(Point(node))-47.))
        end=outgoing.interpolate(min(outgoing.length-1,outgoing.project(Point(node))+60.))
        cut=6. if name=='grocer' else 5.6
        save(name,route(incoming,start,end,outgoing,node,cut),node)

    bays=[]
    for j,key in enumerate(models[:6]):
        p=bay_path(j)
        link=[-10,-10,-12,14,14,14][j]
        cmd=np.array(control(key,p)['cmd'])
        still=np.where(cmd[:,0]==0)[0]
        groups=np.split(still,np.where(np.diff(still)>1)[0]+1)
        parked=max(groups,key=len)
        x,y=profiles[j][1:3]
        # The lane is released when the *last* part of the actual hull
        # leaves its swept corridor. Include clearance for the widest visitor.
        half=max(abs(z) for spec in fleet.values() for x0,z in spec['hull'])
        gaps=sh.distance(swept(key,p[:parked[0]+1]),track(link))
        release=int(np.flatnonzero(gaps<half+.72)[-1]+1)
        assert release<parked[0]
        alt=departure(j,key,link)
        assert np.linalg.norm(alt[0,:2]-p[parked[0],:2])<.001
        alt_cmd=np.array(control(key,alt)['cmd'])
        bays.append(dict(key=key,link=str(link),space=[x,y],release=release,
                         opposite=alt_cmd.round(8).tolist(),
                         stop=int(parked[0]),leave=int(parked[-1]+1),
                         start=p[0].tolist(),cmd=cmd.round(8).tolist()))
    return dict(paths=paths,bays=bays)

if __name__=='__main__':
    (root/'junctions.json').write_bytes((json.dumps(build(),separators=(',',':'))+'\n').encode())
