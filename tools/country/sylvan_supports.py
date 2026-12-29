"""Rebuild the isolated hanging-root assembly data and verify map/house alignment.
Run from the repository root. Requires numpy, shapely and the local #740 commit.
"""
import csv
import json
import subprocess
from pathlib import Path
from math import sin, cos, radians, hypot
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union, nearest_points

SOURCE = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19'
DEST = Path('game/terrain/places/arbor')


def read(name):
    return json.loads(subprocess.check_output([
        'git', 'show', SOURCE + ':docs/design/world/codex/精灵森林/古树/' + name + '.json']))


def check_path(home, support):
    """Same minimum body and bridgehead tolerances as #740 qigen.py."""
    front = home['外观']['门前']
    doorway = next(d['中'] for d in home['里面'][0]['门'] if d['种'] == '大门')
    deck = Polygon(front['边']).buffer(.05).difference(Polygon(home['外观']['屋身'][0]['边']))
    blocks = [Point(t['下'][:2]).buffer(t['粗']*1.05) for t in support['气根']]
    for obj in front['摆']:
        a = radians(obj['朝'] + 90)
        w, h = obj['宽']/2, obj['深']/2
        x, y = obj['心']
        blocks.append(Polygon([(x + cos(a)*w*i - sin(a)*h*k, y + sin(a)*w*i + cos(a)*h*k)
                                for i, k in [(1, 1), (-1, 1), (-1, -1), (1, -1)]]))
    entry = LineString([doorway, (doorway[0], doorway[1]-.4)]).buffer(.5)
    area = deck.union(entry).difference(unary_union(blocks)).buffer(-.29)
    ends = [front['门前的点']] + [q[:2] for q in front.get('桥头', [])]
    for end in ends:
        assert any(p.distance(Point(doorway[0], doorway[1]-.45)) < .15 and p.distance(Point(end)) < .95
                   for p in getattr(area, 'geoms', [area])), (home['编号'], end)
    return len(ends)


def section(row):
    """Half metre samples along the provisional branch, matching diao.py."""
    q = np.array(row['点'])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]
    return np.column_stack([np.interp(np.arange(0, d[-1], .5), d, col) for col in q.T])


def joist_audit(result, docs):
    """Conservative lower bound. Rounded end caps overestimate actual contact."""
    with (docs/'joists.csv').open('w', encoding='utf-8', newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['house','joist','nearest_beam','joist_x','joist_y','joist_m','beam_x','beam_y','beam_m',
                    'minimum_clearance_m','confirmed_gap_over_25mm'])
        sites=set()
        flagged=[]
        for uid,s in sorted(result.items()):
            def xyz(point, z):
                xy=np.array(s['basis']).T @ [point.x,point.y] + s['origin'][:2]
                return [round(float(v),3) for v in (*xy,s['origin'][2]+z)]
            for i,j in enumerate(s['joists'],1):
                assert len(j)==2 and j[0][2]==j[1][2]
                candidates=[]
                for k,(a,b,radius) in enumerate(s['beams'],1):
                    assert a[2]==b[2]
                    u,v=nearest_points(LineString(j),LineString([a,b]))
                    gap=hypot(u.distance(v),j[0][2]-a[2])-s['radius']-radius
                    candidates.append((gap,k,xyz(u,j[0][2]),xyz(v,a[2])))
                gap,k,u,v=min(candidates)
                if gap>.025:
                    flagged.append((gap,uid,i))
                    sites.add(uid)
                w.writerow([uid,i,k,*u,*v,round(max(0.,gap),4),int(gap>.025)])
        print("Confirmed >25 mm gaps:",len(flagged),"in",len(sites),"sites. Largest (m, house, joist)",max(flagged,default=None))


def export():
    branches = {r['名']: section(r) for r in read('位置')['木头'] if r['名'] in ('B2','G10')}
    surveyed = {row['编号']: row['气根'] for row in read('屋子/气根')['屋']}
    result = {}
    for use in ('公共屋子', '店', '住家'):
        for home in read('屋子/房子/' + use):
            if home['凹处'] != '枝下面':
                continue
            uid, site = home['编号'], home['凹处编号']
            s = home['外观']['托']
            refs = {r['号']: r for r in surveyed[site]}
            site_frame = home['位置']
            o = [*site_frame['门面正中'],site_frame['一楼地板海拔']]
            basis = np.array([site_frame['往右'], site_frame['往屋里']])
            def world(p):
                return np.array([*(basis.T @ p[:2]), p[2]]) + o
            roots, beams = [], []
            for t in s['大梁']:
                beams.append([t['从'],t['到'],t['粗']])
                for n in t['挂在']:
                    r = next(r for r in s['气根'] if r['号'] == n)
                    target = refs[n]
                    for a,b in [('上','顶'),('下','底')]:
                        assert abs(world(r[a])-target[b]).max() <= .00501, (uid,n,a)
                    assert LineString([t['从'],t['到']]).distance(Point(r['下'])) < .015
                    assert r['几股'] == target['几股'] and r['长在'] == target['长在']
                    roots.append([r['下'],r['上'],r['粗'],r['上头粗'],r['几股'],r['绕一圈'],len(beams)-1])
            assert len(roots) == len(refs)
            name = s['气根'][0]['长在']
            q = branches[name]
            # Retain the measured local underside only for review. This is
            # not a new trunk and is never drawn in the terrain world.
            x,y = ((q[:,:2]-o[:2]) @ basis.T).T
            radius = q[:,3]*.94
            keep = (np.hypot(x, y)<radius+30) & (q[:,2]>o[2])
            x,y,z,radius = x[keep],y[keep],q[keep,2]-o[2],radius[keep]
            def underside(u,v):
                ds = radius**2-(u-x)**2-(v-y)**2
                if ds.max() < 0:
                    return None
                return round(float((z[ds>=0]-np.sqrt(ds[ds>=0])).min()),3)
            skin = [[underside(u,v) for u in range(-18,19)] for v in range(-14,23)]
            result[uid] = dict(site=site,origin=o,basis=basis.tolist(),branch=name,skin=skin,
                roots=roots,beams=beams,joists=s['小梁'],radius=s['小梁粗'],paths=check_path(home,s),
                vines=[[v['上'],v['长'],v['粗'],v['叶']] for v in s['细藤']])
    assert len(result)==40
    DEST.mkdir(parents=True,exist_ok=True)
    (DEST/'support.json').write_text(json.dumps(result,separators=(',',':'),sort_keys=True)+'\n', encoding='utf-8', newline='\n')
    docs=Path("docs/design/godot3d/homes/arbor")
    docs.mkdir(exist_ok=True,parents=True)
    joist_audit(result, docs)
    with (docs/'support.csv').open('w',encoding='utf-8',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['house','site','branch','map_x','map_y','floor_m','roots','beams','paths','joists_not_over_beam_1_based','max_plan_gap_m'])
        for uid,s in sorted(result.items()):
            gaps={}
            for i,joist in enumerate(s['joists'],1):
                gap=min(LineString(joist).distance(LineString(b[:2]))-s['radius']-b[2] for b in s['beams'])
                if gap>.025:gaps[i]=gap
            w.writerow([uid,s['site'],s['branch'],*s['origin'],len(s['roots']),len(s['beams']),s['paths'],
                        ' '.join(map(str,gaps)),round(max(gaps.values(),default=0),3)])
    print(len(result),'sites;',*(str(sum(len(s[k]) for s in result.values()))+' '+k
          for k in ('roots','beams','joists','vines')),sum(s['paths'] for s in result.values()),'paths')


if __name__ == '__main__':
    export()
