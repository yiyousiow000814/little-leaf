# where rivers begin and where they meet (exec'd in wl.py after estuary.py): thin winding threads that gather, and side rivers that lean into the stream
from shapely.ops import substring
HEADS=[];CONF=[]
def _band(P,W): 
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.hypot(T[:,0],T[:,1])[:,None]+1e-9;N=np.stack([-T[:,1],T[:,0]],1);W=np.asarray(W)[:,None]/2
    g=Polygon(np.vstack([P+N*W,(P-N*W)[::-1]]));return g if g.is_valid else unary_union([LineString(P[i:i+2]).buffer(float(W[i,0]),quad_segs=3) for i in range(len(P)-1)])
def _chain(p): l=p if hasattr(p,'length') else LineString(p);return l
_RL=[LineString(p) for p,_ in WAT['rl']];_RW=[7,7,8,8,31,36,29,27,28,24,25,20,28];_RW[0]=18
for i in(0,1,2,3,4,6,7,8,10,11,12):
    l=_RL[i];w=w0h=_RW[i];D=min(l.length*.3,260+w*13)
    if i>=7:                                  # the head must end exactly as wide as the river it joins
        _a,_b,_c=l.interpolate(D-3),l.interpolate(D+3),l.interpolate(D);_d=math.hypot(_b.x-_a.x,_b.y-_a.y);_nx,_ny=-(_b.y-_a.y)/_d*60,(_b.x-_a.x)/_d*60;_x=RIVS[i].intersection(LineString([(_c.x-_nx,_c.y-_ny),(_c.x+_nx,_c.y+_ny)]));_x=[u for u in getattr(_x,'geoms',[_x]) if u.length>0]
        if _x:
            _wr=min(_x,key=lambda u:u.distance(_c)).length;print('river head',i,'plan',w,'real',round(_wr,1)) if __name__=='__main__' or 1 else 0
            if 2<_wr<w: w=_wr
    r=random.Random(900+i);ph=[r.uniform(0,6) for _ in range(4)]
    n=int(D/5);P=[];W=[]
    for k in range(n+1):
        t=k/n;s=t*D;p=l.interpolate(s);q=l.interpolate(s+4);a=math.atan2(q.y-p.y,q.x-p.x);e=min(1,(1-t)*3.2)*min(1,.35+t*3)
        o=e*(9+w*.35)*(math.sin(s/37+ph[0])+.6*math.sin(s/19+ph[1])+.3*math.sin(s/71+ph[2]));P.append((p.x-math.sin(a)*o,p.y+math.cos(a)*o))
        W.append(max(1.1,(1.1+(w-1.1)*t**1.25)*(1+.16*(1-t)*math.sin(s/13+ph[3]))))
    if i!=10: P,W=P[4 if i==0 else 2:],W[4 if i==0 else 2:]      # the brook from the hills (list114) already lies here: no stub beside it
    head=_band(P,W);keep=RIVS[i].difference(_flare(l,D-1,w*2.6,D+60,0,1,1)) if 0 else RIVS[i].difference(substring(l,0,D-1).buffer(w0h*1.2+4,cap_style=2)).difference(Point(l.coords[0]).buffer(w0h*2+4))
    RIVS[i]=max(_ps(unary_union([keep,head]).buffer(.6).buffer(-.6)),key=lambda g:g.area) if (_ps:=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon']) else 0
    HEADS.append(dict(i=i,p=P,w=w,D=D))
for i,j in((1,6),(2,4),(6,0),(7,5)):      # side river i runs into river j
    if j==5: continue
    M=_RL[j];l=_RL[i];w=_RW[i];wj=70 if j==0 else _RW[j];d=[M.distance(l.interpolate(s)) for s in np.arange(0,l.length,6)];k=next((k for k,v in enumerate(d) if v<wj*.5+w*1.6+22),len(d)-1);s0=k*6;a=l.interpolate(max(0,s0-5));b=l.interpolate(s0);u=np.array([b.x-a.x,b.y-a.y]);u/=np.hypot(*u)
    m=M.project(b)+w*1.1+wj*.55+18;e=M.interpolate(m);f=M.interpolate(m+5);v=np.array([f.x-e.x,f.y-e.y]);v/=np.hypot(*v);wh=RIVS[j].intersection(LineString([(e.x-v[1]*150,e.y+v[0]*150),(e.x+v[1]*150,e.y-v[0]*150)]));wh=min((g for g in getattr(wh,'geoms',[wh])),key=lambda g:g.distance(e)).length
    sg=1 if (b.x-e.x)*-v[1]+(b.y-e.y)*v[0]>0 else -1;E_=np.array([e.x-v[1]*sg*wh*.12,e.y+v[0]*sg*wh*.12]);B=np.array([b.x,b.y]);L=np.hypot(*(E_-B));C1=B+u*L*.4;C2=E_-v*L*.42+np.array([-v[1]*sg,v[0]*sg])*L*.10
    T=np.linspace(0,1,24)[:,None];Q=(1-T)**3*B+3*(1-T)**2*T*C1+3*(1-T)*T*T*C2+T**3*E_;tail=_band(np.vstack([[a.x,a.y],Q]),np.r_[w,w*(1+.45*(np.linspace(0,1,24)**2))])
    keep=RIVS[i].difference(substring(l,s0,l.length).buffer(w*.9+3,cap_style=2)).difference(Point(l.coords[-1]).buffer(w*1.5+4));RIVS[i]=max(_ps(unary_union([keep,tail]).buffer(.5).buffer(-.5)),key=lambda g:g.area)
    z=Point(E_).buffer(wh*.5+w*2.6+20);c=unary_union([RIVS[i],RIVS[j]]).intersection(z.buffer(60));c=c.buffer(w*1.1).buffer(-w*1.1).intersection(z);RIVS[j]=max(_ps(unary_union([RIVS[j],c]).buffer(.3).buffer(-.3)),key=lambda g:g.area);CONF.append((float(E_[0]),float(E_[1]),math.atan2(v[1],v[0]),sg,wh,w,i,j))
for zx,zy,zr,r in((7948,6240,70,24),(7790,6640,60,20),(10012,8040,70,20),(10012,8390,70,20),(7843,7372,85,26)):   # smooth the hand-made joints of the town reach
    z=Point(zx,zy).buffer(zr);s=RIVS[0].intersection(z.buffer(90)).buffer(-r).buffer(2*r).buffer(-r).intersection(z);RIVS[0]=max(_ps(unary_union([RIVS[0].difference(z.buffer(-.5)),s]).buffer(.4).buffer(-.4)),key=lambda g:g.area)
