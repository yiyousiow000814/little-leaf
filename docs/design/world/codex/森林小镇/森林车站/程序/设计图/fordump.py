# 设计图里的整片树林搬进 Godot：同一批树（同样的位置、大小、转向），再把镜头后面和两旁补满；山坡一直到 415 米
import pickle,random as _r
from scipy.ndimage import map_coordinates as mc
def hz(X,Y):return CUTZ(X,Y,mc(E['Gs'],[(Y+OY_)/6-.5-E['hy'],(X+OX_)/6-.5-E['hx']],order=1,mode='nearest'))
_s={q[7]:(q[3],q[6]) for q in anime.TREES if q[7] is not None};DSG=[tuple(q[:5]) for q in LOGT];OUT=[];BS={}
for q in LOGT:
    if q[3]:BS[q[4]]=_s[q[4]]
def put_(x,y,z,broad,i):
    if broad:r2=_r.Random(i);v_=3 if math.hypot(x-cx,y-cy)<14 and i in BS else r2.randrange(3);v_==3 and SP.append((i,BS[i]));OUT.append((1,v_,x,y,z-.1,1. if v_==3 else BS[i][0] if i in BS else r2.uniform(1.0,1.5),0. if v_==3 else r2.uniform(0,6.28),1.))
    else:r2=_r.Random(int(x*13+y*7));s0=S0.get((x,y),1.);q=r2.randrange(6);OUT.append((0,q,x,y,z-.1,s0*r2.uniform(.86,1.14),r2.uniform(0,6.28),r2.uniform(.94,1.12)))
S0={(q[0],q[1]):q[5] for q in LOGT if not q[3]};SP=[]
for x,y,z,b,i in DSG:put_(x,y,z,b,i)
nd=len(OUT);rr=_r.Random(11);cell={}
def near(X,Y,sp):
    a,b=int(X//5),int(Y//5);return any(abs(X-u)<sp and abs(Y-v)<sp and math.hypot(X-u,Y-v)<sp for i in(-1,0,1) for j in(-1,0,1) for u,v in cell.get((a+i,b+j),()))
for x,y,*_ in DSG:cell.setdefault((int(x//5),int(y//5)),[]).append((x,y))
a0=math.atan2(ty-cy,tx-cx)
for i in range(90000):
    X,Y=rr.uniform(-415,415),rr.uniform(-415,415);D=math.hypot(X,Y)
    if D>415:continue
    a=abs((math.atan2(Y-cy,X-cx)-a0+math.pi)%(2*math.pi)-math.pi);Dc=math.hypot(X-cx,Y-cy)
    if a<1.0 or Dc<32:continue          # 设计图看得到的地方不加
    x,z=Y,-X
    if not free(x,z,2.2) or rr.random()>(.9 if noise(X,Y)>-.35 else .35):continue
    sp=3.3 if D<130 else 4.6
    if near(X,Y,sp) or len(T.query(Point(X+OX_,Y+OY_).buffer(2.),predicate='intersects')):continue
    cell.setdefault((int(X//5),int(Y//5)),[]).append((X,Y));S0[(X,Y)]=rr.uniform(.78,1.12);put_(X,Y,H(X,Y),rr.random()<.13,i)
g=np.arange(-432,432.1,6.);XX,YY=np.meshgrid(g,g);W=hz(XX.ravel(),YY.ravel()).reshape(XX.shape)
TM={}
def grab(me):
    n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);no=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',no);li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);mi=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);ls=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_start',ls);lt=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_total',lt)
    return v.reshape(-1,3),no.reshape(-1,3),li,mi,ls,lt,[m.name if m else '' for m in me.materials]
for sd in range(6):
    for l in(0,1,2):TM[(0,sd,l)]=[grab(conif.conifer(sd,l))]
old=list(anime.TREES);anime.BL.clear()
for v in range(3+len(SP)):
    for l,D in enumerate((20,60,140)):
        anime.TREES[:]=[(0,0,0,1. if v<3 else SP[v-3][1][0],4.2,2.5,('lfg' if v%2 else 'lfh') if v<3 else SP[v-3][1][1],v*77+5 if v<3 else SP[v-3][0],'tkb',6,D)];b0=set(bpy.data.objects);anime._flush();bpy.context.view_layer.update();TM[(1,v,l)]=[grab(o.data)+(np.array(o.matrix_world),) for o in bpy.data.objects if o not in b0 and o.type=='MESH']
pickle.dump(dict(trees=OUT,nd=nd,g=g,W=W,TM=TM),open('/tmp/t/fo_wide.pkl','wb'));print(SP,'树林',nd,len(OUT),[sum(1 for o in OUT if o[0]==k) for k in(0,1)])
