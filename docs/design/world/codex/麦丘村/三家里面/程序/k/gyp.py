# 家里的平石膏天花板：梁收在上面看不到。一整片抹平的石膏、墙边一圈细线脚、吊灯和烟管处的石膏座
# 用法：ROOM=S1 python3 gyp.py  →  /室内/k/gyp_out/<房号>/ 墙_*.glb 顶_*.glb
import os,sys,time
import numpy as np
from PIL import Image
HP=2.80                                   # 石膏面离地；梁底是 2.818
if not os.path.exists('tex/gyp.png'):     # 比墙白一点的石膏，抹痕跟墙同一张，很淡
    a=np.asarray(Image.open('tex/plaster.png').convert('RGB')).astype(float);d=a-a.mean((0,1));Image.fromarray(np.clip(np.array([249,244,232])+d*.9,0,255).round().astype('u1')).save('tex/gyp.png')
    Image.open('tex/plaster_n.png').save('tex/gyp_n.png')
import kit2;kit2.MT['gyp']=('gyp',.92,0,1.9,.55)
from sel import *
from mathutils.bvhtree import BVHTree
import gypsum as G_
TEA=RID in('T8','T9');KEEP=RID in('K1','R6','T8')        # 库房、放粮食的房间、茶亭楼下留梁：只重算影子、补板缝
if RID=='T9':HP=2.47                 # 茶亭楼上本来只有 2.48：梁收进屋顶里，石膏贴在原来的高度
LAMP=('动_搪瓷灯','动_布罩吊灯','动_搪瓷短灯')
SKIPH=LAMP+('墙_','顶','地','梁','大梁','梁钩','动_','绳头','玻璃','纱','楼梯','木柱')
def hull(P):
    P=sorted(set(P));h=[]
    for it in(P,P[::-1]):
        b=len(h)
        for p in it:
            while len(h)-b>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=1e-9:h.pop()
            h.append(p)
        h.pop()
    return h
def simp(h,tol=.012):
    h=list(h);go=True
    while go and len(h)>4:
        D=[]
        for i,p in enumerate(h):a,b=Vector(h[i-1]),Vector(h[(i+1)%len(h)]);t=(b-a).normalized();q=Vector(p)-a;D.append(abs(t.x*q.y-t.y*q.x))
        i=int(np.argmin(D));go=D[i]<tol
        if go:h.pop(i)
    return h
def tall(out):       # 一直伸到石膏上面的东西：自己切一刀看它多大
    N=[];PI=[]
    for k,o in PL:
        if k.startswith(SKIPH):continue
        P=[o.matrix_world@v.co for v in o.data.vertices]
        if max(p.z for p in P)<HP-.004:continue
        Q=set()
        for e in o.data.edges:
            a,b=P[e.vertices[0]],P[e.vertices[1]]
            if (a.z-HP)*(b.z-HP)<0:t=(HP-a.z)/(b.z-a.z);q=a.lerp(b,t);Q.add((round(q.x,4),round(q.y,4)))
        if len(Q)<3:print('没切到',k);continue
        h=hull(list(Q));x=[p[0] for p in h];y=[p[1] for p in h];w,d=max(x)-min(x),max(y)-min(y)
        if max(w,d)<.25:PI.append(((max(x)+min(x))/2,(max(y)+min(y))/2,max(w,d)/2))
        else:N.append(simp(h))
        print('到顶的东西',k[:24],[round(v,3) for v in(min(x),max(x),min(y),max(y))],flush=True)
    return N,PI
def roll(out,h):       # 凸多边形转成「从墙进、到墙出」的顺序
    P=G_.clean(out);best=min(range(len(P)),key=lambda i:min(G_.wall_dist([P[i],P[(i+1)%len(P)]],np.array([p[0]]),np.array([p[1]]))[0] for p in h));a,b=P[best],P[(best+1)%len(P)];t=(b-a)/np.linalg.norm(b-a);m=np.array([-t[1],t[0]]);h=h[::-1];d=[(np.array(p)-a)@m for p in h]
    k=[i for i in range(len(h)) if d[i]<=.03]
    if k:s_=next(i for i in k if (i+1)%len(h) not in k);h=h[s_:]+h[:s_]
    else:s_=min(range(len(h)),key=lambda i:(round(d[i],2),(np.array(h[i])-a)@t));h=h[s_:]+h[:s_]
    return h
