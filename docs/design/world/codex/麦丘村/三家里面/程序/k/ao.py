# 墙、顶、地的接触影子：梁下、窗台下、家具贴着墙和地的地方、墙角，淡淡暗一点。写进这间房外壳的顶点颜色，不多用贴图
from kit2 import *
from mathutils.bvhtree import BVHTree
import os
def form(PL):
    # 每件东西自己的明暗：凹进去的、底下的、靠近地面的地方暗一点。物品是共用的，所以只看它自己和它站的那块地
    n=20;ph=[math.acos(math.sqrt(1-(i+.5)/n)) for i in range(n)];DS=[(sin(p)*cos(i*2.39996),sin(p)*sin(i*2.39996),cos(p)) for i,p in enumerate(ph)];done=set()
    for k,o in PL:
        me=o.data
        if k in done or k.startswith(('墙_','顶_','地_','玻璃','纱','踢脚','炉火','编织','门垫','地垫','走道毯','窗_','窗C','门框')) or any(m.name in('flame','glow','bulb','glass') for m in me.materials):continue
        done.add(k);co=[v.co for v in me.vertices];lo=[min(c[i] for c in co) for i in range(3)];hi=[max(c[i] for c in co) for i in range(3)];sz=[hi[i]-lo[i] for i in range(3)];big=max(sz)
        if big<.12 or len(co)>60000:continue
        bm=bmesh.new();bm.from_mesh(me);st=max(.10,big/16)
        if big>.35:
            for ax in range(3):
                m=int(sz[ax]/st)
                for j in range(1,m+1):
                    p=Vector(lo);p[ax]=lo[ax]+sz[ax]*j/(m+1)+.00137;nn=Vector([float(i==ax) for i in range(3)])
                    F=[f for f in bm.faces if f.calc_area()>.0025 and min(v.co[ax] for v in f.verts)<p[ax]-.004 and max(v.co[ax] for v in f.verts)>p[ax]+.004]
                    if F:bmesh.ops.bisect_plane(bm,geom=F+list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts}),dist=1e-5,plane_co=p,plane_no=nn)
        bm.normal_update();V=[v.co.copy() for v in bm.verts];bm.verts.index_update();Fq=[tuple(v.index for v in f.verts) for f in bm.faces];rot=o.matrix_world.to_euler();ground=abs(o.matrix_world.translation.z)<.06 and abs(rot.x)+abs(rot.y)<.2
        if ground:a=len(V);V+=[Vector(q) for q in((-9,-9,lo[2]-.002),(9,-9,lo[2]-.002),(9,9,lo[2]-.002),(-9,9,lo[2]-.002))];Fq.append((a,a+1,a+2,a+3))
        B=BVHTree.FromPolygons(V,Fq,epsilon=0);cl=bm.loops.layers.color.get('Col') or bm.loops.layers.float_color.get('Col');C={};E_=.16 if any(m.name.replace('纱_','') in('linen','oat','ticking','check','gingham','mustard','plaid') for m in me.materials) else .34;R_=min(.5,max(.10,big*.45))
        for f in bm.faces:
            nw=f.normal
            if nw.length<.5:continue
            x=nw.orthogonal().normalized();y=nw.cross(x)
            for l in f.loops:
                c=l.vert.co;key=(round(c.x,3),round(c.y,3),round(c.z,3),round(nw.x,1),round(nw.y,1),round(nw.z,1))
                if key not in C:
                    p=c+nw*.004;q=0.
                    for a,b,d in DS:
                        h=B.ray_cast(p,x*a+y*b+nw*d,R_)
                        if h[0] is not None and h[3]>.018:q+=(1-h[3]/R_)**.7
                    C[key]=min(1,q/n*1.15)
                q=C[key];w=l[cl];g=1.-.10*max(0,-nw.z);l[cl]=(w[0]*(1-E_*q)*g,w[1]*(1-1.06*E_*q)*g,w[2]*(1-E_*q)*g,w[3] if len(w)>3 else 1)
        bm.to_mesh(me);bm.free()
def bake(PL,R_=.55,K=.46):
    form(PL)
    step=.10;own=[(k,o) for k,o in PL if k.startswith(('墙_','顶_')+(() if os.path.exists(f'/室内/k/floormap.py') else ('地_',)))];V=[];F=[]
    for k,o in PL:
        if k.startswith(('玻璃','纱')) or '窗帘' in k or '晾衣绳' in k:continue
        b=len(V);mw=o.matrix_world;V+=[mw@v.co for v in o.data.vertices];F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons if o.data.materials[p.material_index].name not in('flame','glow','bulb')]
    B=BVHTree.FromPolygons(V,F,epsilon=0)
    n=28;ph=[math.acos(math.sqrt(1-(i+.5)/n)) for i in range(n)];DS=[(sin(p)*cos(i*2.39996),sin(p)*sin(i*2.39996),cos(p)) for i,p in enumerate(ph)]
    for k,o in own:
        me=o.data;bm=bmesh.new();bm.from_mesh(me);mw=o.matrix_world;im=mw.inverted();st=step*(1.5 if k.startswith(('地_','顶_')) else 1)
        co=[v.co for v in bm.verts];lo=[min(c[i] for c in co) for i in range(3)];hi=[max(c[i] for c in co) for i in range(3)]
        for ax in range(3):
            if hi[ax]-lo[ax]<st*1.5:continue
            m=int((hi[ax]-lo[ax])/st);nn=Vector([float(i==ax) for i in range(3)])
            for j in range(1,m+1):
                p=Vector(lo);p[ax]=lo[ax]+(hi[ax]-lo[ax])*j/(m+1)+.00137
                big=[f for f in bm.faces if f.calc_area()>.004 and min(v.co[ax] for v in f.verts)<p[ax]-.002 and max(v.co[ax] for v in f.verts)>p[ax]+.002]
                if not big:continue
                es={e for f in big for e in f.edges};vs={v for f in big for v in f.verts};bmesh.ops.bisect_plane(bm,geom=big+list(es)+list(vs),dist=1e-5,plane_co=p,plane_no=nn)
        bm.normal_update();cl=bm.loops.layers.color.get('Col') or bm.loops.layers.float_color.get('Col');C={};N3=mw.to_3x3()
        for f in bm.faces:
            nw=(N3@f.normal).normalized()
            if nw.length<.5:continue
            x=nw.orthogonal().normalized();y=nw.cross(x)
            for l in f.loops:
                c=mw@l.vert.co;key=(round(c.x,3),round(c.y,3),round(c.z,3),round(nw.x,1),round(nw.y,1),round(nw.z,1))
                if key not in C:
                    p=c+nw*.006;q=0.
                    for a,b,d in DS:
                        h=B.ray_cast(p,x*a+y*b+nw*d,R_)
                        if h[0] is not None and h[3]>.03:q+=(1-h[3]/R_)**.8
                    C[key]=q/n
                q=min(1.,C[key]*1.15);w=l[cl];l[cl]=(w[0]*(1-K*q),w[1]*(1-K*1.05*q),w[2]*(1-K*.97*q),w[3] if len(w)>3 else 1)
        bm.to_mesh(me);bm.free()
        print('影子',k,len(me.polygons),len(C),flush=True)
