from shapely.prepared import prep
from shapely.ops import unary_union
# final ground: water level that only ever falls, roads and tracks laid into the ground, level sites, sea floor; then every height is checked.  world.pkl -> terr.pkl + problems.json
from wl import *
import os,time,collections;t0=time.time()
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from PIL import ImageDraw
from skimage.measure import label as _lab
W=pickle.load(open('/tmp/h/world.pkl','rb'));roads,rails,blds,areas,pts_,lines,pois,labels=[W[k] for k in('roads','rails','blds','areas','pts','lines','pois','labels')]
LV=json.load(open('/tmp/h/levels.json'));N_,M_=H.shape;C=6.;H0=H.astype(np.float32);sea=~((SD<0));PROB=[];FIX=collections.Counter()
def ij(x,y): return min(N_-1,max(0,int(y/C))),min(M_-1,max(0,int(x/C)))
def samp(A,P): P=np.atleast_2d(P);return ndi.map_coordinates(A,[P[:,1]/C-.5,P[:,0]/C-.5],order=1,mode='nearest')
def rast(gs,val=None):
    im=Image.new('I' if val else 'L',(M_,N_),0);d=ImageDraw.Draw(im)
    for n,g in enumerate(gs):
        for u in getattr(g,'geoms',[g]):
            if u.geom_type!='Polygon': continue
            f=n+1 if val else 1;d.polygon([(x/C-.5,y/C-.5) for x,y in u.exterior.coords],fill=f)
            for h in u.interiors: d.polygon([(x/C-.5,y/C-.5) for x,y in h.coords],fill=0)
    return np.asarray(im)
from PIL import Image
def prob(kind,x,y,txt,lv=1): PROB.append(dict(k=kind,x=round(float(x)),y=round(float(y)),t=txt,lv=lv))
def pstep(l,d=12.): n=max(1,int(round(l.length/d)));s=np.linspace(0,l.length,n+1);return s,np.array([l.interpolate(v).coords[0] for v in s])
from coastfix import coastfix,shoreramp
H0=shoreramp(H0,SD,blds,areas,roads,rails,rast);H=H0.copy()
# steep towns stand on ground that has been eased: lumps go, the hill stays
_dn=np.zeros(H0.shape,np.float32)
for b in blds: q=b['g'].centroid;_dn[ij(q.x,q.y)]+=1
_dn=np.clip(ndi.gaussian_filter(_dn,7)*60,0,1);_nr=np.zeros(H0.shape,bool)
for r in W['rails']:
    if r['n']:
        for q in np.arange(0,r['l'].length,5): p=r['l'].interpolate(q);_nr[ij(p.x,p.y)]=1
_far=np.clip((ndi.distance_transform_edt(~(_nr|(rast([g for g in RIVS for g in getattr(g,'geoms',[g])]+list(getattr(LAKES,'geoms',[LAKES])))>0)|sea))*C-15)/60,0,1)
_sl=ndi.gaussian_filter(np.hypot(*np.gradient(H0,C)),5);_w=_dn*_far*np.clip((_sl-.08)/.1,0,1);_g=ndi.gaussian_filter(H0,11);H0=(H0*(1-_w)+_g*_w).astype(np.float32);print('eased ground',int((_w>.5).sum()))
exec(open('/tmp/h/basins.py').read())
_CY=pickle.load(open('/tmp/h/cany.pkl','rb'));_cy=np.ix_(_CY['gy'],_CY['gx']);H0[_cy]=np.where(_CY['m'],_CY['z'],H0[_cy])        # 红岩峡谷 (canyon.py)
from dunes import dunes;H0,_DM=dunes(H0)                                      # 大沙丘 (dunes.py)
G=H0.copy()
# ---------------------------------------------------------------- lakes and rivers
lk=[g for g in getattr(LAKES,'geoms',[LAKES]) if g.geom_type=='Polygon'];LR=rast(lk,1);lev=np.zeros(len(lk)+1)
for n in range(1,len(lk)+1):
    m=LR==n
    if not m.any(): p=lk[n-1].representative_point();m[ij(p.x,p.y)]=1
    ys,xs=np.nonzero(m);a,b,c,d=max(0,ys.min()-4),ys.max()+5,max(0,xs.min()-4),xs.max()+5;w=m[a:b,c:d];r=ndi.binary_dilation(w,iterations=2)&~w;q=H0[a:b,c:d][r];lev[n]=np.percentile(q,12)-.4 if len(q) else H0[a:b,c:d].min();raw=H0[a:b,c:d][w]
    if raw.max()-raw.min()>1: FIX['湖面不平']+=1
RL=[]
for c in W['rivers']:
    l=LineString([tuple(map(float,q)) for q in c]);s,P=pstep(l)
    if samp(ndi.uniform_filter(H0,5),P[:1])[0]<samp(ndi.uniform_filter(H0,5),P[-1:])[0]-3: l=LineString(list(l.coords)[::-1]);s,P=pstep(l)
    RL.append(dict(l=l,s=s,P=P))