def ceil_gyp(out,L,PI):
    x=[p[0] for p in out];y=[p[1] for p in out];F=[];V=[(p[0],p[1],HP) for p in out]
    # 板用轮廓自己当一片，格子在算影子时再切；边往墙里伸 1 厘米
    V2,_=G_.sweep(out,[(-.01,0),(0,0)],HP);V=[V2[i*2] for i in range(len(V2)//2)]
    obj(V,[tuple(range(len(V)))[::-1]],'gyp',var=0,edge=0,fix=False,name='板');v,f=G_.sweep(out,G_.PROFILE,HP);obj(v,f,'gyp',var=0,edge=0,fix=False,ang=40,name='线脚')
    for a,b in L:lathe(G_.ROSE_P,'gyp',at=(a,b,HP),seg=56,var=0,edge=0)
    for a,b,q in PI:lathe(G_.collar(q),'gyp',at=(a,b,HP),seg=48,var=0,edge=0)
def back(me):       # 留梁的房间：每块天花板板子中间加一片深一点的底，板缝变成一条连续的暗线，不漏光
    bm=bmesh.new();bm.from_mesh(me);seen=set();cl=bm.loops.layers.color.get('Col') or bm.loops.layers.float_color.get('Col');uv=bm.loops.layers.uv.active;B_=[]
    for f in bm.faces:
        if f.index in seen:continue
        st=[f];seen.add(f.index);P=[]
        while st:
            g=st.pop();P+=[v.co.copy() for v in g.verts]
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:seen.add(h.index);st.append(h)
        lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)]
        if hi[2]-lo[2]>.004:B_.append((lo,hi))
    for lo,hi in B_:
        e=.003;z=lo[2]+.011;vs=[bm.verts.new(p) for p in((lo[0]-e,hi[1]+e,z),(hi[0]+e,hi[1]+e,z),(hi[0]+e,lo[1]-e,z),(lo[0]-e,lo[1]-e,z))];f=bm.faces.new(vs);f.material_index=0
        for l in f.loops:
            l[cl]=(.52,.47,.38,1)
            if uv:l[uv].uv=(l.vert.co.x/.8,l.vert.co.y/.8)
    bm.to_mesh(me);bm.free()
