# OLD=旧款的家具夹 python3 样品.py 出的夹    用户点头的六款：桥头村一带的圆抱椅、星川的长沙发和单人椅、小叶镇的卷扶手、旧城区的高背椅、枫林城的木架椅。只印：型号、面数、大小、坐高
import sys;from 软的 import *
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
T=lambda *a,**k:tex(cloth(*a,**k),OUT);W=lambda c:tex(wood(c),OUT)
dk=lambda h,f:'#%02x%02x%02x'%tuple(int(max(0,min(255,q*255*f+.5))) for q in rgb(h))
def out(n,parts,mats,seat):
    t,lo,hi=save(f'{OUT}/{n}.glb',n,parts,mats);q=outfar(n);print(f'{n}  {t} 面 远看 {q}  宽 {hi[0]-lo[0]:.2f} 深 {hi[1]-lo[1]:.2f} 高 {hi[2]:.2f}  前 {lo[1]:.2f} 后 {hi[1]:.2f}  坐高 {seat}')
def far(src,dst,want):
    "远看版：布的大件减面，滚边、针脚、布钮不要"
    import bpy,bmesh
    L=load(src);P=[];M={}
    for i,(V,F,N,U,t,sz,c) in enumerate(L):
        mn=str(i);M[mn]=(os.path.relpath(t,OUT) if t else None,sz,None if t else '#%02x%02x%02x'%tuple(int(255*(q*12.92 if q<.0031308 else 1.055*q**(1/2.4)-.055)+.5) for q in c[:3]))
        if t is None: continue
        me=bpy.data.meshes.new('a');me.from_pydata(V.tolist(),[],F.tolist());l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',U[F.ravel()].ravel());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
        seen=set();kill=[];cn=0
        for v in bm.verts:
            if v.index in seen: continue
            st=[v];C=[];seen.add(v.index)
            while st:
                q=st.pop();C.append(q)
                for e in q.link_edges:
                    o=e.other_vert(q)
                    if o.index not in seen: seen.add(o.index);st.append(o)
            cn+=1;X=np.array([q.co for q in C]);d=np.sort(X.max(0)-X.min(0))
            if d[2]<.06 or d[1]<.02 or (d[2]<.13 and d[0]<.02): kill+=C
        bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(me);bm.free();P.append((mn,me,len(me.polygons),len(me.polygons)<=20*cn))
    tot=sum(p[2] for p in P if not p[3]) or 1
    for mn,me,n,box in P:
        if not n: continue
        o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);k=min(1,want/tot);q=o.modifiers.new('d','DECIMATE');q.ratio=k if n>60 and not box else 1;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();V=np.array([v.co for v in e.vertices]);F=[];VV=[];UU=[];uv=e.uv_layers[0].data
        for t in e.loop_triangles: F.append([len(VV)+k for k in range(3)]);VV+=[V[v] for v in t.vertices];UU+=[tuple(uv[l].uv) for l in t.loops]
        p=Part(VV,F,UU,mn,65);p._=1;bpy.data.objects.remove(o);yield p
    far.M=M
def outfar(n,want=260):
    P=list(far(f'{OUT}/{n}.glb',None,want));t,lo,hi=save(f'{OUT}/{n}_远.glb',n,P,far.M);return t
def mian():
    "桥头村一带：圆抱椅。收过桥费的石头村，安静稳重；矮而厚，扶手一路圆到靠背，像被抱住"
    top=lambda t:.585+(.865-.585)*float(ss(.60,.24,abs(t)))+.012*cos(t*9)*(abs(t)<.17);th=lambda t:.135+.02*float(ss(.6,.2,abs(t)))
    S=Shell(.78,.79,-.285,top,th,'布',z0=.125,p=3.0,nt=38,lean=.0,pad=.030,rc=.075)
    L=[S.part]
    L+=[p.at((0,-.055,.125)) for p in cushion(.56,.60,.165,'布',None,crown=.0,r=.06,bulge=.012,rings=(1,.5,0),n=3,e=3,wr=0)]   # 座底
    L+=[p.at((0,-.075,.285)) for p in cushion(.535,.60,.105,'布','边',wallk=4,crown=.040,r=.085,bulge=.020,seed=2)]
    # 扶手前面一圈滚边
    for sg in(0,-1): R=S.R[sg];c=S.C[sg];q=R.copy();L.append(tube(np.vstack([q])+[0,-.012,0],.0055,'边',True,4,up=(0,1,0)))
    for x in(-1,1):
        L.append(leg((x*.285,-.27,.14),(x*.300,-.315,0),.030,.017,'木',8,[(0,1),(.55,.95),(.62,1.12),(.70,.92),(1,1)]));L.append(leg((x*.24,.27,.14),(x*.255,.315,0),.028,.017,'木',8))
    L+=patch(S.surf(1),-.90,-.70,.36,.78,'补',.003,'线')
    L+=[p.at((.045,.135,.565),rot('y',7),rot('x',-15)) for p in pillow(.37,.35,.19,'枕','枕边',seed=4)]
    return L,.40
