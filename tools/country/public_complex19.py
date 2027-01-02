"""Public multi-building plans in the round 19 survey. One floor set per plan."""
from collections import Counter
import entry
from entry_audit import decode
from entry_finish import encode
import csv
import numpy as np
import shapely as sh
import large_plan as lp

# Only named building envelopes. Do not turn platforms, bridge, tower, carport
# or the neighbouring station WC into more copies of the supplied floor plans.
OWNERS={'31':[31,16597], '2225':[2225,2226,2227], '2410':[2410],
        '87':[87,88], '2290':[2290,2291], '16699':[16699,16700], '13328':[13328]}
CONFLICTS={
    '83':'大教堂主厅 90.77 米，横厅与两塔 91.80 米。第五层地板 110.77 米已高过塔顶起坡 109.95 米',
    '2234':'中学主楼 82.00 米，钟楼 81.70 米，配楼 81.20 米。共用首层与钟楼四、五层需统一基准',
    '91':'车站第 4 组为另一个首层站厅，图纸 88.30 米、站厅 90 实装 88.20 米，天桥 89 无独立房壳，16609 已有单独室内',
    '13363':'地下层 69.40 米低于入口 76.90 米，需地表开洞、地下流送和水面，不能在实地表下另铺楼板',
}

def targets(root,rows):
    with (root/'public/sites.csv').open(encoding='utf-8-sig') as f:
        keys={(r['地区'],r['编号'])for r in csv.DictReader(f) if r['通行层']=='多编号组合体'}
    selected=[r for r in rows if (r['地区'],r['编号'])in keys]
    assert {r['编号'] for r in selected}==set(OWNERS)|set(CONFLICTS)
    return selected

def bounds(d):
    blocks=set()
    for f in d['里面']:
        blocks.update(b['体量'] for band in f['墙'] for b in band['块'])
        blocks.update(f.get('没有墙的体量',[]))
    return sh.union_all([lp.footprint(d['体量'][n-1])for n in sorted(blocks)])

def review(row,d,anchors,meshes,existing,gates,local):
    ids=d['地图编号']
    floor=d['位置']['一楼地板海拔']
    k=row['编号']
    row['分段实装标高']=' / '.join(f"{i}={anchors[str(i)][1]}" if str(i)in anchors else f"{i}=无独立外墙" for i in ids)
    row['设计标高']=' / '.join(f"{f['地板高']+floor:.2f}" for f in d['里面'])
    if k in CONFLICTS:return CONFLICTS[k]
    selected=OWNERS[k]
    assert set(selected)<=set(ids)
    for n in selected:
        u=str(n)
        assert u not in existing and u not in gates and u in meshes
        # 16597 is a detached entrance awning, not a second ground floor.
        if n!=16597:assert abs(anchors[u][1]-floor)<.001
    row['建筑段']=' '.join(map(str,selected))
    return None

def lookup(doors):
    return {str(n):plan for k,plan in doors.items() for n in OWNERS[k]}

def modes(gates,doors):
    for gate in gates:
        k,x,y,z=gate[:4]
        q,=[v for v in doors[k]if max(abs(x-v[1]),abs(z-v[3]))<.001]
        if q[8]=='往上拉的大门':gate[8]=2

def overlay(path,slug,designs,lib):
    """Recess duplicate base caps below the floor. Restore the 13328 glass entrance."""
    catalog,patches=decode(path,True)
    d=entry.base/slug
    survey=entry.places.read_json(d/'houses.json')
    caps=Counter()
    for i,stream in enumerate(survey['streams']):
        store=d/f'houses{i:02}.bin'
        name=store.relative_to(entry.ROOT/'game').as_posix()
        with store.open('rb') as f:
            for mat,key in stream:
                off=f.tell()
                foundation=(key in (31,2227,2410) and mat in ('Stone','Walls'))
                shop=(key==13328 and mat in ('Timber','Props'))
                if not (foundation or shop):
                    for _ in range(4):entry.places.read(f,False)
                    continue
                pos,norm,col=(entry.places.read(f)for _ in range(3))
                assert not entry.places.read(f,False)
                src=np.column_stack((pos.reshape(-1,3),norm.reshape(-1,3),col.reshape(-1,4))).reshape(-1,3,10)
                spans,parts=patches.get((name,off),([],[]))
                skip=np.zeros(len(src),bool)
                for lo,hi in zip(spans[::2],spans[1::2]):skip[lo:hi]=True
                if foundation:
                    top=survey['anchors'][str(key)][1]
                    size=np.abs(np.linalg.det(src[:,1:,[0,2]]-src[:,:1,[0,2]]))/2
                    hit=(np.max(abs(src[:,:,1]-top),axis=1)<.001)&(size>2)
                    if not hit.any():continue
                    assert not skip[hit].any()
                    caps[key]+=int(hit.sum())
                    changed=src[hit].copy()
                    changed[:,:,1]-=.035 if mat=='Stone' else .067
                    parts.append((-1,changed))
                    skip|=hit
                else:
                    plan=designs['13328']
                    # #740 specifies vehicles, plate samples, seats and counters.
                    # The procedural shop-window bottles were occupying its door.
                    assert not any('货架' in q['型号']for q in plan['里面'][0]['家具'])
                    x,z=plan['位置']['门面正中']
                    y=plan['位置']['一楼地板海拔']
                    c,s=plan['位置']['往右']
                    def stock(q):
                        u=(q[:,:,0]-x)*c+(q[:,:,2]-z)*s
                        return (u.max(1)<-.5)&(q[:,:,1].max(1)<y+1.17)
                    hit=stock(src)
                    assert hit.sum()==(56 if mat=='Timber' else 1080)
                    # Keep the sill and the lower wood panels of the glazed door.
                    # Return the projecting ledge to the window reveal instead
                    # of leaving a deep shelf in the doorway when it slides.
                    def recess(q):
                        q=q.copy()
                        v=(q[:,:,0]-x)*s-(q[:,:,2]-z)*c
                        step=np.maximum(0.,v-.04)*.93
                        q[:,:,0]-=s*step
                        q[:,:,2]+=c*step
                        return q
                    if mat=='Timber':
                        import ctypes
                        src[hit]=recess(src[hit])
                        index,= [j for j,g in enumerate(catalog) if g[0]=='13328']
                        gate=catalog[index]
                        frames=np.array([*gate[1:8],-.51,.94],dtype='<f8')
                        xyz,normal,color=[np.ascontiguousarray(a) for a in (src[:,:,:3],src[:,:,3:6],src[:,:,6:])]
                        tags=np.empty(8192,'<i4')
                        pieces=np.empty((len(tags),3,10),'<f4')
                        cut=np.zeros(len(src),'<i4')
                        ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
                        n=lib.clip(len(src),ptr(xyz),ptr(normal),ptr(color),1,ptr(frames),ptr(cut),len(tags),ptr(pieces),ptr(tags))
                        assert n>0
                        skip=cut!=0
                        parts=[(-1,pieces[:n][tags[:n]==0]),(index,pieces[:n][tags[:n]==1])]
                        if (hit&~skip).any():parts.append((-1,src[hit&~skip]))
                    else:
                        parts=[(i,q[~stock(q)])for i,q in parts if (~stock(q)).any()]
                    skip|=hit
                spans=np.flatnonzero(np.diff(np.r_[0,skip,0])).tolist()
                patches[name,off]=spans,parts
    assert caps=={'cherry':{31:6,2227:2},'maple':{2410:4},'oldcity':{}}[slug],caps
    path.write_bytes(encode(catalog,patches))
