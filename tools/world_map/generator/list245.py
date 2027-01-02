# path and railway: on flat ground only a crossing of boards for walkers, no bridge and no steps; where the line lies deep or high the way goes over or under it, without a crossing
import numpy as np, shapely
_RL=W['rails'];_rt=STRtree([q['l'] for q in _RL])
def _d(q,p):
    s=q['l'].project(p);return float(np.interp(s,q['vs'],q['vz'])-np.interp(s,q['vs'],q['vg'])) if 'vs' in q else 0
flat=[]
# the line lies in a cutting five metres deep: a plank bridge level with the ground on both sides, no crossing, no ramps
for x,y,h in((4055.4,10198.5,10.5),(8511.8,5571.1,13)):
    for r in RD:
        if r.get('gone') or r['c'] not in('trail','path') or r['l'].distance(Point(x,y))>1.5: continue
        s=r['l'].project(Point(x,y));r['ov']=[shapely.ops.substring(r['l'],max(0,s-h),min(r['l'].length,s+h))];r['ovd']=[];r['ovp']=[];r['oa']=[o for o in r.get('oa') or [] if o.distance(Point(x,y))>45];flat.append([x,y,12]);print('plank bridge',r['c'],round(r['ov'][0].length))
# beside 渡口站 the platform lies as low as the line: a crossing of boards, steps up on the open side
for r in RD:
    if r.get('gone') or r['l'].distance(Point(10869,9148))>1.5: continue
    s=r['l'].project(Point(10869,9148));r['ov']=[];r['ovd']=[];r['ovp']=[];r['oa']=[o for o in r.get('oa') or [] if o.distance(Point(10869,9148))>45]+[shapely.ops.substring(r['l'],s+3.2,s+16)];print('steps',r['c'],r['n'])
flat.append([10869,9148,9]);WK=[(r['l'].intersection(q['l']).centroid) for r in RD if not r.get('gone') and r['c'] in('trail','path') for j in _rt.query(r['l'],predicate='intersects') for q in [_RL[int(j)]]]
XT_=STRtree(WK);n0=len(PT);PT[:]=[t for t in PT if not(t[0]=='barrier' and len(XT_.query(Point(t[1:3]).buffer(4),predicate='intersects')) and min((r for r in RD if not r.get('gone') and r['c']!='ghost'),key=lambda r:r['l'].distance(Point(t[1:3])))['c'] in('trail','path'))];print('car barriers off walkers\' crossings',n0-len(PT))
n0=len(PT);PT[:]=[t for t in PT if not(t[0] in('xing','barrier','board') and any(math.dist(t[1:3],c)<R for c,R in(((20183,7666.5),14),((6658,7741),9),((4055.4,10198.5),7),((8511.8,5571.1),7))))];print('crossings off',n0-len(PT))
p=Point(6658,7741);q=min((q for q in _RL if 'vs' in q),key=lambda q:q['l'].distance(p));s=q['l'].project(p);a,b=s-5.5,s+5.5
for o in list(q['br']):
    u=sorted((q['l'].project(Point(o.coords[0])),q['l'].project(Point(o.coords[-1]))))
    if u[1]>a-9 and u[0]<b+9 and o.distance(q['l'])<.5: a=min(a,u[0]);b=max(b,u[1]);q['br'].remove(o)
q['br'].append(shapely.ops.substring(q['l'],a,b));print('line over the path',round(a),round(b))
vk=np.asarray(q['vk']).copy();vk[(q['vs']>=a)&(q['vs']<=b)]=3;q['vk']=vk;q['bk']=[v for o in q.get('bk') or [] for v in getattr(o.difference(q['br'][-1].buffer(1)),'geoms',[o.difference(q['br'][-1].buffer(1))]) if v.length>3]
# the two southern tracks of 枫林中央站 go under ground at the same place as the others
for y in(7223,7235):
    q=min((q for q in _RL if q['l'].distance(Point(24760,y))<2 and not any(t.distance(Point(24760,y))<2 for t in q.get('tn') or [])),key=lambda q:q['l'].distance(Point(24760,y)))
    c=q['l'].intersection(box(24684,y-25,24887,y+25));c=shapely.line_merge(c) if c.geom_type=='MultiLineString' else c;a,b=sorted((q['l'].project(Point(c.coords[0])),q['l'].project(Point(c.coords[-1]))));t=shapely.ops.substring(q['l'],a,b);q['tn']=list(q.get('tn') or [])+[t]
    for k in('cu','bk'): q[k]=[v for o in q.get(k) or [] for v in getattr(o.difference(t.buffer(1)),'geoms',[o.difference(t.buffer(1))]) if v.length>3]
    if 'vk' in q: vk=np.asarray(q['vk']).copy();vk[(np.asarray(q['vs'])>=a)&(np.asarray(q['vs'])<=b)]=6;q['vk']=vk
    print('under ground',y,round(t.length))
n0=len(PT);PT[:]=[t for t in PT if not(t[0] in('xing','barrier','board') and 24735<t[1]<24765 and 7200<t[2]<7245)];print('crossings off',n0-len(PT))
# the footbridge over the platforms reaches the other side of the last track
b=min((b for b in BL if b['k']=='footbridge'),key=lambda b:b['g'].distance(Point(14272,8215)));x,y,w_,h_,a_,*rest=b['parts'][0];y0=y-h_/2;y1=8235.6;b['parts'][0]=(x,(y0+y1)/2,w_,y1-y0,a_,*rest);b['g']=box(x-w_/2,y0,x+w_/2,y1);print('footbridge',b['g'].bounds)
json.dump(flat+[[20183,7666,12],[6658,7741,12],[24735,7228,6],[14272,8229,9]],open('/tmp/bt/z245.json','w'))
# pieces of bridges and ramps left behind by roads that were changed later
nl=0
for r in RD:
    if r['c'] not in('trail','path'): continue
    for k in('ov','oa'):
        n_=[]
        for v in r.get(k) or []:
            if r.get('gone'): nl+=1;continue
            if v.length>0 and max(r['l'].distance(v.interpolate(f,normalized=True)) for f in(.1,.5,.9))<1: n_.append(v);continue
            nl+=1;e0,e1=Point(v.coords[0]),Point(v.coords[-1]);a,b=sorted((r['l'].project(e0),r['l'].project(e1)))
            if k=='oa' and v.distance(Point(10869,9148))>45 and max(r['l'].distance(e0),r['l'].distance(e1))<9 and min(r['l'].distance(e0),r['l'].distance(e1))<3 and b-a>4: n_.append(shapely.ops.substring(r['l'],a,b));print('ramp follows its path',r['c'],[round(z) for z in v.bounds],round(b-a))
        r[k]=n_
print('left behind',nl)