mn=ndi.minimum_filter(H0,5)
for r in RL: r['g']=samp(mn,r['P']);r['z']=None;e=Point(r['P'][-1]);r['end']='sea' if sea[ij(e.x,e.y)] or min(g.exterior.distance(e) for g in getattr(LAND,'geoms',[LAND]))<60 else None
up=0
for it in range(4):
    for i,r in enumerate(RL):
        g=r['g'].copy();li=np.array([LR[ij(*p)] for p in r['P']])
        if it==0: up+=int((np.diff(ndi.uniform_filter1d(g,5))>.25).sum())
        end=-9.
        if r['end']=='sea': end=0.
        else:
            e=Point(r['P'][-1])
            for j,q in enumerate(RL):
                if j!=i and q['z'] is not None and q['l'].distance(e)<70: end=max(end,float(np.interp(q['l'].project(e),q['s'],q['z'])))
        g=np.where(li>0,lev[li],g-.3);z=np.minimum.accumulate(g)
        for n in set(li[li>0]):
            k=np.nonzero(li==n)[0];lev[n]=min(lev[n],z[k[0]]);z[k]=np.minimum(z[k],lev[n])
        z=np.minimum.accumulate(z);z=np.maximum(z,end)
        # spread steps out so that a fall of some metres is a rapid, not a wall, unless it is a named fall
        y=ndi.gaussian_filter1d(z,2.5,mode='nearest');y=np.minimum.accumulate(np.where(li>0,z,y));r['z']=np.maximum(y,end)
        if r['end']=='sea': k=np.array([sea[ij(*p)] for p in r['P']]);r['z']=np.where(k,0,r['z'])
FIX['河水往高处流']=up
for i,r in enumerate(RL):
    d=r['g']-r['z'];j=int(d.argmax());print('river',i,round(r['l'].length),'from',round(float(r['g'][0])),'end',r['end'],round(float(r['z'][-1]),1),'deepest',round(float(d[j]),1),r['P'][j].round())
WL=np.full(H0.shape,np.nan,np.float32);RV=rast([g for r in RIVS for g in getattr(r,'geoms',[r])])>0
sd_=np.zeros(H0.shape,bool);zz=np.zeros(H0.shape,np.float32)
for r in RL:
    n=max(2,int(r['l'].length/4))
    for q in np.linspace(0,r['l'].length,n): p=r['l'].interpolate(q);a=ij(p.x,p.y);z=float(np.interp(q,r['s'],r['z']));zz[a]=z if not sd_[a] else min(z,zz[a]);sd_[a]=1
dd,ix=ndi.distance_transform_edt(~sd_,return_indices=True);near=zz[tuple(ix)];WL[RV]=near[RV]
far=RV&(dd*C>130)                              # arms of water with no middle line of their own
for n in range(1,len(lk)+1): WL[LR==n]=lev[n]
WL[sea]=0
wet=np.isfinite(WL)&~sea;d_in=ndi.distance_transform_edt(wet)*C;dep=np.where(LR>0,np.minimum(8,.6+d_in*.09),np.minimum(3.2,.5+d_in*.11))
dw,iw=ndi.distance_transform_edt(~wet,return_indices=True);dw*=C;wn=WL[tuple(iw)]
def banks(G):
    k=(dw>0)&(dw<140);G[k]=np.minimum(G[k],wn[k]+.5+np.minimum(dw[k],16)*.5+np.maximum(0,dw[k]-16)*1.7);k=(dw>0)&(dw<30);G[k]=np.maximum(G[k],wn[k]+.5-np.maximum(0,dw[k]-9)*.35);G[wet]=WL[wet]-dep[wet];return G
cut=np.where((dw>0)&(dw<140),G-(wn+.5+np.minimum(dw,16)*.5+np.maximum(0,dw-16)*1.7),0);FIX['河岸削坡格数']=int((cut>1).sum());print('deepest river cutting',round(float(cut.max()),1),'at',[v*6 for v in np.unravel_index(cut.argmax(),cut.shape)][::-1]);G=banks(G);G[sea&~wet]=0
print('water',round(time.time()-t0),'lakes',len(lk),'uphill steps before',up)
# ---------------------------------------------------------------- roads: one height for each 12 m, junctions shared
LIM=dict(hw=.095,main=.11,street=.15,rural=.15,lane=.18,path=.4,alley=.2,track=.2,ped=.12,steps=.9,trail=.7)
Gs=ndi.gaussian_filter(np.where(sea,0,G),.8);RS=[];off_=0
for i,r in enumerate(roads):
    if r['c']=='ghost' or r['l'].length<2: RS.append(None);continue
    s,P=pstep(r['l'],10.);g=samp(Gs,P);b=np.zeros(len(s),int);T=[('br',1),('tn',2),('ov',1)]
    for k,v in T:
        for u in r.get(k) or []:
            if u.length<1: continue
            q=u.buffer(3.,cap_style=2);b[[j for j in range(len(P)) if q.contains(Point(P[j]))]]=v
    b=np.where([sea[ij(*p)] for p in P],1,b);RS.append(dict(o=off_,s=s,P=P,g=g,b=b,L=LIM.get(r['c'],.2)*(1.3 if g.max()>190 and r['c']!='hw' else 1)));off_+=len(s)
n=off_;Pall=np.concatenate([r['P'] for r in RS if r]);own=np.concatenate([np.full(len(r['s']),i) for i,r in enumerate(RS) if r]);bb=np.concatenate([r['b'] for r in RS if r]);gg=np.concatenate([r['g'] for r in RS if r]);ww=np.where(bb==0,1.,0.)
ew=samp(np.where(np.isfinite(WL),WL,0),Pall)
lowb=np.where(bb==1,ew+2.8,-1e3)
for i,r in enumerate(RS):
    if not r: continue
    o=r['o'];sw=np.array([sea[ij(*p)] for p in r['P']])
    if sw.sum()>4:
        for j in np.nonzero(sw)[0]:
            v=8. if roads[i]['c'] in('hw','main') else 2.5
            for x,y,h_,m,_ in __import__('ast').literal_eval([l for l in open('/tmp/h/vert.py') if l.startswith('SHIPWAY')][0].split('=',1)[1].split('#')[0].strip()):
                if math.dist((x,y),r['P'][j])<700 and roads[i]['c'] in('hw','main') and sw.sum()>8: v=max(v,29.6-.065*max(0,abs(r['s'][j]-r['s'][int(np.argmin(np.hypot(r['P'][:,0]-x,r['P'][:,1]-y)))])-60))
            lowb[o+j]=max(lowb[o+j],v)