DOT=[];NB=[];OUTS={}
def bake(own,rest,R_=.55,K0=.46,n=72):       # 接触影子：靠近挂着的东西和家具的地方格子细，挡住的点也算，影子就不会斜着断开
    V=[];F=[];BX=[]
    for k,o in own+rest:
        if k.startswith(('玻璃','纱')) or '窗帘' in k or '晾衣绳' in k or k.startswith(LAMP+('开关',)):continue
        b=len(V);mw=o.matrix_world;q=[mw@v.co for v in o.data.vertices];V+=q;F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons if o.data.materials[p.material_index].name not in('flame','glow','bulb')]
        if (k,o) in rest:BX.append([min(c[i] for c in q)-.05 for i in range(3)]+[max(c[i] for c in q)+.05 for i in range(3)])
    B=BVHTree.FromPolygons(V,F,epsilon=0);ph=[math.acos(math.sqrt(1-(i+.5)/n)) for i in range(n)];DS=[(sin(p)*cos(i*2.39996),sin(p)*sin(i*2.39996),cos(p)) for i,p in enumerate(ph)]
    for k,o in own:
        K=.27 if k in OUTS else K0;me=o.data;bm=bmesh.new();bm.from_mesh(me);mw=o.matrix_world;co=[mw@v.co for v in bm.verts];lo=[min(c[i] for c in co) for i in range(3)];hi=[max(c[i] for c in co) for i in range(3)]
        near=[b for b in BX if all(b[i]<hi[i]+.02 and b[i+3]>lo[i]-.02 for i in range(3)) and max(b[i+3]-b[i] for i in range(3))>.16]
        def cut(st,lim,test):
            for ax in range(3):
                if hi[ax]-lo[ax]<st*1.5:continue
                m=int((hi[ax]-lo[ax])/st)
                for j in range(1,m+1):
                    p=Vector((0,0,0));p[ax]=lo[ax]+(hi[ax]-lo[ax])*j/(m+1)+.00137;nn=Vector([float(i==ax) for i in range(3)])
                    big=[f for f in bm.faces if f.calc_area()>lim and min(v.co[ax] for v in f.verts)<p[ax]-.002 and max(v.co[ax] for v in f.verts)>p[ax]+.002 and test(f)]
                    if big:bmesh.ops.bisect_plane(bm,geom=big+list({e for f in big for e in f.edges})+list({v for f in big for v in f.verts}),dist=1e-5,plane_co=p,plane_no=nn)
        cut(.15 if k.startswith('顶_') else .10,.004,lambda f:True)
        if k in OUTS:       # 靠墙一圈加三道，灯座、烟道、烟管旁边格子细
            ed=OUTS.get(k)
            for q0,q1 in ([(ed[i-1],ed[i]) for i in range(len(ed))] if ed else []):
                ax=0 if abs(q0[0]-q1[0])<.002 else 1 if abs(q0[1]-q1[1])<.002 else None
                if ax is None:continue
                u0,u1=sorted((q0[1-ax],q1[1-ax]))
                for d in(-.22,-.15,-.10,-.066,.066,.10,.15,.22):
                    v=float(q0[ax])+d;p=Vector((0,0,0));p[ax]=v;nn=Vector([float(i==ax) for i in range(3)]);big=[f for f in bm.faces if f.calc_area()>.0012 and min(q.co[ax] for q in f.verts)<v-.002 and max(q.co[ax] for q in f.verts)>v+.002 and abs(f.calc_center_median().z-HP)<.0005 and u0-.16<f.calc_center_median()[1-ax]<u1+.16]
                    if big:bmesh.ops.bisect_plane(bm,geom=big+list({e for f in big for e in f.edges})+list({v_ for f in big for v_ in f.verts}),dist=1e-5,plane_co=p,plane_no=nn)
            def t2(f):
                c=f.calc_center_median()
                return abs(c.z-HP)<.0005 and (any(math.hypot(c.x-a,c.y-b)<r+.17 for a,b,r in DOT) or any(a-.20<c.x<b+.20 and d-.20<c.y<e+.20 for a,b,d,e in NB))
            cut(.032,.0009,t2)
        if k.startswith('墙_'):
            sz=lambda b:max(b[i+3]-b[i] for i in range(3))-.10
            def t(f,B_):c=f.calc_center_median();return any(all(b[i]-.03<c[i]<b[i+3]+.03 for i in range(3)) for b in B_)
            cut(.055,.0030,lambda f:t(f,near));cut(.028,.0009,lambda f:t(f,[b for b in near if sz(b)<.62 and sz(b)>.15 and b[2]>1.0]))
        bm.normal_update();cl=bm.loops.layers.color.get('Col') or bm.loops.layers.float_color.get('Col');C={};N3=mw.to_3x3()
        kf=lambda f,l,nw:(round(l.vert.co.x,3),round(l.vert.co.y,3),round(l.vert.co.z,3),round(nw.x,1),round(nw.y,1),round(nw.z,1));HID_=set();NE={}
        for f in bm.faces:
            nw=(N3@f.normal).normalized()
            if nw.length<.5:continue
            x=nw.orthogonal().normalized();y=nw.cross(x);ks=[kf(f,l,nw) for l in f.loops]
            for i,l in enumerate(f.loops):
                key=ks[i];NE.setdefault(key,set()).update((ks[i-1],ks[(i+1)%len(ks)]))
                if key not in C:
                    p=mw@l.vert.co+nw*.006;q=0.;m_=0
                    for a,b,d in DS:
                        h=B.ray_cast(p,x*a+y*b+nw*d,R_)
                        if h[0] is not None and h[3]>.004:q+=(1-h[3]/R_)**.8;m_+=h[3]<.035
                    C[key]=q/n
                    if m_>n*.45:HID_.add(key)
        left=set(HID_)            # 藏在东西后面的点：不照它自己算，用旁边看得见的点接过去，边上就不会有黑尖角
        while left:
            new={k_:np.mean([C[j] for j in NE[k_] if j not in left]) for k_ in left if any(j not in left for j in NE[k_])}
            if not new:break
            C.update(new);left-=set(new)
        if k.startswith('墙_'):      # 同一面上 2 厘米左右抹匀，细长格子不会留下直线
            from scipy.spatial import cKDTree
            G={}
            for q_ in C:G.setdefault(q_[3:],[]).append(q_)
            for Q_ in G.values():
                vis=[q_ for q_ in Q_ if q_ not in HID_] or Q_;T_=cKDTree(np.array([q_[:3] for q_ in vis]));val=np.array([C[q_] for q_ in vis]);d_,i_=T_.query(np.array([q_[:3] for q_ in Q_]),k=min(24,len(vis)));d_=d_.reshape(len(Q_),-1);i_=i_.reshape(len(Q_),-1);w_=np.exp(-((d_-d_[:,:1])/.024)**2/2);r_=(w_*val[i_]).sum(1)/w_.sum(1)
                for q_,v_ in zip(Q_,r_):C[q_]=float(v_)
        for f in bm.faces:
            nw=(N3@f.normal).normalized()
            if nw.length<.5:continue
            for l in f.loops:q=min(1.,C[kf(f,l,nw)]*1.15);w=l[cl];l[cl]=(w[0]*(1-K*q),w[1]*(1-K*1.05*q),w[2]*(1-K*.97*q),1)
        bm.to_mesh(me);bm.free();print('影子',k,len(me.polygons),len(C),flush=True)