def city_sofa():
    "星川：大城市的矮沙发。细木架、外倒的尖脚，扶手薄，两块坐垫两块靠垫都是鼓的"
    L=[];hw=.9
    L+=[p.at((0,-.005,.135)) for p in cushion(1.70,.76,.155,'布',None,crown=.0,r=.05,bulge=.010,rings=(1,.5,0),n=3,e=6,wr=0)]
    # 木架
    for y in(-.335,.315): L+=[p.at((0,y,.100)) for p in cushion(1.62,.035,.035,'木',None,crown=0,r=.008,bulge=0,rings=(1,0),n=1,e=1,wr=0,wallk=1)]
    for x in(-1,1):
        L+=[p.at((x*.76,-.01,.100)) for p in cushion(.035,.62,.035,'木',None,crown=0,r=.008,bulge=0,rings=(1,0),n=1,e=1,wr=0,wallk=1)]
        for y in(-1,1): L.append(leg((x*.76,y*.325-.01,.112),(x*.80,y*.365-.01,0),.021,.011,'木',8))
    # 扶手：一块竖着的软垫，前面圆，往外倒一点
    for x in(-1,1):
        y=np.linspace(-.345,.345,9);R=[];U=[];th=.115;z0,z1=.14,.585
        def prof(yy,k):
            P=[];r=th/2
            for f,b in((0,0),(.35,.7),(.7,1),(.93,.7)): P.append((-r-.014*b,z0+(z1-r-z0)*f))
            for q in(155,120,90,60,25): a=np.radians(q);P.append((r*1.1*cos(a),z1-r+r*.92*sin(a)))
            for f in(.9,.5,0): P.append((r+.012*sin(pi*f*.9),z0+(z1-r-z0)*f))
            P=np.array(P);o=P[:,0]+.030*((P[:,1]-z0)/.45)**1.3;return np.c_[x*(hw-.103+o),np.full(len(P),yy),P[:,1]-.010*k]
        rr=[prof(q,1-abs(q)/.345) for q in y];c=(x*(hw-.088),0)
        A=caps(rr[0],0,(0,-1,0),3,.060,z0+.03,z1-.055,(c[0],rr[0][0,1]))[::-1];B=caps(rr[-1],0,(0,1,0),2,.03,z0+.03,z1-.055,(c[0],rr[-1][0,1]));AR=A+rr+B;pl=arclen(rr[0]);yy=[q[:,1].mean() for q in AR]
        P=Part(*grid(AR,[np.c_[np.full(len(pl),q),pl] for q in yy]),'布',70);V,F=P.V,P.F
        if np.einsum('ij,ij->i',V[F[:,0]]-V.mean(0),np.cross(V[F[:,1]]-V.mean(0),V[F[:,2]]-V.mean(0))).sum()<0:P.F=F[:,::-1]
        L.append(clean(P));L.append(tube(rr[0]+[0,-.010,0],.005,'边',True,4,up=(0,1,0)))
    # 后背外壳
    def lean(V): V=V.copy();V[:,1]+=.070*np.clip((V[:,2]-.14)/.6,0,1.1);return V
    for p in cushion(1.60,.115,.560,'布','边',crown=.016,r=.045,bulge=.006,rings=(1,.8,.4,0),n=3,e=5,wr=0,bottom=False,pr=.005): L.append(p.at((0,.285,.14)).bend(lean))
    for x in(-1,1):
        L+=[p.at((x*.378,-.070,.288)) for p in cushion(.750,.655,.125,'垫','边',wallk=4,crown=.036,r=.065,bulge=.020,seed=3+x)]
        # 靠垫：立着的垫子，下面厚上面薄，顶上鼓
        q=cushion(.735,.345,.145,'垫','边',crown=.055,r=.085,bulge=.020,seed=8+x)
        def slouch(V): V=V.copy();V[:,2]*=1-.14*np.clip(V[:,1]/.17,-1,1);return V
        L+=[p.bend(slouch).at((x*.376,.300,.592),rot('x',90-9)) for p in q]
    L+=[p.at((-.50,.035,.610),rot('y',-8),rot('x',-22)) for p in pillow(.38,.38,.20,'枕','枕边',seed=5)]
    L+=[p.at((.53,.030,.590),rot('y',4),rot('x',-22),rot('z',-10)) for p in pillow(.34,.34,.17,'枕二',None,seed=6,round_=True,button='枕二边')]
    return L,.44