for i,r in enumerate(RS):                       # over a ridge that is too steep the highway goes through, not over
    if False:
        d=np.abs(r['s'][:,None]-r['s'][None]);lo=(r['g'][None]+.082*d).min(1);hi=(r['g'][None]-.082*d).max(1);gg[r['o']:r['o']+len(r['s'])]=lo*.8+hi*.2
I=[];J=[];V=[];rh=[];wt=[];ne=0
def eq(c,v,w):
    global ne
    for j,a in c: I.append(ne);J.append(j);V.append(a)
    rh.append(v);wt.append(w);ne+=1
tr=STRtree([r['l'] for r in roads])
for i,r in enumerate(RS):
    if not r: continue
    for j in(0,len(r['s'])-1):
        p=Point(r['P'][j])
        for q in tr.query(p.buffer(5)):
            if q==i or RS[q] is None: continue
            d=roads[q]['l'].distance(p)
            if d<5: u=roads[q]['l'].project(p);t=RS[q]['s'];k=min(len(t)-2,max(0,int(np.searchsorted(t,u)-1)));f=(u-t[k])/(t[k+1]-t[k]);eq([(r['o']+j,1),(RS[q]['o']+k,f-1),(RS[q]['o']+k+1,-f)],0,3000.)
PT=STRtree([Point(p) for p in Pall])
for t in LV['铁路和道路交叉']:
    if t['方式']=='铁路隧道在下': continue
    for k in PT.query(Point(t['x'],t['y']).buffer(9)): eq([(k,1)],t['路面高'],400. if t['方式'].startswith('平交') else 60.)
E0=ne;ed=[]
for r in RS:
    if r:
        o=r['o'];ds=np.diff(r['s'])
        for j in range(len(ds)): ed.append((o+j,o+j+1,ds[j],r['L']))
        for j in range(1,len(ds)): eq([(o+j-1,1),(o+j,-2),(o+j+1,1)],0,6.)
ed=np.array(ed);ea,eb_,el,eg=ed[:,0].astype(int),ed[:,1].astype(int),ed[:,2],ed[:,3]
A=sp.csr_matrix((V,(I,J)),shape=(ne,n));B=np.array(rh);Q=np.array(wt);D=sp.csr_matrix((np.r_[np.ones(len(ea)),-np.ones(len(ea))],(np.r_[range(len(ea)),range(len(ea))],np.r_[eb_,ea])),shape=(len(ea),n));pen=np.zeros(len(ea));lam=np.zeros(n);z=gg.copy();AQ=A.T@sp.diags(Q);K0=AQ@A;cap=np.array([{'trail':3.,'path':3.5,'steps':3.,'lane':16.,'hw':1e9,'main':40.}.get(roads[i]['c'],26.) for i in own]);k0=AQ@B;tgt=np.zeros(len(ea))
for it in range(34):
    dz=D@z;lim=eg*el*.96;over=np.abs(dz)>lim;pen=np.where(over|(pen>0),np.minimum(5000,np.maximum(8,pen)*1.6),0);tgt=np.clip(dz,-lim,lim)
    lam=np.where((z<lowb-.02)|(lam>0),200.,0);K=K0+sp.diags(ww+1e-3+lam)+D.T@sp.diags(pen)@D;z=spsolve(K.tocsc(),k0+ww*gg+1e-3*gg+lam*lowb+D.T@(pen*tgt))
    ww=np.where(bb==0,np.where(np.abs(z-gg)>cap,np.minimum(120,np.maximum(ww,2)*1.5),np.maximum(1.,ww*.93)),0.)
gr=np.abs(D@z)/el;print('roads',n,'too steep before',int((np.abs(D@gg)/el>eg*1.05)[(bb[ea]==0)].sum()),'after',int((gr>eg*1.12).sum()),'cut or fill over 5 m',int(((abs(z-gg)>5)&(bb==0)).sum()),'max',round(float(abs(z-gg)[bb==0].max()),1),round(time.time()-t0))
FIX['路太陡的路段（每段10米）']=int((np.abs(D@gg)/el>eg*1.05)[(bb[ea]==0)].sum())
_h=[(round(float(np.abs(z[r['o']:r['o']+len(r['s'])]-r['g'])[r['b']==0].max()),1),roads[i]['c'],roads[i]['n'],r['P'][int(np.argmax(np.where(r['b']==0,np.abs(z[r['o']:r['o']+len(r['s'])]-r['g']),0)))].round().tolist()) for i,r in enumerate(RS) if r and (r['b']==0).any()];print(sorted(_h,key=lambda t:-t[0])[:24])
RZ=[None if r is None else z[r['o']:r['o']+len(r['s'])] for r in RS]
# ---------------------------------------------------------------- a highway deep in a hill is a tunnel, high above a hollow a viaduct; elsewhere the ground is moved gently, never in a trench
from shapely.ops import substring as _ss
RTN={};RBR={};RSB={}
def _runs(m):
    e=np.flatnonzero(np.diff(np.r_[0,m.astype(int),0]));return list(zip(e[::2],e[1::2]))
