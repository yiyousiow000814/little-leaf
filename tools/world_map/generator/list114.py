# brooks: they rise in a gully on the slope, from several rills, grow with everything that joins them, meet at a slant, and those without any reason are gone
import sys;sys.path.insert(0,'/tmp/w')
import numpy as np,math,random
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
from collections import defaultdict,Counter
import up as _U
_G=_U.G;_ac=_U.acc;_Wd=_U.Wd;_z=lambda x,y:float(_G[int(y//6),int(x//6)])
_L={k:LineString([c[:2] for c in l['l'].coords]) for k,l in enumerate(LN) if l['k']=='brook'}
_L0=dict(_L);_wa=[a for a in AR if a.get('g') is not None and a['k']=='water'];_wt=STRtree([a['g'] for a in _wa])
def smooth(P,n=3):
    P=np.asarray(P,float)
    for _ in range(n):
        if len(P)<3: break
        Q=np.empty((2*len(P)-2,2));Q[0::2]=.75*P[:-1]+.25*P[1:];Q[1::2]=.25*P[:-1]+.75*P[1:];P=np.vstack([P[:1],Q,P[-1:]])
    return P
def cells(P): return [(j%_Wd*6+3.,j//_Wd*6+3.) for j in P]
def pathup(i,rs,lim=900,amin=70):                               # the gully above a place, drawn as water would run: corners of the grid taken off
    P=cells(_U.climb(i,lim,amin));
    if len(P)<4: return None,[]
    a=np.array(P);k=np.array([1,2,3,2,1.]);k/=k.sum();b=np.stack([np.convolve(np.pad(a[:,q],2,mode='edge'),k,'valid') for q in(0,1)],1);b[0]=a[0];b=b[::3] if len(b)>9 else b;b=np.vstack([b,a[-1:]]) if math.dist(b[-1],a[-1])>4 else b
    t=np.linspace(0,1,len(b))[:,None];n=np.zeros_like(b);d=np.gradient(b,axis=0);n[:,0]=-d[:,1];n[:,1]=d[:,0];n/=np.hypot(n[:,0],n[:,1])[:,None]+1e-6;w=np.array([rs.uniform(-1,1) for _ in b]);b=b+n*(w*1.8)[:,None]*(t>.0)
    return smooth(b,2),P
_L[411]=LineString([tuple(v) for v in smooth([(13305,8722),(13268,8724),(13232,8738),(13200,8760),(13165,8772),(13135,8774),(13108,8768)],2)])
_T={380:[(12320,9212),(12380,9232),(12436,9222),(12492,9188),(12545,9160),(12600,9138)],402:[(12688,8770),(12694,8820),(12712,8862),(12745,8880),(12790,8876)],396:[(12440,8985),(12470,9012),(12520,9034),(12580,9044),(12650,9036)]}
def smooth0(P): return smooth(P,3)
for k,P in _T.items():  # new ways to the sea
    c=[q for q in _L[k].coords];d=min(range(len(c)),key=lambda i:math.dist(c[i],P[0]));_L[k]=LineString([tuple(v) for v in smooth(c[:max(1,d-1)]+P,2)])
_T[411]=1
NEW={};DEL=set();RILL=[];HEAD=[];_ends={}
_O={o[0]:o for o in pickle.load(open('/tmp/x/brk.pkl','rb'))}
# which brook runs into which
TO=defaultdict(list);INTO={}
for k,L in _L.items():
    e=Point(L.coords[-1]);b=[(q.distance(e),j) for j,q in _L.items() if j!=k and q.distance(e)<5]
    if b: d,j=min(b);INTO[k]=j;TO[j].append(k)
def headext(k,L):
    rs=random.Random(k);x,y=L.coords[0];X,Y=int(x//6),int(y//6);best=None
    for a in range(-9,10):
        for b in range(-9,10):
            if math.hypot(a,b)<=9 and 0<=Y+a<_U.H and 0<=X+b<_Wd and _U.blk[Y+a,X+b]!=1 and not _U.sea[Y+a,X+b]:
                q=(Y+a)*_Wd+X+b;P=_U.climb(q,620);v=len(P)*.5+_G[P[-1]//_Wd,P[-1]%_Wd]-_G[Y,X]-math.hypot(a,b)*2
                if best is None or v>best[0]: best=(v,q,len(P)*7,_G[P[-1]//_Wd,P[-1]%_Wd]-_G[Y,X])
    if not best or not(best[3]>=5 or best[2]>90 and best[3]>1): return None
    b,P=pathup(best[1],rs,620)
    if b is None: return None
    up=b[::-1];n=L.length;c0=min(30.,n*.3) if n>60 else 1.;q=L.interpolate(c0);t=L.interpolate(min(n,c0+3));H_=[]
    e=up[-1];g=up[-1]-up[max(0,len(up)-6)];g/=np.hypot(*g)+1e-6;u=np.array((t.x-q.x,t.y-q.y));u/=np.hypot(*u)+1e-6;D=math.dist(e,(q.x,q.y))
    s=np.linspace(0,1,max(4,int(D/4)))[:,None];h=(2*s**3-3*s**2+1)*e+(s**3-2*s**2+s)*g*D*.8+(-2*s**3+3*s**2)*np.array((q.x,q.y))+(s**3-s**2)*u*D*.8
    l=LineString(np.vstack([up[:-1],h[:-1],np.array(substring(L,c0,n).coords)]));
    if LineString(h).length>D*1.6+5: l=LineString(np.vstack([up[:-1],np.array(substring(L,c0,n).coords)]))
    R=[]
    for f in(.0,.22,.42,.62):                                   # side rills out of the neighbouring gullies
        j=int(len(P)*(1-f))-1;j=max(1,min(len(P)-1,j));c=(int(P[j][1]//6)*_Wd+int(P[j][0]//6));main={int(p[1]//6)*_Wd+int(p[0]//6) for p in P};w=[z for z in _U.ups(c) if z not in main and _U.blk[z//_Wd,z%_Wd]!=1 and _ac[z//_Wd,z%_Wd]>9]
        for jj in range(max(1,j-6),min(len(P),j+6)):
            c=(int(P[jj][1]//6)*_Wd+int(P[jj][0]//6));w+=[z for z in _U.ups(c) if z not in main and _U.blk[z//_Wd,z%_Wd]!=1 and _ac[z//_Wd,z%_Wd]>9]
        if w:
            z=max(w,key=lambda q:_ac[q//_Wd,q%_Wd]);bb,_=pathup(z,rs,150,8)
            if bb is not None and len(bb)>4:
                m=l.interpolate(l.project(Point(bb[0])));r=LineString([(m.x,m.y)]+[tuple(v) for v in bb]);
                if 14<r.length<260 and all(r.distance(o)>7 for o in R): R.append(LineString(list(r.coords)[::-1]))
    return l,R
st=Counter();_short=[]
for k,L in _L.items():
    o=_O.get(k);free=o is None or o[2][0]=='free';n=L.length
    if not free: NEW[k]=L;continue
    e=headext(k,L)
    if e: NEW[k]=e[0];RILL+=[(k,r) for r in e[1]];st['source moved up the slope']+=1;HEAD.append((k,'up'))
    elif n<480 and not TO.get(k) and k not in _T: DEL.add(k);st['taken out']+=1
    else: NEW[k]=L;st['rises in a wet meadow']+=1;HEAD.append((k,'wet'))
_RH=[];_HP=pickle.load(open('/tmp/w/heads.pkl','rb'))
for i,c in enumerate(W['rivers']):                              # the big rivers rise in the same way: no round pond at the top
    if i in(5,9): continue
    R_=LineString([tuple(map(float,q[:2])) for q in c]);p=Point(R_.coords[0]);_RH.append(p)
    f=[k for k,l in NEW.items() if l.distance(p)<14]
    if f:
        k0=min(f,key=lambda k:Point(NEW[k].coords[-1]).distance(p));st['a brook feeds the river head']+=1
        if Point(NEW[k0].coords[-1]).distance(p)<14: NEW[k0]=LineString([q for q in NEW[k0].coords if Point(q).distance(p)>22]+[tuple(q) for q in _HP[i][:22]])
        continue
    k=900000+i;L=LineString(_HP[i][:9]);e=headext(k,L)
    if e:                                                       # it must not turn back on itself where the river begins
        z=e[0].project(p);q0=e[0].interpolate(max(0,z-28));v0=(p.x-q0.x,p.y-q0.y);v1=(_HP[i][5][0]-_HP[i][0][0],_HP[i][5][1]-_HP[i][0][1])
        if v0[0]*v1[0]+v0[1]*v1[1]<0: e=None
    if e: _L[k]=_L0[k]=L;NEW[k]=e[0];RILL+=[(k,r) for r in e[1]];HEAD.append((k,'up'));st['river head moved up']+=1;INTO[k]=None
    else: st['river head stays']+=1;print('river head stays',i,p.x,p.y)
for k in(303,310):
    if k in NEW: NEW.pop(k);DEL.add(k);st['ran uphill, taken out']+=1
RILL=[r for r in RILL if r[0] in NEW];HEAD=[h for h in HEAD if h[0] in NEW]
print(dict(st),'rills',len(RILL));print('out',[(k,round(_L[k].length),tuple(map(round,_L[k].coords[0]))) for k in DEL])
pickle.dump(dict(NEW=NEW,DEL=DEL,RILL=RILL,HEAD=HEAD,OLD=_L0,INTO=INTO),open('/tmp/w/brooks.pkl','wb'))
# ---- lines finished, widths, water, crossings, stones and reeds
def res(P,d=3.):
    l=LineString(P);n=max(2,int(l.length/d));return np.array([l.interpolate(v,normalized=True).coords[0] for v in np.linspace(0,1,n+1)])
def gsm(P,s,fix):                                               # soften, but leave the part that was there before
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum();a=np.pad(P,((len(k)//2,len(k)//2),(0,0)),mode='edge');b=np.stack([np.convolve(a[:,q],k,'valid') for q in(0,1)],1);b[0]=P[0];b[-1]=P[-1];return b*(1-fix[:,None])+P*fix[:,None]
_wu={}
def width0(k,p):                                                # how wide the brook was here
    b=0.
    for j in _wt.query(p,predicate='intersects'):
        g=_wa[int(j)]['g'];b=max(b,2*g.boundary.distance(p))
    return b
LEN={k:l.length for k,l in NEW.items()}
for k,r in RILL: LEN[k]+=r.length*.6
def below(k,seen=()):
    return LEN.get(k,0)+sum(below(j,seen+(k,)) for j in TO.get(k,[]) if j in NEW and j not in seen)
# two brooks that run side by side to the same water become one where they first meet
_ks=[k for k in NEW if k<900000];_mt=STRtree([NEW[k] for k in _ks]);_mj=0
for k in sorted(_ks,key=lambda k:NEW[k].length):
    if k in INTO and INTO[k] in NEW or k in _T: continue
    l=NEW[k]
    for i in _mt.query(l,predicate='dwithin',distance=11):
        j=_ks[int(i)]
        if j==k or NEW[j].length<l.length or INTO.get(j)==k: continue
        m=NEW[j];ss=np.arange(l.length*.35,l.length,4);nr=np.array([m.distance(l.interpolate(v)) for v in ss])<21
        if len(nr)<8 or not nr[-3:].all(): continue
        q=len(nr)-1
        while q>0 and nr[q-1]: q-=1
        if ss[-1]-ss[q]<24: continue
        c=substring(l,0,ss[q]-6);e=Point(c.coords[-1]);g=m.interpolate(min(m.length,m.project(e)+9));NEW[k]=LineString(list(c.coords)+[(g.x,g.y)]);INTO[k]=j;TO[j].append(k);_L[k]=NEW[k];LEN[k]=NEW[k].length;_mj+=1;print('joined',k,'into',j,round(ss[-1]-ss[q]),(round(g.x),round(g.y)));break
LP={};WI={};_sd=random.Random(114)
_bound=unary_union([a['g'].boundary for a in _wa if False]) if False else None
for k,l in NEW.items():
    P=res(l.coords);old=_L[k];o0=_L0[k];ch=np.array([o0.distance(Point(p)) for p in P[::3]]);ch=np.repeat(ch,3)[:len(P)];ch=np.pad(ch,(0,len(P)-len(ch)),mode='edge');fx=np.clip(1-ch/6,0,1);kk=np.ones(9)/9;fx=np.convolve(np.pad(fx,4,mode='edge'),kk,'valid')
    if fx.min()<.9: P=gsm(P,4,fx*(fx>.97))
    # a brook that joins another one comes in at a slant, downstream
    j=INTO.get(k)
    if j is not None and j in NEW and k not in _T and len(P)>16:
        q=LP.get(j);R_=LineString(q) if q is not None else NEW[j];e=Point(P[-1]);s=R_.project(e)
        if R_.distance(e)<8 and s+22<R_.length:
            t=R_.interpolate(s+13);v=R_.interpolate(s+17);i0=max(2,len(P)-9);a=P[i0];u=P[i0]-P[i0-2];u/=np.hypot(*u)+1e-6;w=np.array((v.x-t.x,v.y-t.y));w/=np.hypot(*w)+1e-6;D=math.dist(a,(t.x,t.y));h=np.linspace(0,1,12)[:,None];C=(2*h**3-3*h**2+1)*a+(h**3-2*h**2+h)*u*D+(-2*h**3+3*h**2)*np.array((t.x,t.y))+(h**3-h**2)*w*D
            hit=any(b.distance(LineString(C))<3 for b in BL_near(C)) if 'BL_near' in globals() else False
            if u@w>-.5 and not hit: P=np.vstack([P[:i0],C])
    LP[k]=P;LL=LineString(P);s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]);own=dict(HEAD).get(k)
    up=np.zeros(len(P))+30
    for z in TO.get(k,[]):
        if z in NEW: up+=np.where(s>LL.project(Point(_L[z].coords[-1])),below(z),0)
    for q,r in RILL:
        if q==k: up+=np.where(s>LL.project(Point(r.coords[-1])),r.length*1.2,0)
    w=.35+.108*np.sqrt(up+s*1.05);
    if own=='wet': w=np.minimum(w,.25+s/38)
    elif own=='up': w=np.minimum(w,.3+s/30)
    w0=np.array([width0(k,Point(p)) for p in P[::4]]);w0=np.repeat(w0,4)[:len(P)];w0=np.pad(w0,(0,len(P)-len(w0)),mode='edge');w0=np.convolve(np.pad(w0,6,mode='edge'),np.ones(13)/13,'valid')
    cap=np.where(w0>.8,w0*1.18+.25,99.);w=np.minimum(w,cap)
    big=own is None and w0.max()>0;w=w0 if big else w               # led out of a lake: as it was
    n=np.array([_sd.uniform(-1,1) for _ in range(len(P)//5+3)]);w=np.maximum(w,.94*np.maximum.accumulate(w)) if not big else w;w=w*(1+.1*np.interp(np.arange(len(P))/5,np.arange(len(n)),n));WI[k]=np.maximum(np.minimum(w,1.25) if k>=900000 else w,.3)
def ribbon(P,w):
    d=np.gradient(P,axis=0);n=np.stack([-d[:,1],d[:,0]],1);n/=np.hypot(n[:,0],n[:,1])[:,None]+1e-9;w=w[:,None]/2;A=[]
    for i in range(0,len(P)-1,24):
        a,b=i,min(len(P),i+26);g=Polygon(np.vstack([(P+n*w)[a:b],(P-n*w)[a:b][::-1]])).buffer(0);A.append(g)
    A+=[Point(P[i]).buffer(w[i,0],8) for i in range(0,len(P),1 if len(P)<40 else 2)];return unary_union(A)
pickle.dump((LP,WI),open('/tmp/w/lp.pkl','wb'))
GEO=[ribbon(LP[k],WI[k]) for k in LP]
for k,r in RILL: P=res(smooth(r.coords,1),2.5);m=LP[k];q=LineString(m);e=q.interpolate(q.project(Point(P[-1])));P=np.vstack([P[:-1],[e.x,e.y]]);n=len(P);GEO.append(ribbon(P,np.linspace(.22,.95,n)*(1+.12*np.sin(np.arange(n)*.9))))
# the old water: what belonged to a brook goes, ponds and mouths stay
_ol=[(k,l) for k,l in _L0.items()];_ob=unary_union([l.buffer(9) for _,l in _ol]);gone=0;keepm=[]
_mouth=unary_union([Point(l.coords[-1]).buffer(34) for k,l in _ol if k in NEW and k not in _T and k not in INTO and Point(l.coords[-1]).distance(Point(NEW[k].coords[-1]))<12]);_jn=[Point(l.coords[-1]) for k,l in _ol if k in INTO or k in DEL or k not in NEW or Point(l.coords[-1]).distance(Point(NEW[k].coords[-1]))>12]+[Point(_L0[k].coords[-1]) for k in _T if k in _L0];hd=[Point(l.coords[0]) for k,l in _ol if k in dict(HEAD) or k in DEL]
for a in _wa:
    g=a['g']
    if g.area>45000 or not g.intersects(_ob): continue
    f=g.intersection(_ob).area/g.area
    if f<.8:
        if g.area<420 and any(g.distance(p)<7 for p in hd) or g.area<900 and any(g.distance(p)<7 for p in _RH): a['_x']=1;gone+=1
        continue
    a['_x']=1;gone+=1;m=g.intersection(_mouth)
    if m.area>1 and g.area>900 and not any(m.distance(p)<26 for p in _jn): keepm.append(m)
    # basins on the way that are wider than the brook stay
    b=g.buffer(-3.9).buffer(4.1)
    for u in getattr(b,'geoms',[b]):
        if u.geom_type=='Polygon' and u.area>90 and not any(u.distance(p)<9 for p in hd) and not any(u.distance(p)<26 for p in _jn): keepm.append(u)
_kw=next(a for a in _wa if a.get('_x'));_key={'k':'water','brook':1};_om=[a['m'] for a in AR if a.get('m')];AR[:]=[a for a in AR if not a.pop('_x',None)]
_stay=STRtree([a['g'] for a in AR if a.get('g') is not None and a['k'] in('water','canalw','pond')]);_sg=[a['g'] for a in AR if a.get('g') is not None and a['k'] in('water','canalw','pond')]
U=unary_union(GEO+keepm).buffer(.35).buffer(-.35);SM=[]
_stm=[Point(a['m'][2:4]) for a in AR if a.get('m')]
for k in LP:                                                    # the last stretch before the sea is a piece of its own: export opens the coast there
    e=Point(LP[k][-1])
    if k<900000 and (k in _T or any(math.dist(m[2:4],LP[k][-1])<45 for m in _om)) and not any(e.distance(q)<12 for q in _stm) and k not in INTO:
        l=LineString(LP[k]);a=max(0,l.length-190);b=substring(l,a,l.length).buffer(float(WI[k][-1])/2+7,cap_style=2).union(e.buffer(12)).intersection(U);b=max(getattr(b,'geoms',[b]),key=lambda g:g.area)
        q=l.interpolate(max(0,l.length-17));SM.append({**_key,'g':b,'m':(q.x,q.y,e.x,e.y)});SM[-1].pop('join',None)
_sm=unary_union([z['g'].buffer(.02) for z in SM]);print('mouths at the sea',len(SM),'before',len(_om));_Uf=U;U=U.difference(_sm);pc=[u for u in getattr(U,'geoms',[U]) if u.area>1.5];AR+=SM;AR+=[{**_key,'g':Polygon(u.exterior,[h for h in u.interiors if Polygon(h).area>2.5])} for u in pc];_key.pop('m',None);pc=[u for u in getattr(_Uf,'geoms',[_Uf]) if u.area>1.5];print('old pieces of brook',gone,'new water',len(pc),'kept basins and mouths',len(keepm))
for k,l in enumerate(LN):
    if k in NEW: l['l']=LineString(LP[k]);l['w']=round(float(np.median(WI[k])),1)
LN[:]=[l for k,l in enumerate(LN) if k not in DEL]+[{'k':'brook','l':LineString(LP[k]),'w':round(float(np.median(WI[k])),1)} for k in NEW if k>=900000]
# ---- roads, paths and tracks over the water
WL=[a['g'] for a in AR if a.get('g') is not None and a['k'] in('water','canalw','pond','moat','lake')]+[LineString([tuple(map(float,q[:2])) for q in c]).buffer(5) for c in W['rivers']];WT_=STRtree(WL);NT_=STRtree(pc);BT={'path':1,'alley':9,'trail':2,'track':7};cn=Counter();_canal=STRtree([l['l'] for l in LN if l['k'] in('canal','ditch','brook')])
def span(l,w,items,rail=False):
    B=list(items.get('br') or []);T=items.get('bt');keep=[i for i,b in enumerate(B) if b.length>40 or len(WT_.query(b,predicate='dwithin',distance=2.5)) or len(_canal.query(b,predicate='dwithin',distance=2.5)) or not b.distance(_ob)<1]
    if len(keep)<len(B): cn['bridges without water taken out']+=len(B)-len(keep);n=len(B);B=[B[i] for i in keep];[items.__setitem__(q,[items[q][i] for i in keep]) for q in('bt','bh') if items.get(q) and len(items[q])==n]
    have=unary_union(B).buffer(1.5) if B else None
    for j in NT_.query(l,predicate='intersects'):
        x=l.buffer(w/2,cap_style=2).intersection(pc[int(j)])
        for u in getattr(x,'geoms',[x]):
            if u.area<.8 or not u.intersects(l.buffer(.6)): continue
            c=[l.project(Point(q)) for q in u.exterior.coords];a,b=min(c)-(2.2 if w>4 else 1.2),max(c)+(2.2 if w>4 else 1.2)
            if b-a>70: continue
            s=substring(l,max(0,a),min(l.length,b))
            if s.geom_type!='LineString' or s.length<2 or any(v.distance(s)<.5 for v in items.get('tn') or []): continue
            if have is not None and have.contains(s.interpolate(.5,normalized=True)): 
                h=next(i for i,q in enumerate(B) if q.distance(s.interpolate(.5,normalized=True))<2);
                if B[h].length<s.length-1 and B[h].length<40: B[h]=s;cn['bridges made longer']+=1
                continue
            if u.area/w<.9 and w>4: cn['culverts']+=1;continue
            B.append(s);cn['new bridge rail' if rail else 'new bridge '+items['c']]+=1
            if not rail: items['bt']=list(items.get('bt') or [0]*(len(B)-1))+[BT.get(items['c'],0)]
            have=unary_union(B).buffer(1.5)
    items['br']=B
for r in RD:
    if not r.get('gone') and r['c'] not in('ghost','steps') and r['l'].length>3: span(LineString([c[:2] for c in r['l'].coords]),r['w'],r)
for r in W['rails']:
    if not r.get('gone'): span(LineString([c[:2] for c in r['l'].coords]),4.,r,True)
print(dict(cn))
# fences and hedges stop at the water; nothing grows in it; stones in the gully, rushes where it rises in a meadow
_UW=STRtree(pc);n0=len(PT);_hx=STRtree(hd);_dec={'rock','rocks','stone','pebbles','reed','tuft','fern','bush','shrub','spring','cattail','rush'};_bld=STRtree([b['g'] for b in BL])
_ok={'duck','boat','rowboat','lily','lotus','heron','fish','swan'}
PT[:]=[p for p in PT if not((p[0] in _dec and len(_hx.query(Point(p[1],p[2]),predicate='dwithin',distance=10))) or (p[0] not in _ok and len(_UW.query(Point(p[1],p[2]),predicate='dwithin',distance=1.3 if p[0] in('oak','birch','pine','fir','maple','olive','jpine','tree','palm') else .3)) and p[0] not in('grate','lamp','culv','xing','railcar','weir','mill','waterwheel')))];print('points taken out of the water',n0-len(PT))
Q=[]
for l in LN:
    if l['k'] in('fence','hedge','lowwall','mudwall','whitewall','tea') and len(_UW.query(l['l'],predicate='intersects')):
        d=l['l'].difference(unary_union([pc[int(i)] for i in _UW.query(l['l'],predicate='intersects')]).buffer(.5));Q+=[{**l,'l':u} for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>1.2]
    else: Q.append(l)
LN[:]=Q;hk=dict(HEAD);rs=random.Random(14);na=0
def put(kind,x,y,a,z):
    global na
    p=Point(x,y)
    if len(_bld.query(p,predicate='dwithin',distance=1.5)): return
    PT.append((kind,round(x,2),round(y,2),round(a,3),round(z,2)));na+=1
def along9(P,wd,m,kinds,s0,z0,z1):
    s=0
    while s<m:
        s+=rs.uniform(2.5,7);i=int(s/3)
        if i>=len(P)-2: break
        d=P[i+1]-P[i];d=d/(np.hypot(*d)+1e-6);g=rs.choice((-1,1));o=g*(wd[min(i,len(wd)-1)]/2+rs.uniform(.25,1.5));put(rs.choice(kinds),P[i][0]-d[1]*o,P[i][1]+d[0]*o,rs.uniform(0,6.28),rs.uniform(z0,z1))
for k,h in hk.items(): along9(LP[k],WI[k],90 if h=='up' else 130,('rock','rock','tuft') if h=='up' else ('reed','reed','tuft'),0,.35,.8)
for k,r in RILL: P=res(r.coords);along9(P,np.ones(len(P))*.6,min(60,r.length),('rock','tuft'),0,.3,.6)
print('stones and rushes',na)