def city_one():
    "星川：单人的贝壳椅。一格一格竖着的软条围成一圈，坐进去像在壳里；脚跟长沙发一样"
    top=lambda t:.60+.175*float(ss(.80,.18,abs(t)));th=lambda t:.115+.02*float(ss(.7,.2,abs(t)))
    S=Shell(.845,.84,-.270,top,th,'布',z0=.135,p=2.5,nt=56,lean=.0,pad=.030,chan=14,chd=.022,rc=.065);L=[S.part]
    L+=[p.at((0,-.045,.13)) for p in cushion(.64,.66,.16,'布',None,crown=.0,r=.16,bulge=.012,rings=(1,.5,0),n=5,e=2,wr=0)]
    L+=[p.at((0,-.055,.288)) for p in cushion(.590,.650,.125,'垫','边',wallk=4,crown=.040,r=.190,bulge=.024,seed=2,n=7,e=3)]
    for x in(-1,1):
        for y in(-1,1): L.append(leg((x*.25,y*.24,.145),(x*.325,y*.315,0),.022,.011,'木',8))
    L+=[p.at((-.04,.175,.590),rot('y',-6),rot('x',-17)) for p in pillow(.42,.28,.18,'枕','枕边',seed=7)]
    return L,.44
def roll(m,pipe,wood_btn,x0=.245,zr=.535,r=.085,y0=-.330,y1=.335,z0=.13,cx=.312):
    "卷扶手：一条竖边往上卷出去成一个圆筒；前面一片布包住，滚边绕一圈，圆心一颗布钮"
    P=[(x0,z0),(x0-.010,z0+.16),(x0-.004,zr-.11)];
    for a in(205,180,155,130,105,80,55,30,5,-20,-45,-65): q=np.radians(a);P.append((cx+r*cos(q),zr+r*sin(q)))
    P+=[(cx+.030,zr-.115),(cx+.040,zr-.25),(cx+.042,z0)];P=np.array(P);n=len(P);K=np.array([(cx,zr) if 3<=i<=14 else (x0+.055,np.clip(z,z0+.05,zr-.12)) for i,(x,z) in enumerate(P)]);ys=np.linspace(y0,y1,6);R=[];U=[];pl=arclen(P)
    for i in range(4,0,-1): a=pi/2*i/4;Q=K+(P-K)*(1-i/4 if i<4 else 0);d=.020*sin(a);R.append(np.c_[Q[:,0],np.full(n,y0-d),Q[:,1]]);U.append(np.c_[pl,np.full(n+1,-.02*i)])
    for y in ys: w=.004*np.sin(y*31)*np.sin(np.arange(n)*1.1);R.append(np.c_[P[:,0],np.full(n,y),P[:,1]+w]);U.append(np.c_[np.full(n+1,y),pl])
    for i in(1,4): Q=K+(P-K)*(1-i/4);R.append(np.c_[Q[:,0],np.full(n,y1+.01),Q[:,1]]);U.append(np.c_[pl,np.full(n+1,y1+.02*i)])
    A=Part(*grid(R,U),m,62);V,F=A.V,A.F;c=np.array([x0+.05,0,.33])
    if np.einsum('ij,ij->i',V[F[:,0]]-c,np.cross(V[F[:,1]]-c,V[F[:,2]]-c)).sum()<0:A.F=F[:,::-1]
    return [clean(A),tube(np.c_[P[:,0],np.full(n,y0-.003),P[:,1]],.0055,pipe,True,4,up=(0,1,0)),knob((cx,y0-.016,zr),.015,wood_btn)]
def mirror(ps):
    import copy
    q=copy.deepcopy(ps)
    for p in q: p.V[:,0]*=-1;p.F=p.F[:,::-1]
    return q