for i,r in enumerate(RS):
    if not r or roads[i]['c'] not in('hw','main','rural'): continue
    d=RZ[i]-r['g'];s=r['s'];big=9. if roads[i]['c']=='hw' else 16.
    for sg,V in((-1,RTN),(1,RBR)):
        for a,b in _runs((sg*d>big*.55)&(r['b']==0)):
            if (sg*d[a:b]).max()>big and s[b-1]-s[a]>45: r['b'][a:b]=2 if sg<0 else 1;V.setdefault(i,[]).append(_ss(roads[i]['l'],s[a],s[b-1]))
for i,r in enumerate(RS):                       # every stretch over the sea is a bridge
    if r and roads[i]['c'] in('hw','main','rural','street'):
        has=roads[i].get('br') or [];m=np.array([bool(sea[ij(*p)]) and not any(u.distance(Point(p))<12 for u in has) for p in r['P']])
        for a,b in _runs(m):
            if r['s'][b-1]-r['s'][a]>40: RBR.setdefault(i,[]).append(_ss(roads[i]['l'],max(0,r['s'][a]-6),r['s'][b-1]+6));RSB.setdefault(i,set()).add(len(RBR[i])-1);print('sea bridge',roads[i]['n'],round(r['s'][b-1]-r['s'][a]))
print('road tunnels',sum(map(len,RTN.values())),round(sum(u.length for v in RTN.values() for u in v)),'viaducts',sum(map(len,RBR.values())),round(sum(u.length for v in RBR.values() for u in v)))
Dw=np.zeros(G.shape,np.float32);Ww=np.zeros(G.shape,np.float32)
def push(x,y,d,w):
    a=ij(x,y);Dw[a]+=d*w;Ww[a]+=w
for i,r in enumerate(RS):
    if not r or roads[i]['c'] in('trail','path','steps'): continue
    k=r['b']==0
    for q,v in zip(r['P'][k],(RZ[i]-r['g'])[k]): push(q[0],q[1],v,1.)
for r in rails:
    if 'vz' in r:
        l=r['l']
        for q,v,k,g0 in zip(r['vs'],r['vz'],r['vk'],r['vg']):
            if k in(0,1,2): p=l.interpolate(q);push(p.x,p.y,(v-g0)*(1 if abs(v-g0)<4 else 0),1.5)
fld=np.zeros(G.shape,np.float32);res=1.
for sg in(9.,18.):
    a=ndi.gaussian_filter(Dw,sg);b=ndi.gaussian_filter(Ww,sg);t=1/(2*np.pi*sg*sg);f=a/(b+t*.35);fld=f if sg==9. else np.where(np.abs(fld)>np.abs(f),fld,f*.0+fld)
G=np.where(sea,G,G+fld*np.clip(SD/-60,0,1));print('ground moved',round(float(fld.min()),1),round(float(fld.max()),1),'cells over 5 m',int((abs(fld)>5).sum()))
# ---------------------------------------------------------------- lay roads, tracks and sites into the ground
def lay(G,items,bank,reach):
    S=np.zeros(G.shape,bool);Zs=np.zeros(G.shape,np.float32);Wd=np.zeros(G.shape,np.float32)
    for x,y,v,w in items: a=ij(x,y);S[a]=1;Zs[a]=v;Wd[a]=w
    d,ix=ndi.distance_transform_edt(~S,return_indices=True);d*=C;zn=Zs[tuple(ix)];wn_=Wd[tuple(ix)];e=np.maximum(0,d-wn_-1.5);k=(d<reach)&~sea&~wet;G[k]=np.clip(G[k],zn[k]-e[k]*bank,zn[k]+e[k]*bank);return G
it_=[]
for i,r in enumerate(RS):
    if not r or roads[i]['c'] in('trail','steps'): continue
    l=roads[i]['l'];n_=max(2,int(l.length/4))
    for q in np.linspace(0,l.length,n_):
        j=min(len(r['s'])-1,int(round(q/l.length*(len(r['s'])-1))))
        if r['b'][j]==0: p=l.interpolate(q);it_.append((p.x,p.y,float(np.interp(q,r['s'],RZ[i])),roads[i]['w']/2))
G=lay(G,it_,.6,60);IT_=list(it_)
it_=[]
for r in rails:
    if 'vz' not in r: continue
    l=r['l'];kk=np.asarray(r['vk'])
    for q in np.linspace(0,l.length,max(2,int(l.length/4))):
        j=int(np.argmin(abs(np.asarray(r['vs'])-q)))
        if kk[j] in(0,1,2): p=l.interpolate(q);it_.append((p.x,p.y,float(np.interp(q,r['vs'],r['vz']))-.6,2.6))
it_+=[tuple(q) for q in json.load(open('/tmp/h/sea_lay.json'))]                 # sidings and refuge platforms on the islets lie at rail height
IT_+=it_;G=lay(G,it_,.7,60);print('laid',round(time.time()-t0))
# yards, pitches, quays and platforms are level
FLAT={'yard','asphalt','quay','court','run','pool','park' if 0 else 'court_d','sandcourt','ice','snowlot','gravelc','schoolyard','plaza','plaza_d','ballast','turf'};nf=0
def level(g,z=None,bank=.7,m=3.):
    x0,y0,x1,y1=g.bounds;a,b=ij(x0-40,y0-40);c,d=ij(x1+40,y1+40);im=Image.new('L',(d-b+1,c-a+1),0);dr=ImageDraw.Draw(im)
    for u in getattr(g.buffer(m),'geoms',[g.buffer(m)]):
        if u.geom_type=='Polygon': dr.polygon([(x/C-.5-b,y/C-.5-a) for x,y in u.exterior.coords],fill=1)
    k=np.asarray(im)>0;S_=(slice(a,c+1),slice(b,d+1));v=G[S_];ok=k&~sea[S_]&~wet[S_]
    if not ok.any(): return None
    if z is None: z=float(np.median(v[ok]))
    e=ndi.distance_transform_edt(~k)*C;w=(e<40)&~sea[S_]&~wet[S_];v[w]=np.clip(v[w],z-e[w]*bank,z+e[w]*bank);return z
