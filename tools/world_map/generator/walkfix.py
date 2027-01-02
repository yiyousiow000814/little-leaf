# walkfix.py : streets, crossings and front doors get heights that can be walked.  Reads the exported files, writes only changes.
import json,sys,collections,numpy as np,shapely as sh,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from shapely.geometry import shape
W=sys.argv[1] if len(sys.argv)>1 else '/tmp/wd/';OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/fix/'
RD=json.load(open(W+'道路高度.json'));R=RD['道路'];HB=json.load(open(W+'房子高度.json'));hd={q[0]:q[1] for q in HB['房子']};B=json.load(open(W+'房子.geojson'))['features']
LIM=dict(hw=.095,main=.12,street=.15,rural=.15,lane=.18,path=.45,alley=.2,track=.2,ped=.12,steps=.9,trail=.7,ramp=.14)
SKIP=[(5592,15660,6120,16110)]                       # 贝壳岛: built and walked in the 3D world, stays
L=[np.array(r['线形'],float) for r in R];S=[np.r_[0,np.cumsum(np.hypot(*np.diff(l[:,:2],axis=0).T))] for l in L];off=np.r_[0,np.cumsum([len(l) for l in L])];n=off[-1]
G=[sh.LineString(l[:,:2]) if len(l)>1 else sh.Point(l[0,:2]) for l in L];z0=np.concatenate([l[:,2] for l in L]);XY=np.concatenate([l[:,:2] for l in L])
air=np.zeros(n,bool)
for i,r in enumerate(R):
    for q in r['分段']:
        if q['位置']!='地面':air[off[i]:off[i+1]][(S[i]>=q['起']-1)&(S[i]<=q['止']+1)]=1
fix=air.copy()
for a,b,c,d in SKIP:fix|=(XY[:,0]>a)&(XY[:,0]<c)&(XY[:,1]>b)&(XY[:,1]<d)
X=json.load(open(W+'立体分层.json')).get('铁路和道路交叉',[])
for t in X:fix|=np.hypot(XY[:,0]-t['x'],XY[:,1]-t['y'])<14
def at(i,s):
    if len(S[i])<2:return [(off[i],1.)]
    k=min(len(S[i])-2,max(0,int(np.searchsorted(S[i],s)-1)));f=(s-S[i][k])/max(1e-6,S[i][k+1]-S[i][k]);return [(off[i]+k,1-f),(off[i]+k+1,f)]
def ground(i,s):return not any(q['起']-2<=s<=q['止']+2 and q['位置']!='地面' for q in R[i]['分段'])
# where two ways meet on the ground they have one height
J=[];T=sh.STRtree(G)
for i,j in zip(*T.query(G,predicate='dwithin',distance=2.5)):
    if i>=j or len(L[i])<2 or len(L[j])<2:continue
    I=G[i].intersection(G[j]);P=[p.centroid for p in sh.get_parts(I)] if not I.is_empty else [];seen=[]
    for l,m in((G[i],G[j]),(G[j],G[i])):P+=[sh.Point(l.coords[e]) for e in(0,-1) if m.distance(sh.Point(l.coords[e]))<2.5]
    for p in P:
        if any(p.distance(q)<8 for q in seen):continue
        seen.append(p);u,v=G[i].project(p),G[j].project(p)
        if ground(i,u) and ground(j,v):J.append((i,u,j,v,p.x,p.y))
# front doors and the street they open to
KEEP=[k for k in range(len(R)) if R[k]['种类'] not in('hw','ramp','steps') and len(L[k])>1];TK=sh.STRtree([G[k] for k in KEEP]);D=[]
for f in B:
    p=f['properties']
    if not p.get('door') or p['kind'] in('footbridge','canopy','pdeck','hut') or p['id'] not in hd:continue
    d=sh.Point(p['door']);best=None
    for k in TK.query(d,predicate='dwithin',distance=20):
        k=KEEP[k];s=G[k].project(d);g=G[k].distance(d)-R[k]['宽']/2-R[k]['人行道宽']
        if g<6 and ground(k,s) and (best is None or g<best[0]):best=(g,k,s)
    if best:D.append((p['id'],p.get('place') or '村外',best[1],best[2],best[0],p['door']))
