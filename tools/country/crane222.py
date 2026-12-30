"""White Crane station 222. The footprint uses #740's local u/v axes.
Rebuild only the overbridge, leaving both platform decks exactly in place.
"""
import json
import math
import subprocess as sp
import numpy as np

REV='c99e56ce3edc891c0447bf769db27fd3d3ed82ee'
DARK='39405a'
WOOD='b98f62'
RED='c74b39'
TILE='68759a'


def build(t,edges):
    source=REV+':docs/design/world/codex/白鹤城/房子设计/大房子/大房子.json'
    houses=json.loads(sp.check_output(['git','-c','gc.auto=0','show',source]))
    house=next(h for h in houses if h['编号']==222)
    origin=house['位置']
    o=np.array(origin['门面正中'])
    e=np.array([origin['往右'],origin['往屋里']])
    level=origin['一楼地板海拔']
    parts=house['外面的东西']
    deck=next(x for x in parts if x.get('范围')==[41.4,11.2,45.,25.8])
    bed=level+deck['底']
    top=bed+deck['高']
    assert (round(bed,2),round(top,2))==(26.62,26.87)

    def at(u,v,h):
        return np.array([*(o+[u,v]@e),h])
    def board(u,v,a,b,y,w,h,col=DARK):
        t.rail(at(u,v,y),at(a,b,y),w,h,col)
    def post(u,v,y,h,r,col=DARK,n=12):
        base=[at(u+r*math.cos(i*2*math.pi/n),v+r*math.sin(i*2*math.pi/n),y) for i in range(n)]
        d=np.array([0.,0.,h-y])
        for j,a in enumerate(base):
            b=base[j-1]
            t.quad(b,a,a+d,b+d,col)
    def deck_level(u,v):
        x,z,_=at(u,v,0)
        # Existing back curb and flat 90 cm boarding band on either side.
        no=20 if v<18.5 else 21
        row=np.array(next(r['边'] for r in edges if r['月台']==no))
        h=np.interp(z,row[:,1],row[:,2])
        return 21.48+(h-21.48)*np.clip((x-26282.30)/4.90 if no==20 else (26297.9-x)/5.10,0,1)
    board(43.2,11.2,43.2,25.8,bed,3.60,top-bed,WOOD)
    for u in [41.41,44.99]:
        board(u,11.2,u,25.8,bed+.048,.054,.09,'7e5143')
    for part in parts:
        if part['东西']!='圆柱' or part.get('u',0)<41:continue
        u,v=part['u'],part['v']
        base=deck_level(u,v)
        post(u,v,base-.10,bed,part['半径'])
        post(u,v,bed-.19,bed,.165,'96694e')
        post(u,v,base-.10,base+.17,.18,'8e8473')
        post(u,v,base+.17,base+.22,.15,'b39c83')
    # New 1.1 m rails replace the superseded low rails. No two full slabs
    # of glazing overlap. End the rails on either side of each stair mouth.
    for u,v,a,b in [(44.96,11.24,44.96,25.76),(41.44,13.30,41.44,23.70),
                     (41.42,11.24,44.92,11.24),(41.42,25.76,44.92,25.76)]:
        count=math.ceil(math.hypot(u-a,v-b)/.30)
        for i in range(count+1):
            f=i/count
            r=.028 if i%4 else .042
            post(u+(a-u)*f,v+(b-v)*f,top,top+1.06,r,DARK,6)
        for h,w,col in [(.13,.06,DARK),(.88,.047,DARK),(1.03,.085,RED)]:
            board(u,v,a,b,top+h,w,.07,col)
    for side in (11.35,23.75):
        steps=sorted((q['范围'] for q in parts if q['东西']=='方块' and
                      q.get('范围',[0,0])[1]==side and q['范围'][0]>=31.5),key=lambda q:q[0])
        assert len(steps)==33 and steps[0][0]==31.5 and steps[-1][2]==41.4
        # The station drawing uses the hall floor as stair zero, lower
        # than the as-built platform. Interpolate to the actual deck so
        # the six extra treads do not disappear inside the paving.
        def h(i,v):
            f=(i+1)/34.
            return (1-f)*deck_level(31.5,v)+f*top
        for i,(u,v,a,b) in enumerate(steps):
            y=h(i,v);z=h(i,b)
            nose=at(u,v,y);tail=at(u,b,z)
            near=at(a,v,y);far=at(a,b,z)
            t.quad(nose,tail,far,near,WOOD if i%3 else 'be966c')
            t.quad(at(u,b,h(i-1,b)),tail,nose,at(u,v,h(i-1,v)),'8d604d')
            # Sloped soffit and closed stringers behind each exposed riser.
            y0=h(i-1,v)-.21;z0=h(i-1,b)-.21
            t.quad(at(u,v,y0),at(a,v,y-.21),at(a,b,z-.21),at(u,b,z0),'80584a')
            t.quad(nose,near,at(a,v,y-.21),at(u,v,y0),'946344')
            t.quad(tail,at(u,b,z0),at(a,b,z-.21),far,'946344')
        for v in (side+.052,side+1.848):
            for i in range(0,34,3):
                u=31.5+.3*i
                post(u,v,h(i-1,v)-.08,h(i,v)+.97,.036,DARK,8)
            for dh,col in ((.53,DARK),(.96,RED)):
                t.rail(at(31.5,v,h(0,v)+dh),at(41.4,v,top+dh),.062,.065,col)
    # The eave in the old model was 29.595. Keeping this clear height
    # avoids the 1.33 m headroom resulting from the unraised concept roof.
    soffit=29.595
    for u in (41.53,44.87):
        for v in (11.49,14.20,22.80,25.51):
            post(u,v,top,soffit+.08,.091,'714637')
            post(u,v,top,top+.12,.119,DARK)
            post(u,v,soffit-.17,soffit,.122,RED)
        board(u,11.13,u,25.87,soffit-.11,.176,.18,'80584a')
    for v in (11.47,14.20,18.5,22.80,25.53):
        board(41.42,v,44.98,v,soffit,.13,.14,'c19672')
    # Lifted corners, planked soffit, folded eave trim, full ridge cap.
    def surface(u,v):
        return soffit+.9*max(0,1-abs((u-43.2)/2.2))**1.32+.30*max(0,abs(v-18.5)-6.15)**2
    us=np.linspace(41.,45.4,15)
    vs=[10.8,11.0,11.25,11.55,11.9,25.1,25.45,25.75,26.,26.2]
    for u,a in zip(us,us[1:]):
        for v,b in zip(vs,vs[1:]):
            corners=[at(x,y,surface(x,y)) for x,y in [(u,v),(u,b),(a,b),(a,v)]]
            lower=[q-[0,0,.12] for q in corners]
            t.quad(*corners,TILE)
            t.quad(*lower[::-1],'d9b894')
            for i,edge in enumerate((u==41.,b==26.2,a==45.4,v==10.8)):
                if edge:
                    j=(i+1)%4
                    t.quad(lower[i],lower[j],corners[j],corners[i],'48536c')
    for v,b in zip(vs,vs[1:]):
        t.rail(at(43.2,v,surface(43.2,v)-.06),at(43.2,b,surface(43.2,b)-.06),.185,.144,'48536c')