for a in areas:
    if a['k'] in FLAT and 150<a['g'].area<90000:
        c=np.array([p for u in getattr(a['g'],'geoms',[a['g']]) if u.geom_type=='Polygon' for p in u.exterior.coords]);v=samp(G,c)
        if v.max()-v.min()>1.2: level(a['g'],bank=.7,m=0);nf+=1
FIX['场地找平']=nf
# houses: the floor lies on level ground; on a slope a terrace is cut
BZ=np.zeros(len(blds));nt=0;ST_=set()
for i,b in enumerate(blds):
    c=b['g'].representative_point();a=ij(c.x,c.y);co=np.array([q for u in getattr(b['g'],'geoms',[b['g']]) for q in u.exterior.coords]);v=samp(G,co)
    if sea[a] or wet[a]: BZ[i]=(0 if sea[a] else float(WL[a]))+1.6;ST_.add(i);continue
    BZ[i]=float(np.median(v))
    if v.max()-v.min()>2.: BZ[i]=level(b['g'],bank=.9,m=2.) or BZ[i];nt+=1
FIX['斜坡上的房子改成平台']=nt;G=banks(G)
def dryv(b):                                    # corners on dry land; a corner over water stands on a quay wall or on piles
    co=np.array([q for u in getattr(b['g'],'geoms',[b['g']]) for q in u.exterior.coords]);a=(np.clip((co[:,1]/C).astype(int),0,G.shape[0]-1),np.clip((co[:,0]/C).astype(int),0,G.shape[1]-1));k=~(sea[a]|wet[a]);v=np.where(np.any([sea[np.clip(a[0]+i,0,G.shape[0]-1),np.clip(a[1]+j,0,G.shape[1]-1)] for i in(-1,0,1) for j in(-1,0,1)],0),G[a],samp(G,co))[k];return v if len(v) else np.zeros(1)
from shapely.strtree import STRtree as _T
for rnd in range(3):
    bad=[i for i,b in enumerate(blds) if i not in ST_ and np.ptp(dryv(b))>2.6];print('houses still uneven',len(bad))
    if not bad: break
    if rnd<2:                                   # a short row steps as one terrace, a long one house by house, behind a retaining wall
        gs=[blds[i]['g'].buffer(3.5) for i in bad];tr=_T(gs);seen=set()
        for a in range(len(gs)):
            if a in seen: continue
            cl=[a];seen.add(a);z0=float(np.median(dryv(blds[bad[a]])))
            for q in cl:
                for w in tr.query(gs[q],predicate='intersects'):
                    if w not in seen and len(cl)<4 and abs(float(np.median(dryv(blds[bad[w]])))-z0)<4: seen.add(w);cl.append(w)
            level(unary_union([blds[bad[q]]['g'].buffer(3) for q in cl]) if len(cl)>1 else blds[bad[a]]['g'],bank=1.6,m=3.)
    else:
        for i in bad: level(blds[i]['g'],bank=2.6,m=4.)
for i,b in enumerate(blds):                    # what the last neighbours did to it
    if i in ST_: continue
    co=np.array([q for u in getattr(b['g'],'geoms',[b['g']]) for q in u.exterior.coords]);v=samp(G,co);BZ[i]=float(np.percentile(v,60))
RM=np.zeros(G.shape,bool)                      # cells a road or a track lies on keep the height of the road
for x,y,_,w in IT_:
    RM[ij(x,y)]=1
ow=np.full(G.shape,-1);od=np.full(G.shape,1e9);LVL=G.copy()
for i,b in enumerate(blds):
    if i in ST_: continue
    g=b['g'].buffer(1.2);x0,y0,x1,y1=g.bounds;pg=prep(g);c=b['g'].centroid;m=0
    for a in range(max(0,int(y0/C)),min(N_,int(y1/C)+1)):
        for d in range(max(0,int(x0/C)),min(M_,int(x1/C)+1)):
            x,y=(d+.5)*C,(a+.5)*C
            if sea[a,d] or wet[a,d] or RM[a,d] or not pg.contains(Point(x,y)): continue
            q=b['g'].distance(Point(x,y))*3+math.hypot(x-c.x,y-c.y)
            if q<od[a,d]: od[a,d]=q;ow[a,d]=i
own_=collections.defaultdict(list)
for a,d in np.argwhere(ow>=0): own_[ow[a,d]].append((a,d))
FL={}
for i,cs in own_.items(): FL[i]=float(np.median([G[c] for c in cs]))
nb=collections.defaultdict(set);rd=collections.defaultdict(list)
for i,cs in own_.items():
    for a,d in cs:
        for u in(-1,0,1):
            for v in(-1,0,1):
                if not(0<=a+u<N_ and 0<=d+v<M_): continue
                j=ow[a+u,d+v]
                if j>=0 and j!=i: nb[i].add(j)
                elif j<0 and not sea[a+u,d+v] and not wet[a+u,d+v]: rd[i].append(G[a+u,d+v]*1.)
act=ndi.binary_dilation(ow>=0,iterations=3)&~sea&~wet;act2=ndi.binary_dilation(ow>=0,iterations=1)   # floors, yards and the bank round them settle together: no drop over one storey
nid=np.full(G.shape,-1);ks=sorted(own_);hn={k:n for n,k in enumerate(ks)}
for k in ks:
    for c in own_[k]: nid[c]=hn[k]