def leaf():
    "小叶镇：卷扶手的老样子沙发椅，普通、舒服。靠背顶上一道弯，两颗布钮；前脚边被猫抓过，补了一块"
    a=roll('布','边','边');L=a+mirror(a)
    L+=[p.at((0,-.045,.13)) for p in cushion(.52,.56,.180,'布',None,crown=0,r=.03,bulge=.014,rings=(1,0),n=2,e=3,wr=0)]
    L+=[p.at((0,-.065,.302)) for p in cushion(.500,.615,.135,'布二','边',wallk=4,crown=.045,r=.075,bulge=.024,seed=2)]
    arch=lambda V:np.c_[V[:,0]*(1+.10*ss(.35,.80,V[:,2])),V[:,1]+.050*np.clip((V[:,2]-.3)/.5,0,1.2),V[:,2]+.060*(1-(V[:,0]/.30)**2)*ss(.3,.8,V[:,2])]
    # 靠背：外面一只厚垫子，里面一片鼓的面
    L+=[p.bend(lambda V:np.c_[V[:,0],-V[:,2],V[:,1]]).at((0,.340,.455)).bend(arch) for p in cushion(.62,.665,.155,'布','边',crown=.016,r=.105,bulge=.016,rings=(1,.93,0),seed=4,n=6,e=5,wr=0)]
    L+=[p.at((0,.190,.585)).bend(arch) for p in panel(.575,.37,'布',.050,[(-.115,.035),(.115,.035)],'边',nx=6,ny=7)]
    for x in(-1,1):
        L.append(leg((x*.300,-.285,.14),(x*.302,-.290,0),.027,.015,'木',10,[(0,.8),(.14,.8),(.2,1.15),(.42,1.35),(.60,1.0),(.70,.85),(.76,1.15),(.84,1.1),(1,1)]));L.append(leg((x*.27,.27,.14),(x*.29,.325,0),.024,.015,'木',8))
    def s(u,v): return np.array([.3475+.0055*sin(pi*v)+.006*(v<.3),-.02+.28*(-u),.13+.26*v]),np.array([1.,0,0])
    L+=patch(lambda u,v:(np.array([np.interp(.13+.30*v,[.13,.285,.42],[.354,.352,.342]),-.31+.28*u,.13+.30*v]),np.array([1.,0,0])),.10,.46,.10,.55,'补',.003,'线')
    L+=[p.at((-.02,.060,.600),rot('y',-7),rot('x',-16)) for p in pillow(.34,.32,.19,'枕','枕边',seed=9)]
    return L,.40
def old():
    "旧城区：一代人加一层。高背的翼椅是上一代的，坐垫后来换过布，扶手上又加了一层垫布"
    top=lambda t:.560+.345*float(ss(.66,.50,abs(t)))+.030*float(ss(.34,.0,abs(t)));th=lambda t:.105+.015*float(ss(.5,.2,abs(t)))
    S=Shell(.775,.79,-.290,top,th,'布',z0=.15,p=5.5,nt=34,lean=.0,pad=.012,rc=.060);L=[S.part]
    for sg in(0,-1): L.append(tube(S.R[sg]+[0,-.010,0],.0055,'边',True,4,up=(0,1,0)))
    R=np.array(S.R);L.append(tube(R[:,10],.0055,'边',False,5))
    L+=[p.at((0,-.045,.150)) for p in cushion(.58,.58,.128,'布',None,crown=0,r=.04,bulge=.012,rings=(1,0),n=3,e=3,wr=0)]
    L+=[p.at((0,-.065,.270)) for p in cushion(.545,.620,.100,'坐垫布','坐垫边',wallk=4,crown=.042,r=.075,bulge=.022,seed=2)]
    L+=[p.at((0,.235,.645),rot('x',-7)) for p in panel(.560,.500,'布',.065,[(-.135,.125),(0,.125),(.135,.125),(-.0675,.005),(.0675,.005)],'边',nx=6,ny=6)]
    # 扶手上的垫布：搭在上面，两边垂下来，里外各压一道边
    for x in(-1,1):
        P=[];
        for a in np.linspace(0,1,11):
            if a<.28: q=(-.0665-.010*(1-a/.28),.505+.0*a+(a/.28)*.0)
            b=np.radians(180-180*np.clip((a-.25)/.5,0,1));o=.064*cos(b);z=.508+.060*sin(b)
            if a<.25: z=.508-.075*(1-a/.25);o=-.070
            if a>.75: z=.508-.095*(a-.75)/.25;o=.066
            P.append((o,z))
        P=np.array(P);ys=np.linspace(-.285,-.02,6);R=[[(x*(.335+o),y,z+.003*sin(y*40+k)) for k,(o,z) in enumerate(P)] for y in ys];pl=arclen(P,False);U=[[(q,y) for q in pl] for y in ys];A=clean(Part(*grid(R,U,False),'搭布',70));L.append(fixout(A,np.array([x*.335,-.15,.45])))
        for e in(0,-1): L.append(tube(np.array(R[e])*[1,1,1],.0045,'搭边',False,4,up=(0,1,0)))
        for e in(0,-1): L.append(tube(np.array([r[e] for r in R]),.0045,'搭边',False,4))
    for x in(-1,1):
        L.append(leg((x*.300,-.270,.16),(x*.315,-.300,0),.034,.016,'木',10,[(0,1),(.25,1.15),(.45,.95),(.75,.62),(.88,.75),(1,1.5)]));L.append(leg((x*.27,.28,.16),(x*.30,.345,0),.026,.016,'木',8))
    L+=[p.at((.02,.060,.530),rot('y',5),rot('x',-14)) for p in pillow(.40,.27,.17,'枕','枕边',seed=12)]
    return L,.40