val=lambda z,i,s:sum(z[a]*w for a,w in at(i,s))
I_,J_,V,h,w=[],[],[],[],[];ne=0
def eq(c,v,wt):
    global ne
    for a,b in c:I_.append(ne);J_.append(a);V.append(b)
    h.append(v);w.append(wt);ne+=1
bad=np.zeros(n)
for q in D:
    e=hd[q[0]]-.15-val(z0,q[2],q[3])
    if abs(e)>.6:
        eq(at(q[2],q[3]),hd[q[0]]-.15,.8)
        for a,_ in at(q[2],q[3]):bad[a]+=1
    else:eq(at(q[2],q[3]),val(z0,q[2],q[3]),1.5)         # a good door keeps its street
JM=[abs(val(z0,a,u)-val(z0,b,v)) for a,u,b,v,_,_ in J]
for (a,u,b,v,_,_) in J:eq(at(a,u)+[(k,-c) for k,c in at(b,v)],0,4000.)
stay=np.where(fix,1e5,np.where(bad>0,.15,.4))
for i in range(len(R)):
    for k in range(off[i]+1,off[i+1]-1):eq([(k-1,1),(k,-2),(k+1,1)],z0[k-1]-2*z0[k]+z0[k+1],3.)
A=sp.csr_matrix((V,(I_,J_)),shape=(ne,n));Q=sp.diags(w);K0=A.T@Q@A+sp.diags(stay);k0=A.T@Q@np.array(h)+stay*z0
ea,el,eg=[],[],[]
for i,r in enumerate(R):
    for k in range(len(L[i])-1):
        ds=max(1.,S[i][k+1]-S[i][k]);ea.append(off[i]+k);el.append(ds);eg.append(max(LIM.get(r['种类'],.2)*.97,abs(z0[off[i]+k+1]-z0[off[i]+k])/ds))
ea=np.array(ea);el=np.array(el);eg=np.array(eg);m=len(ea);E=sp.csr_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[range(m),range(m)],np.r_[ea+1,ea])),shape=(m,n));z=z0.copy();pen=np.zeros(m)
for it in range(26):
    dz=E@z;lim=eg*el;over=abs(dz)>lim*1.01;pen=np.where(over|(pen>0),np.minimum(6000,np.maximum(6,pen)*1.7),0);t=np.clip(dz,-lim,lim);z=spsolve((K0+E.T@sp.diags(pen)@E).tocsc(),k0+E.T@(pen*t))