fr=act&(ow<0);nid[fr]=len(ks)+np.arange(int(fr.sum()));nn_=len(ks)+int(fr.sum())
zz=np.zeros(nn_);im_=np.ones(nn_)
for k in ks: zz[hn[k]]=FL[k];im_[hn[k]]=.5
zz[nid[fr]]=G[fr];im_[nid[fr&RM]]=0.
ea_,eb2=[],[]
for sh in((0,1),(1,0)):
    A_=nid[:N_-sh[0],:M_-sh[1]];B_=nid[sh[0]:,sh[1]:];k=(A_>=0)&(B_>=0)&(A_!=B_);ea_.append(A_[k]);eb2.append(B_[k])
ea_=np.concatenate(ea_);eb2=np.concatenate(eb2);z0_=zz.copy();cnt=np.bincount(np.r_[ea_,eb2],minlength=nn_)+1e-9;ws=np.maximum(1e-6,im_[ea_]+im_[eb2])
for it in range(900):
    d_=zz[eb2]-zz[ea_];x_=np.sign(d_)*np.maximum(0,np.abs(d_)-2.9);
    if it%50==49 and np.abs(x_).max()<.15: break
    dz_=np.bincount(ea_,x_*im_[ea_]/ws,nn_)-np.bincount(eb2,x_*im_[eb2]/ws,nn_);n_=np.bincount(np.r_[ea_,eb2],np.r_[x_!=0,x_!=0].astype(float),nn_);zz+=1.3*dz_/np.maximum(1,n_)
print('settled in',it,'worst step left',round(float(np.abs(x_).max())+2.9,1),'moved most',round(float(np.abs(zz-z0_).max()),1),'roads moved',round(float(np.abs((zz-z0_)[nid[fr&RM]]).max()),1))
G[act]=zz[nid[act]]
for k in ks: BZ[k]=zz[hn[k]]
print('houses with a floor of their own',len(own_),'of',len(blds));
print('sites',nf,'terraces',nt,round(time.time()-t0))
# ---------------------------------------------------------------- sea floor
dp=np.load('/tmp/h/dp.npy') if os.path.exists('/tmp/h/dp.npy') else np.where(sea,SD/9,0).astype(np.float32)
depth=np.where(sea,np.interp(dp,[-9,0,10,32,80,170,330],[.4,.6,4,12,30,70,120]),0).astype(np.float32);lane=np.zeros(H0.shape,np.float32)
for l in lines:
    if l['k'] in('cargo','ferry'):
        for q in np.arange(0,l['l'].length,5): p=l['l'].interpolate(q);a=ij(p.x,p.y);lane[a]=max(lane[a],12. if l['k']=='cargo' else 4.)
for v in(12.,4.):
    e=ndi.distance_transform_edt(lane<v)*C;k=sea&(e<150);depth[k]=np.maximum(depth[k],v-np.maximum(0,e[k]-32)*.12)
G=np.where(sea,-depth,G).astype(np.float32)
# ---------------------------------------------------------------- where a brook still climbs it has cut itself a small gorge; roads, tracks and houses keep their ground
_keep=ndi.binary_dilation(rast([b['g'].buffer(4) for b in blds]+[r['l'].buffer(r['w']/2+3) for r in roads if r['c'] not in('ghost','path','trail')]+[r['l'].buffer(6) for r in rails])>0,iterations=1);_tz=np.full(G.shape,1e4,np.float32);_ng=0
for l in lines:
    if l['k'] not in('brook','stream','canal') or l['l'].length<60: continue
    s_,P_=pstep(l['l'],6.);g=samp(np.where(sea,0,G),P_);z=np.minimum.accumulate(g) if g[0]>=g[-1]-1 else np.minimum.accumulate(g[::-1])[::-1]
    if (g-z).max()<2.5: continue
    _ng+=1
    for (x,y),v,h in zip(P_,z,g):
        if h-v>.4: i,j=ij(x,y);_tz[i,j]=min(_tz[i,j],v)
if _ng:
    _d9,_i9=ndi.distance_transform_edt(_tz>9e3,return_indices=True);_t9=_tz[_i9[0],_i9[1]]+np.maximum(0,_d9*C-5)*.62+.3;G=np.where(sea|_keep|(_d9*C>70),G,np.minimum(G,_t9)).astype(np.float32)
print('small gorges cut by brooks',_ng)
for a in areas:                                 # still waters of the town parks: level, shallow, with a soft bank; a dock has the level of the sea
    if not a.get('shal'): continue
    m=rast([a['g'].buffer(1.5)])>0
    if a.get('sealv') is not None: v=float(a['sealv'])
    else:
        r_=ndi.binary_dilation(m,iterations=2)&~m;v=float(np.percentile(G[r_],25))-.35
    d_=ndi.distance_transform_edt(m)*C;G=np.where(m,v-np.minimum(a['shal'],.4+d_*.08),G).astype(np.float32);WL[m]=v
    if a.get('sealv') is None: q_=ndi.distance_transform_edt(~m)*C;G=np.where((q_>0)&(q_<13)&~_keep,np.clip(G,v+.2,v+.35+q_*.12),G).astype(np.float32)
    print('park water',a.get('n'),'level',round(v,2),'cells',int(m.sum()))