def maple(src):
    "枫林城：织布的城。木架照原来，坐垫换成鼓的手织垫，两边有织带；靠背挂一块薄垫"
    K=[];M={};seat=None
    for i,(V,F,N,U,t,sz,c) in enumerate(load(src)):
        lo,hi=V.min(0),V.max(0);im=t
        if hi[0]-lo[0]>.5 and hi[2]-lo[2]<.2 and len(F)<=12 and seat is None and hi[2]-lo[2]>.06 and is_cloth(im): seat=(lo,hi);continue
        mn='原%d'%i;p=Part(V,F,U,mn);p.N=N;K.append(p);M[mn]=(raw(im) if t is not None else None,sz,None if t is not None else '#%02x%02x%02x'%tuple(int(255*(q*12.92 if q<.0031308 else 1.055*q**(1/2.4)-.055)) for q in c[:3]))
    return K,M,seat
def is_cloth(im):
    from PIL import Image
    A=np.asarray(Image.open(io.BytesIO(im) if isinstance(im,bytes) else im).convert('RGB')).astype(float);return A.std(0).max()<1.5
def raw(im):
    from PIL import Image
    return tex(np.asarray(Image.open(io.BytesIO(im) if isinstance(im,bytes) else im).convert('RGB'))/255.,OUT)
