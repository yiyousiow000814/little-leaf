# the natural ground before anything is laid into it (exec'd in terrain.py): a brook only runs down, and no hollow without a way out for the water, unless a lake lies in it or it is a wide desert basin
from skimage.morphology import reconstruction as _rec
from skimage.measure import label as _lb2,regionprops as _rp
def _iso(g,w=None):                                       # best line that never rises (pool adjacent violators)
    v=[];n=[]
    for q in g:
        v.append(float(q));n.append(1)
        while len(v)>1 and v[-2]<v[-1]: a=(v[-2]*n[-2]+v[-1]*n[-1])/(n[-2]+n[-1]);n[-2]+=n[-1];v[-2]=a;v.pop();n.pop()
    return np.repeat(v,n)
_cap=np.full(H0.shape,1e4,np.float32)                      # the ground never rises above a track or the motorway that was planned here
def _capline(P,Z):
    for (x,y),v in zip(P,Z): i,j=ij(x,y);_cap[i,j]=min(_cap[i,j],v)
for r in rails:
    if 'vz' in r: _capline([r['l'].interpolate(s).coords[0] for s in r['vs']],np.asarray(r['vz'])-.4)
_hz=W['hwy']['z'];_hs=np.linspace(0,W['hwy']['l'].length,len(_hz))
for s in np.arange(0,W['hwy']['l'].length,6): _capline([W['hwy']['l'].interpolate(s).coords[0]],[float(np.interp(s,_hs,_hz))-1.])
_dc,_ic=ndi.distance_transform_edt(_cap>9e3,return_indices=True);_capf=_cap[_ic[0],_ic[1]]+np.maximum(0,_dc*C-14)*.22;_capf=np.where(_dc*C<14,_capf,_capf)
_wat=(rast([g for g in RIVS for g in getattr(g,'geoms',[g])]+list(getattr(LAKES,'geoms',[LAKES])))>0)|sea
def _fill():
    s=np.where(_wat,H0,H0.max()+1);s[0]=H0[0];s[-1]=H0[-1];s[:,0]=H0[:,0];s[:,-1]=H0[:,-1];f=_rec(s,H0,method='erosion').astype(np.float32);d=f-H0;return f,d
def _brooks():
    global H0
    A=np.zeros(H0.shape,np.float32);B=np.zeros(H0.shape,np.float32);n=0;m=0.
    for l in lines:
        if l['k'] not in('brook','stream','rill','canal','ditch') or l['l'].length<40: continue
        s,P=pstep(l['l'],6.);g=samp(H0,P);a=_iso(g);b=_iso(g[::-1])[::-1];z=a if np.abs(a-g).max()<=np.abs(b-g).max()+3 or l['k'] in('brook','stream') and g[0]>=g[-1]-4 else b;d=np.clip(z-g,-18,18)
        if np.abs(d).max()<1.2: continue
        n+=1;m=max(m,float(np.abs(d).max()))
        for (x,y),v in zip(P,d): i,j=ij(x,y);A[i,j]+=v;B[i,j]+=1
    k=2.2+0*C;a=ndi.gaussian_filter(A,k);b=ndi.gaussian_filter(B,k);t=ndi.gaussian_filter(np.minimum(B,1),k);f=np.where(b>1e-7,a/np.maximum(b,1e-7),0);w=np.clip(t/(.16),0,1)
    H0=np.where(_wat,H0,np.minimum(H0+f*w,np.maximum(H0,_capf))).astype(np.float32);return n,round(m,1)
print('brooks that climbed',_brooks())
_f,_d=_fill();_L=_lb2(_d>6);_k=0
for q in _rp(_L,intensity_image=_d):
    a=q.area*C*C/1e4;y,x=q.centroid
    if q.area<8: continue
    if a>45: print('left as a basin without outlet',round(x*C),round(y*C),round(a),'ha deep',round(float(q.max_intensity)));_d[(_L==q.label)]=0;continue
    _k+=1
_m=np.isin(_L,[q.label for q in _rp(_L) if q.area*C*C/1e4<=45 and q.area>=8]);_t=np.where(_m,_f-2.5*(1-np.exp(-_d/8)),H0);_g=ndi.gaussian_filter(np.where(_m,_t-H0,0),1.6);_v0=int((_g>3).sum())
H0=np.where(_wat,H0,np.minimum(H0+np.maximum(0,_g),np.maximum(H0,_capf))).astype(np.float32);print('hollows filled',_k,'cells raised over 3 m',_v0,'brooks again',_brooks(),_brooks());_f,_d=_fill();_L=_lb2(_d>14);print('hollows left',[(round(q.centroid[1]*C),round(q.centroid[0]*C),round(q.area*C*C/1e4,1),round(float(q.max_intensity))) for q in _rp(_L,intensity_image=_d) if q.area>200])