import rink;G,_ro=rink.rinks(G,areas,blds,roads);G=G.astype(np.float32);print('ice made level',[q for q in _ro if isinstance(q[0],(str,type(None)))])      # 雪山村庄: the user agreed 2026-12-28
import glowpool;G,WL,_ro=glowpool.pool(G,WL,areas,blds);G=G.astype(np.float32);print('萤光池 levels',_ro);import moat;G,WL,_rm=moat.moat(G,WL,areas);G=G.astype(np.float32);print('moats',_rm)      # 精灵森林: the user agreed 2026-12-28
import redrock;_g0=G;G=redrock.lay(G).astype(np.float32);_d0=np.abs(G-_g0);print('红岩峡谷 exact heights: cells moved over 0.3 m',int((_d0>.3).sum()),'most',round(float(_d0.max()),2))      # changes agreed with the 3D world (redrock.py)
# ---------------------------------------------------------------- checks on the finished ground
Gz=np.where(sea,0,G);nv_=0
for i,r in enumerate(RS):
    if not r: continue
    c=roads[i]['c'];gn=samp(Gz,r['P']);fr=r['b']==0
    if c in('path','trail','steps'):            # walkers follow the ground; steep bits are steps
        v=ndi.gaussian_filter1d(gn,.8,mode='nearest') if len(gn)>3 else gn;RZ[i]=np.where(fr,v,RZ[i]);continue
    near=np.array([act2[ij(*q)] for q in r['P']]);d=RZ[i]-gn;s_=r['s']
    for a,b in _runs((d>4)&fr):                    # up to seven metres is a bank of earth, a bridge only where it is higher or water runs below
        if s_[b-1]-s_[a]>=18 and (d[a:b].max()>7 or c in('street','lane')): a=max(0,a-1);b=min(len(s_),b+1);r['b'][a:b]=1;RBR.setdefault(i,[]).append(_ss(roads[i]['l'],s_[a],s_[b-1]));nv_+=1
    for a,b in _runs((d>7)&(r['b']==0)):
        a=max(0,a-1);b=min(len(s_),b+1);r['b'][a:b]=1;RBR.setdefault(i,[]).append(_ss(roads[i]['l'],s_[a],s_[b-1]));nv_+=1
    for a,b in _runs((d<-7)&fr):
        if s_[b-1]-s_[a]>=30 and c in('hw','main','rural'): r['b'][a:b]=2;RTN.setdefault(i,[]).append(_ss(roads[i]['l'],s_[a],s_[b-1]));nv_+=1
_e=[]
for i,r in enumerate(RS):                       # the street takes the height the settled ground gave it
    if not r or roads[i]['c'] in('path','trail','steps') or len(r['s'])<4: continue
    gn=samp(Gz,r['P']);fr=(r['b']==0)&(np.abs(RZ[i]-gn)<0);v=ndi.gaussian_filter1d(np.where(fr,gn,RZ[i]),1.,mode='nearest');w=ndi.gaussian_filter1d((np.abs(RZ[i]-gn)>.6).astype(float)*fr,1.2);RZ[i]=RZ[i]+np.clip(w*2,0,1)*(v-RZ[i])*(r['b']==0);_e+=list(np.abs(RZ[i]-gn)[r['b']==0])
z=np.concatenate([RZ[i] for i,r in enumerate(RS) if r]);gr=np.abs(D@z)/el;_e=np.array(_e);print('road against ground: over 0.5 m',(_e>.5).mean().round(4),'over 1.5',(_e>1.5).mean().round(4),'over 3',int((_e>3).sum()),'of',len(_e))
print('short viaducts and tunnels added',nv_)
STEEP=[]
_bl=unary_union([LineString([(p[k],p[k+1]) for k in range(0,len(p),2)]).buffer(3) for l in json.load(open('/tmp/h/site/net.json'))['lines'] if l['m']=='bus' for p in l['p'] if len(p)>3])
BUS={i for i,r in enumerate(RS) if r and roads[i]['c']=='lane' and roads[i]['l'].intersection(_bl).length>20};print('lanes with a bus',len(BUS))
for i,r in enumerate(RS):
    if not r: continue
    c=roads[i]['c'];q=np.abs(np.diff(RZ[i]))/np.maximum(np.diff(r['s']),1)
    if c in('path','trail','lane','steps') and i not in BUS:
        for a,b in _runs((q>.2)&(r['b'][1:]==0)&(r['b'][:-1]==0)):
            if r['s'][b]-r['s'][a]>=10: STEEP.append((i,float(r['s'][a]),float(r['s'][b])))
FIX['陡路做成台阶']=len(STEEP)
for r in RL:
    k0_=np.flatnonzero(r['z']<=.05)
    if len(k0_) and k0_[0]>3: r['z'][k0_[0]:]=0
    b=np.diff(r['z'])>.02
    for j in np.nonzero(b)[0][:3]: print('RIV',r['P'][j],r['z'][max(0,j-2):j+4]);prob('河',*r['P'][j],'河水在这里往上走')
big=collections.defaultdict(list)
ALW=dict(hw=.12,main=.14,street=.18,rural=.18,lane=.2)   # what is still normal on a hillside; walkers get steps
for e in np.nonzero(gr>eg*1.02)[0]:
    c=roads[int(own[ea[e]])]['c']
    if c in ALW and gr[e]>ALW[c]*(1.25 if Pall[ea[e]][1]<4300 or RS[int(own[ea[e]])]['g'].max()>190 else 1) and not(c=='lane' and gr[e]>.2 and int(own[ea[e]]) not in BUS): big[int(own[ea[e]])].append(e)