SRC=os.environ.get('OLD','.').rstrip('/')+'/'   # 旧款的家具夹
SETS={
 '扶手椅@眠':(mian,{'A':('#e6d5b6','#8a5f3c','#c79a4b','#f0e3c4','#6f8f86'),'B':('#694a5a','#8a5f3c','#d9a84c','#f2e2b8','#7f9a86'),'C':('#40618a','#8a5f3c','#d9a84c','#f2e2b8','#c9684c')}),
}
def go():
    for v,(c,w,a,b,p) in SETS['扶手椅@眠'][1].items():
        L,s=mian();pat={'A':('条',a,b),'B':('格',a,b),'C':('条',a,b)}[v];out(f'扶手椅_{v}@眠',L,dict(布=(T(c),.30,None),边=(None,1,dk(c,.80)),木=(W(w),.35,None),枕=(tex(cloth(pat[1],pat[0],pat[2]),OUT),.36,None),枕边=(None,1,dk(a,.85)),补=(T(p,'格',dk(p,1.18)),.05,None),线=(None,1,'#f3e6c8')),s)
    for v,(c,w,a,b,d) in {'A':('#5e7e85','#b98a58','#7a5c8c','#a58ab4','#e0b040'),'B':('#cb8f60','#8a6142','#efe2c2','#d9b06a','#df7448'),'C':('#7f8c61','#cdb088','#e0b04a','#f2e6c6','#c8513a')}.items():
        m=dict(布=(T(c,'人字'),.24,None),垫=(T(dk(c,1.05),'人字'),.24,None),边=(None,1,dk(c,.80)),木=(W(w),.35,None),枕=(tex(cloth(a,'叶' if v=='A' else '宽条' if v=='B' else '点',b),OUT),.40,None),枕边=(None,1,dk(b,.9)),枕二=(T(d,'绒'),.3,None),枕二边=(None,1,dk(d,.8)))
        L,s=city_sofa();out(f'沙发_{v}@城',L,m,s)
    for v,(c,w,a,b) in {'A':('#c96f4f','#b98a58','#7a5c8c','#a58ab4'),'B':('#4e718c','#8a6142','#efe2c2','#d9b06a'),'C':('#d8b46a','#cdb088','#dfae3c','#f2e6c6')}.items():
        m=dict(布=(T(c,'绒'),.30,None),垫=(T(dk(c,1.06),'人字'),.24,None),边=(None,1,dk(c,.80)),木=(W(w),.35,None),枕=(tex(cloth(a,'叶' if v=='A' else '条' if v=='B' else '点',b),OUT),.36,None),枕边=(None,1,dk(b,.9)))
        L,s=city_one();out(f'单人沙发_{v}@城',L,m,s)
    for v,(c,w,a,b,p) in {'A':('#6e9979','#c9a066','#de9f92','#f3e3d0','#4f6f9a'),'B':('#dea393','#c9a066','#f0e6d2','#6e9979','#d9a84c')}.items():
        m=dict(布=(T(c,'绒'),.30,None),布二=(T(dk(c,1.05)),.30,None),边=(None,1,dk(c,.78)),木=(W(w),.35,None),枕=(tex(cloth(b,'格' if v=='A' else '叶',a),OUT),.32,None),枕边=(None,1,dk(a,.9)),补=(T(p,'格',dk(p,1.18)),.05,None),线=(None,1,'#f3e6c8'))
        L,s=leaf();out(f'扶手椅_{v}@叶',L,m,s)
    for v,(c,w,a,b,d) in {'A':('#7a5a78','#5d4030','#d9b06a','#f0e2c0','#efe4cc'),'B':('#b36943','#5d4030','#8d9a7c','#f0e2c0','#efe4cc'),'C':('#8a3b33','#5d4030','#7f95a8','#f0e2c0','#efe4cc')}.items():
        m=dict(布=(T(c,'绒'),.30,None),边=(None,1,dk(c,.76)),坐垫布=(T(a,'人字'),.24,None),坐垫边=(None,1,dk(a,.78)),搭布=(T(d),.26,None),搭边=(None,1,dk(a,.9)),木=(W(w),.35,None),枕=(tex(cloth(b,'条','#d9b06a'),OUT),.40,None),枕边=(None,1,dk('#d9b06a',.85)))
        L,s=old();out(f'扶手椅_{v}',L,m,s)
    for v,(c,a,b) in {'A':('#bd6847','#f0dcb4','#7d3a30'),'B':('#9e896e','#f3e6c8','#5f7a86'),'C':('#a64942','#f0dcb4','#5d2c2c')}.items():
        K,M,(lo,hi)=maple(SRC+f'矮靠椅_{v}@枫.glb');w,d,h=hi-lo;L=K+[p.at((0,(lo[1]+hi[1])/2,lo[2])) for p in cushion(w-.012,d-.006,h-.018,'垫','边',wallk=4,crown=.040,r=.06,bulge=.012,seed=3)]
        L+=[p.bend(lambda V:np.c_[V[:,0],-V[:,2],V[:,1]]).at((0,.287,.605),rot('x',-4)) for p in cushion(w-.09,.330,.055,'靠','边',crown=.032,r=.055,bulge=.010,seed=6)]
        for x in(-.19,.19): L.append(tube([(x,.255,.745),(x,.262,.790),(x,.280,.799),(x,.342,.799),(x,.350,.782),(x,.350,.700)],.0075,'边',False,4,up=(1,0,0)))
        L+=[p.at((0,.3125,.385)) for p in cushion(.64,.034,.040,'原0',None,crown=0,r=.004,bulge=0,rings=(1,0),n=1,e=1,wr=0,wallk=1)]   # 原来靠背的竖条下面是悬空的，补一条横木接住
        M.update(垫=(tex(cloth(c,'织带',a,b),OUT),w,None),靠=(tex(cloth(c,'织带',a,b),OUT),w-.10,None),边=(None,1,dk(c,.76)));print('   垫',lo.round(3),hi.round(3));out(f'矮靠椅_{v}@枫',L,M,round(float(hi[2]),2))
if __name__=='__main__': go()