z=np.where(abs(z-z0)<.05,z0,np.round(z,2));z=np.where(fix,z0,z)
JA=[abs(val(z,a,u)-val(z,b,v)) for a,u,b,v,_,_ in J]
print('路口',len(J),'差过0.3 米',sum(q>.3 for q in JM),'->',sum(q>.3 for q in JA),'差过1 米',sum(q>1 for q in JM),'->',sum(q>1 for q in JA),'路的点动了',int((abs(z-z0)>.05).sum()),'/',n,'>1 米',int((abs(z-z0)>1).sum()),'最多',round(abs(z-z0).max(),1))
# floors: a door more than 1.25 m off its street comes to the street; up to that, front steps do it; never below it
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
GH=np.asarray(Image.open(W+'高度图_16位.png'));fc={f['properties']['id']:shape(f['geometry']).centroid.coords[0] for f in B}
FAR=[];FL={};O=collections.Counter();N=collections.Counter()
for q in D:
    s=val(z,q[2],q[3])+.12;f=hd[q[0]];d=f-s
    if q[1]=='贝壳岛':continue
    O[q[1]]+=abs(f-.12-val(z0,q[2],q[3]))>1.25
    nf=s+.04 if d<-1.05 else s+.9 if d>1.25 else f       # six steps up or down at most, else the floor comes to the street
    x_,y_=fc[q[0]];gr=GH[int(y_//6),int(x_//6)]/50.-200     # a big move only where the house stood off the ground anyway; 2524 stands on the cliff over the road's end
    if abs(nf-f)>(8 if q[1]=='雾泉乡' else 5) and not(abs(nf-gr)<abs(f-gr) or q[0]==2524):FAR.append((q[0],q[1],q[5],round(f,1),round(s,1),R[q[2]]["名字"] or R[q[2]]["种类"],round(q[4],1)));continue
    if abs(nf-f)>.05:FL[q[0]]=(f,round(nf,2),q[1],q[5],q[4])
g=lambda z,fl:np.array([(fl.get(q[0],(0,hd[q[0]]))[1])-.12-val(z,q[2],q[3]) for q in D]);a0,a1=g(z0,{}),g(z,FL)
for t in(.3,.6,1.3):print('门和街差过',t,(abs(a0)>t).sum(),'->',(abs(a1)>t).sum())
print('门',len(D),'一楼动了',len(FL),'>0.5',sum(abs(a-b)>.5 for a,b,*_ in FL.values()),'>1.5',sum(abs(a-b)>1.5 for a,b,*_ in FL.values()),'最多',max(abs(a-b) for a,b,*_ in FL.values()));print(collections.Counter(v[2] for v in FL.values() if abs(v[0]-v[1])>.3).most_common(60))
import os,pickle;os.makedirs(OUT,exist_ok=True)
pickle.dump(dict(z=z,z0=z0,off=off,J=J,JM=JM,JA=JA,D=D,FL=FL,fix=fix),open(OUT+'fix.pkl','wb'))
rank=sorted(zip(JA,J),key=lambda t:-t[0])[:12]
for a,q in rank:print(round(a,1),[round(v) for v in q[4:]],R[q[0]]['名字'] or R[q[0]]['种类'],R[q[2]]['名字'] or R[q[2]]['种类'])
k=np.argsort(-abs(z-z0))[:400:40]
for a in k:i=int(np.searchsorted(off,a,'right')-1);print('动',XY[a],R[i]['名字'] or R[i]['种类'],z0[a],'->',z[a])
print('门前要另做台阶',len(FAR));[print(v) for v in FAR]
json.dump(FAR,open(OUT+'far.json','w'),ensure_ascii=False)
# ---- the 6 m height map: only cells under a street or a house that moved, and the bank round them
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
raw=np.asarray(Image.open(W+'高度图_16位.png'));H=raw/50.-200;wet=np.asarray(Image.open(W+'水面高度图_16位.png'))>0
pt=[];nm_=np.abs(z-z0)>.3
for i,r in enumerate(R):
    if len(L[i])<2 or not nm_[off[i]:off[i+1]].any():continue
    for s in np.arange(0,S[i][-1]+1,3.):
        c=at(i,s)
        if ground(i,s) and sum(nm_[a]*w for a,w in c)>.3:x,y=G[i].interpolate(s).coords[0];pt.append((x,y,val(z,i,s),r['宽']/2+r['人行道宽'],abs(val(z,i,s)-val(z0,i,s))))
fp={f['properties']['id']:shape(f['geometry']) for f in B};HT=sh.STRtree([g for g in fp.values()]);IDS=list(fp);new={};lock={}
def cells(g,b):
    x0,y0,x1,y1=g.buffer(b).bounds
    for r in range(int(y0//6),int(y1//6)+1):
        for c in range(int(x0//6),int(x1//6)+1):yield r,c,sh.Point(c*6+3,r*6+3)
from scipy.spatial import cKDTree
near={}
if pt:
    P=np.array(pt);t=cKDTree(P[:,:2])
    for x,y,v,wd,_ in pt:
        for r in range(int((y-20)//6),int((y+20)//6)+1):
            for c in range(int((x-20)//6),int((x+20)//6)+1):near[(r,c)]=1
K=np.array(list(near));d,k=t.query(np.column_stack([K[:,1]*6+3,K[:,0]*6+3]));val_=P[k,2];mv=P[k,4];e=np.maximum(0,d-P[k,3]-1)
for (r,c),v,q,mm in zip(K.tolist(),val_,e,mv):
    if q<14 and 0<=r<H.shape[0] and 0<=c<H.shape[1]:new[(r,c)]=float(H[r,c]+np.clip(np.clip(H[r,c],v-q*.6,v+q*.6)-H[r,c],-mm-1.5,mm+1.5)) if q>0 else float(v)
for i,(a,b,*_) in FL.items():
    g=fp[i]
    for r,c,p in cells(g,12):
        if not(0<=r<H.shape[0] and 0<=c<H.shape[1]):continue
        q=g.distance(p);o=new.get((r,c),H[r,c])
        if q<1.5:new[(r,c)]=b;lock[(r,c)]=1
        elif q<12 and (r,c) not in lock:new[(r,c)]=float(np.clip(o,b-(q-1.5)*.9,b+(q-1.5)*.9))
oth=[k for k in new if k not in lock];hit=HT.query([sh.Point(c*6+3,r*6+3) for r,c in oth],predicate='within')
for a,b in hit.T:
    if IDS[b] not in FL:new.pop(oth[a],None)          # a house that stays keeps its ground
rows=[];WALL=[]
for (r,c),v in sorted(new.items()):
    m=8. if 22600<c*6<23500 and 6600<r*6<7250 else 6.   # no deeper cut or fill than this: the rest needs a retaining wall
    if (r,c) not in lock and abs(v-H[r,c])>m:WALL.append((c*6+3,r*6+3,round(v-H[r,c],1)));v=float(H[r,c]+np.sign(v-H[r,c])*m)
    u=int(raw[r,c]);w_=int(round((v+200)*50))
    if wet[r,c] or H[r,c]<.3 or abs(u-w_)<3 or any(a<c*6+3<cc and b<r*6+3<dd for a,b,cc,dd in SKIP):continue
    rows.append((c*6+3,r*6+3,u,w_))
json.dump(WALL,open(OUT+'要挡土墙.json','w'));import csv
with open(OUT+'高度图_改动.csv','w',newline='') as f:w=csv.writer(f);w.writerow(['x','y','before16','after16']);w.writerows(rows)
dd=np.array([(b-a)/50 for _,_,a,b in rows]);o5=[(x,y,round((b-a)/50,1)) for x,y,a,b in rows if abs(b-a)>300];print('超过六米',len(o5),sorted(o5,key=lambda t:-abs(t[2]))[:14]);print('高度图改动格',len(rows),'>1 米',int((abs(dd)>1).sum()),'最多',abs(dd).max())
json.dump({'说明':'x、y、改前、改后。照 x、y 和改前的数字找到那一点，再换成改后。','点':[[*np.round(XY[a],1).tolist(),float(z0[a]),float(z[a])] for a in np.nonzero(abs(z-z0)>.045)[0]]},open(OUT+'道路高度_改动.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump({'列':['id','地方','改前','改后'],'房子':[[i,v[2],v[0],v[1]] for i,v in sorted(FL.items())]},open(OUT+'一楼_改动.json','w'),ensure_ascii=False,separators=(',',':'))
# new full files, to check with
import copy
for i,r in enumerate(R):
    for k,p in enumerate(r['线形']):p[2]=round(float(z[off[i]+k]),2)
    l=r['线形'];ds=np.maximum(1,np.diff(S[i]));r['最陡百分比']=round(float((abs(np.diff([p[2] for p in l]))/ds).max()*100)) if len(l)>1 else 0
json.dump(RD,open(OUT+'道路高度.json','w'),ensure_ascii=False,separators=(',',':'))
for q in HB['房子']:
    if q[0] in FL:q[5]=round(q[5]+FL[q[0]][1]-q[1],1);q[1]=FL[q[0]][1]
json.dump(HB,open(OUT+'房子高度.json','w'),ensure_ascii=False,separators=(',',':'))
o=raw.copy()
for x,y,a,b in rows:o[(y-3)//6,(x-3)//6]=b
Image.fromarray(o).save(OUT+'高度图_16位.png')