for i,es in big.items():
    e=max(es,key=lambda e:gr[e]/eg[e]);p=Pall[ea[e]];prob('路',*p,f"{roads[i]['n'] or {'hw':'公路','lane':'小路','rural':'乡道','path':'小径','street':'街'}.get(roads[i]['c'],'路')}坡度 {gr[e]*100:.0f}%，一般不超过 {ALW[roads[i]['c']]*100:.0f}%，长约 {len(es)*10} 米"+('，做成台阶' if roads[i]['c'] in('lane','path','trail') and gr[e]>.25 else ''),1 if gr[e]>eg[e]*1.5 and not(roads[i]['c'] in('lane','path','trail') and gr[e]>.25) else 0)
for i,r in enumerate(RS):
    if not r: continue
    if roads[i]['c'] in('path','trail','steps'): continue
    gn=samp(Gz,r['P']);k=(r['b']==0)&(np.abs(RZ[i]-gn)>8)
    if k.any(): j=int(np.argmax(np.where(k,np.abs(RZ[i]-gn),0)));prob('挖填',*r['P'][j],f"路比旁边的地面{'高' if RZ[i][j]>gn[j] else '低'} {abs(RZ[i][j]-gn[j]):.0f} 米，要做挡土墙",0)
wh=np.zeros(4,int);WT={}
for i,cs in own_.items():
    t=0
    for a,d in cs:
        for u,v in((0,1),(1,0),(0,-1),(-1,0)):
            if 0<=a+u<N_ and 0<=d+v<M_ and not sea[a+u,d+v] and not wet[a+u,d+v]: t=max(t,abs(float(G[a+u,d+v])-BZ[i]))
    WT[i]=t;wh[0 if t<=1.5 else 1 if t<=3.3 else 2 if t<=5 else 3]+=1
    if t>5: b=blds[i];prob('房子',b['parts'][0][0],b['parts'][0][1],f"{b.get('n') or '房子'}旁边的地面落差 {t:.1f} 米，挡土墙太高",1 if t>7 else 0)
print('house walls <1.5, <3.3, <5, over',wh)
FIX['房子有自己的平台']=len(own_);FIX['平台边做挡土墙的房子']=int(wh[1]+wh[2])
for t in LV['船从桥下过']:
    if not t['够']: prob('桥',t['x'],t['y'],f"{t['桥']}净空只有 {t['净空']} 米")
gy,gx=np.gradient(np.where(sea,0,G),C);sl=np.hypot(gx,gy);dry_=~sea&~wet;raw=np.hypot(*np.gradient(H0,C))
st=_lab((sl>2.2)&dry_&(raw<1.2));sz=np.bincount(st.ravel());sz[0]=0
mm=RM|(ow>=0);md=ndi.distance_transform_edt(~mm)*C;nc=0
for n in np.argsort(-sz)[:60]:
    if sz[n]<14: break
    if ((st==n)&(md<=12)).sum()<14: nc+=1;continue       # a cliff with nothing on it or under it is only a cliff
    y,x=np.argwhere(st==n)[len(np.argwhere(st==n))//2];prob('断坡',x*C,y*C,f'地面突然变陡，约 {sz[n]*36} 平方米',0)
lo=dry_&(G<.25)&(ndi.distance_transform_edt(~sea)*C>25);st=_lab(lo);sz=np.bincount(st.ravel());sz[0]=0
for n in np.argsort(-sz)[:20]:
    if sz[n]<6: break
    y,x=np.argwhere(st==n)[0];prob('低地',x*C,y*C,f'陆地低于海面，约 {sz[n]*36} 平方米')
FIX['天然山崖（不用修）']=nc
print('range',round(float(G.min()),1),round(float(G.max()),1),'problems',collections.Counter((p['k'],p['lv']) for p in PROB),dict(FIX),round(time.time()-t0))
# the sea gets deeper slowly from the shore (except beside a quay for ships), and a pool of a few cells that no sea reaches is land
_ls,_ns9=ndi.label(sea);_az=ndi.sum(sea,_ls,range(1,_ns9+1))*36;_sm=np.isin(_ls,[i+1 for i in range(_ns9) if _az[i]<1e4]);G=np.where(_sm,.5,G);_sea9=sea&~_sm;_ds=ndi.distance_transform_edt(_sea9)*C;_qm=np.zeros(sea.shape,bool)
for _a in pickle.load(open('/tmp/h/world.pkl','rb'))['areas']:
    if _a['k']=='quay':
        _x0,_y0,_x1,_y1=_a['g'].bounds;_qm[max(0,int((_y0-70)/C)):int((_y1+70)/C)+1,max(0,int((_x0-70)/C)):int((_x1+70)/C)+1]=True
G,_sea9,_wt9=coastfix(G,SD,LAND,WL,_qm);print('pools made land',int((_az<1e4).sum()))
G[_cy]=np.where(_CY['m'],_CY['z'],G[_cy])
import walk357;walk357.terrain(RS,RZ,BZ,G,WT,RTN)                          # crossings, streets and doors that can be walked
np.save('/tmp/h/hf.npy',G);np.save('/tmp/h/wlev.npy',np.where(np.isfinite(WL),WL,-999).astype(np.float32))
pickle.dump(dict(steep=STEEP,wall=WT,rtn=RTN,rbr=RBR,rsb=RSB,road=[None if r is None else (r['s'],RZ[i],r['b']) for i,r in enumerate(RS)],bz=BZ,river=[(r['s'],r['z'],list(r['l'].coords)) for r in RL],lakes=[(round(float(lev[n+1]),1),g.representative_point().coords[0]) for n,g in enumerate(lk)]),open('/tmp/h/terr.pkl','wb'));json.dump(dict(fix=dict(FIX),list=PROB),open('/tmp/h/problems.json','w'),ensure_ascii=False)