TORD=dict(L=[0,9,10,11,13,12,8,7,6,5,4,3,2,1],P=[14,15,16,17,18,19],Q=[20,21,22,23],C=[24,25,26,27],W=[28,29,30,31],K=[32,33,34,35])
def tea_outline(r):
    W=[globals()['WALLS'][i] for i in TORD[r]];P=[]
    for i in range(len(W)):a,b=W[i-1],W[i];P.append((a[1],b[1]) if a[0]=='x' else (b[1],a[1]))
    return P
def run():
    t0=time.time();build();bpy.context.view_layer.update()
    if TEA:exec(open('cut9.py').read(),globals())
    if not KEEP:PL[:]=[(k,o) for k,o in PL if not k.startswith(('梁_','梁'))or k.startswith('梁钩')]
    if KEEP:
        if not TEA:
            for k,o in PL:
                if k.startswith('顶_'):back(o.data)
    else:
        rs={f'顶_T9{r}':tea_outline(r) for r in TORD} if TEA else {next(k for k,_ in PL if k.startswith('顶_')):[(ROOMS[RID][i],ROOMS[RID][j]) for i,j in((0,1),(2,1),(2,3),(0,3))]}
        L=[tuple(o.location[:2]) for k,o in PL if k.startswith(LAMP)];NN,PI=tall(None);NB.extend([(min(p[0] for p in h),max(p[0] for p in h),min(p[1] for p in h),max(p[1] for p in h)) for h in NN]);DOT.extend([(*q,.118) for q in L]+[(a,b,r+.04) for a,b,r in PI]);ins=lambda o,x,y:bool(G_.inside(G_.clean(o),np.array([x]),np.array([y]))[0])
        kill=[k for k,_ in PL if k.startswith('顶_')];PL[:]=[q for q in PL if q[0] not in kill]
        for nm,out in rs.items():
            for h in NN:
                c=np.mean(h,0)
                if ins(out,*c):out=G_.put_notch(out,roll(out,h))
            OUTS[nm]=G_.clean(out);l=[q for q in L if ins(out,*q)];pi_=[q for q in PI if ins(out,*q[:2])];kit2.FN['石膏_'+nm]=lambda out=out,l=l,pi_=pi_:ceil_gyp(out,l,pi_);c=kit2.put('石膏_'+nm);PL.pop();PL.append((nm,c));print('轮廓',nm,[p.round(3).tolist() for p in OUTS[nm]],'灯',len(l),'管',len(pi_),flush=True)
        bpy.context.view_layer.update()
    own=[(k,o) for k,o in PL if k.startswith(('墙_','顶_')) and k!='墙_楼梯口上段' and k!='墙_楼下看到的'];bake(own,[q for q in PL if q not in own])
    O=f'/室内/k/gyp_out/{RID}';os.makedirs(O,exist_ok=True);[os.remove(O+'/'+f) for f in os.listdir(O)];done=set()
    for k,o in own:
        if k in done:continue
        done.add(k);me=o.data;s=bpy.data.scenes.new('x');q=bpy.data.objects.new(k,me);s.collection.objects.link(q);bpy.context.window.scene=s;q.select_set(True);s.view_layers[0].objects.active=q;me.color_attributes.active_color=me.color_attributes['Col'];me.color_attributes.render_color_index=0
        bpy.ops.export_scene.gltf(filepath=f'{O}/{k}.glb',export_format='GLB',use_selection=True,export_yup=True,export_image_format='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_animations=False)
    print('做好',RID,sorted(done),round(time.time()-t0))
if __name__=='__main__':run()
