# 二次元画法：把 leaf.py / star.py 搭好的场景交给 anime.py 画。ANP = 光和颜色，ANH = 最后的手工
import sys,importlib.util
sys.path.insert(0,'/tmp/an/an')
_s=open('/tmp/an/an/anime_st.py').read()
def _r(a,b):
    global _s
    assert a in _s,a;_s=_s.replace(a,b,1)
_r("    # 空气\n","    if G.get('hook1'):c,I=G['hook1'](locals())\n    # 空气\n")
_r("    # 河和池塘","    if G.get('hook2'):base=G['hook2'](locals())\n    # 河和池塘")
_r("    c=np.clip(c,0,1);c=c+(.10*","    if G.get('hook3'):c=G['hook3'](locals())\n    c=np.clip(c,0,1);c=c+(.10*")
_r("I=np.round(","I0=np.round(");_r(".astype(int);al=",".astype(int);I=np.where(np.isin(I0,(10,11)),7,I0);al=")
_r("np.minimum(lamp,2.2)[...,None]","(P['knee']*(1-np.exp(-lamp/P['knee'])) if P.get('knee') else np.minimum(lamp,2.2))[...,None]")
open('/tmp/an/an/anime_w.py','w').write(_s)
import anime_w as AN
from anime_w import hx,mix,ss,samp,T1,T2,gf,mc
IDX={'leafm':1,'soilgrass':5,'glass':3,'frost':9,'emit':4,'glow':4,'asphN':10,'asphalt':10,'slabN':10,'far':11}
def an_mats():
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        t=m.node_tree;b=t.nodes.get('Principled BSDF');o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None);k=m.name.split('.')[0]
        m.pass_index=IDX.get(k,7)
        if k in('glass','frost'):
            d=t.nodes.new('ShaderNodeBsdfDiffuse');t.links.new(d.outputs[0],o.inputs[0]);continue
        if not b or not o:continue
        d=t.nodes.new('ShaderNodeBsdfDiffuse');s=b.inputs['Base Color']
        if s.links:t.links.new(s.links[0].from_socket,d.inputs[0])
        else:d.inputs[0].default_value=s.default_value
        e=b.inputs['Emission Color'];st=b.inputs['Emission Strength'].default_value;out=d.outputs[0]
        if st>0 and (e.links or max(e.default_value[:3])>0):
            q=t.nodes.new('ShaderNodeEmission');q.inputs[1].default_value=st;m.pass_index=4
            if e.links:t.links.new(e.links[0].from_socket,q.inputs[0])
            else:q.inputs[0].default_value=e.default_value
            out=q.outputs[0]
        t.links.new(out,o.inputs[0])
    g=None
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.startswith('grass'):
            if g is None:g=o.data.materials[0].copy();g.pass_index=8
            o.data.materials[0]=g
def an_go(out,P,spp,hooks,wd=2400):
    an_mats();h=int(wd*H0/W0);lens=36*(h/2)/math.tan(math.radians(31))/wd;cam=(0.,0.,1.65);tgt=(AT[0],-AT[1],AT[2]);P.setdefault('size',(wd,h))
    for l in bpy.data.lights:
        if l.type!='SUN':r=max(l.color[0]*.2126+l.color[1]*.7152,.1);l.energy*=P.get('lampe',1.)*r/.75;l.color=(1.,.6,0.)
    class C:pass
    C.A=P;G=dict(C=C,**hooks);gl=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in('glass','frost')]
    kc=AN.comp;box_={}
    def grab(q,*a):
        K=lambda n:next(v for k,v in q.items() if k.lower().endswith(n.lower()))
        i=next((np.round(v) for k,v in q.items() if 'IndexMA' in k or 'Material Index' in k));box_['i']=i;box_['p']=np.stack([K(f'Position.{c}') for c in'XYZ'],-1)*[1,-1,1];box_['n']=np.stack([K(f'Normal.{c}') for c in'XYZ'],-1)*[1,-1,1]
    ng=[o.name for o in gl]
    AN.comp=grab;AN.render(out,cam,tgt,lens,wd,h,1,0,G);AN.comp=kc
    hid=[(o,o.hide_render) for o in gl]
    for o in gl:o.hide_render=True
    G['GL']=box_
    for l in [l for l in bpy.data.objects if l.type=='LIGHT' and l.data.type=='SUN']:bpy.data.objects.remove(l)
    np.savez(out[:-4]+'_gl.npz',**box_);AN.render(out,cam,tgt,lens,wd,h,spp,0,G)
def an_re(out,P,hooks,wd=2400):
    h=int(wd*H0/W0);lens=36*(h/2)/math.tan(math.radians(31))/wd;P.setdefault('size',(wd,h))
    class C:pass
    C.A=P;z=np.load(out[:-4]+'.npz');g=np.load(out[:-4]+'_gl.npz');G=dict(C=C,GL={k:g[k] for k in g.files},**hooks);a,b=[math.radians(v) for v in P['sun']];AN.comp({k:z[k] for k in z.files},out,(0.,0.,1.65),(AT[0],-AT[1],AT[2]),lens,wd,h,(math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)),G)
def glassover(L,sky=('#6f93bd','#cfe6f4'),k=.30,st=.16,warm=None):
    """玻璃：后面的房间看得见，上面淡淡一层天光和两道斜的亮线"""
    c,g=L['c'],L['G']['GL'];I=g['i'];p=g['p'];m=(I==3)|(I==9);gy=np.mod(p[...,2]*.9+(p[...,0]+p[...,1])*.7,1.9)/1.9;t=mix(np.broadcast_to(hx(sky[0]),c.shape),hx(sky[1]),ss(0,1,np.mod(p[...,2],2.6)/2.6));kk=np.where(I==9,.42,k)*m
    if warm:c=np.where((I==3)[...,None],c*np.array(warm),c)
    c=mix(c,t,kk);s=((np.abs(gy-.45)<.10)|(np.abs(gy-.62)<.03))*m*st;return c+s[...,None]

def reflect(L,base,wet,rough,K=8,amp=1.,step=2,seed=1):
    """湿的路：一步一步找倒影，粗糙的方向顺着视线，所以灯和招牌拉成长条。wet=0..1，rough=斜率的散开"""
    w,h,al,Po,V,sky=[L[k] for k in('w','h','al','Po','V','sky')];cam=np.array(L['cam'],float);F,Rr,U,fl=[L[k] for k in('F','Rr','U','fl')];m=wet>.01;b=np.zeros((h,w),bool);b[::step,::step]=1;yy,xx=np.nonzero(m&b);p0=Po[yy,xx];v=V[yy,xx];R=np.random.RandomState(seed);zb=np.where(al>.5,(Po-cam)@F,1e9);acc=np.zeros((len(yy),3));hv=v.copy();hv[:,2]=0;hv/=np.linalg.norm(hv,axis=1)[:,None]
    n1=samp(T1,p0[:,0]*.11,p0[:,1]*.11);hi=base.max(-1);boost=base*(1+1.6*ss(.72,1.,hi))[...,None]
    def pj(q):d=np.maximum(q@F,.05);return w/2+fl*(q@Rr)/d,h/2-fl*(q@U)/d,d
    for k in range(K):
        a=((k+.5)/K*2-1);a=a*abs(a)**.3*rough[yy,xx]*1.6+R.normal(0,.004,len(yy));n=np.array([0,0,1.])+hv*(a+.006*n1)[:,None];n[:,:2]+=R.normal(0,.0025,(len(yy),2));n/=np.linalg.norm(n,axis=1)[:,None];r=v-2*(v*n).sum(1)[:,None]*n;r[:,2]=np.maximum(r[:,2],.004);col=np.zeros((len(yy),3));got=np.zeros(len(yy),bool);act=np.arange(len(yy));t=.15
        for i in range(70):
            st=t*.085+.08;t+=st;sx,sy,dd=pj(p0[act]+r[act]*t-cam);ix=np.round(sx).astype(int);iy=np.round(sy).astype(int);ins=(ix>=0)&(ix<w)&(iy>=0)&(iy<h);z=np.where(ins,zb[np.clip(iy,0,h-1),np.clip(ix,0,w-1)],1e9);hit=ins&(dd>z)&(dd-z<st*1.6+.5);col[act[hit]]=boost[iy[hit],ix[hit]];got[act[hit]]=True;act=act[~hit]
            if not len(act) or t>260:break
        sx,sy,_=pj(r);sc_=sky[np.clip(np.round(sy).astype(int),0,int(min(h-1,max(1,L['yh']-2)))),np.clip(np.round(sx).astype(int),0,w-1)];acc+=np.where(got[:,None],col,sc_*.8)
    acc/=K;hh,ww=(h+step-1)//step,(w+step-1)//step;im=np.zeros((hh,ww,3));wt=np.zeros((hh,ww));im[yy//step,xx//step]=acc;wt[yy//step,xx//step]=1;g=lambda q:gf(q,[3.2*h/1500,.8]);den=np.maximum(g(wt),1e-3);im=np.stack([g(im[...,i])/den for i in range(3)],-1);from PIL import Image as I_;im=np.stack([np.asarray(I_.fromarray(im[...,i].astype('f')).resize((ww*step,hh*step),I_.BILINEAR))[:h,:w] for i in range(3)],-1)
    fr=np.clip(.10+.90*(1-np.clip(-V[...,2],0,1))**3.0,0,.85)*amp;k=(wet*fr)[...,None];return base*(1-.45*wet[...,None])*(1-k*.55)+im*k
def nightwin(L,c,col=('#ffd08a','#ffbf70','#ffe2b0','#cfe0d8'),p=.27):
    """很远的楼：窗格直接画上去"""
    I=L['I0'];Po,N=L['Po'],L['N'];m=(I==11)&(np.abs(N[...,2])<.3);u=np.where(np.abs(N[...,0])>np.abs(N[...,1]),Po[...,1],Po[...,0]);a,b=u/2.9,Po[...,2]/3.1;ia,ib=np.floor(a),np.floor(b);fa,fb=a-ia,b-ib;w_=(fa>.24)&(fa<.76)&(fb>.28)&(fb<.80);h_=np.mod(np.sin(ia*127.1+ib*311.7+np.floor(Po[...,0]/25)*74.7)*43758.5453,1);on=m&w_&(h_<p);cc=np.array([hx(q) for q in col])[(np.mod(h_*977,1)*len(col)).astype(int)]*(.55+.45*np.mod(h_*331,1))[...,None];c=np.where((m&w_)[...,None],c*.72,c);return np.where(on[...,None],cc,c)
def stars(L,sky,n=260,seed=4):
    r=np.random.default_rng(seed);h,w=sky.shape[:2];s=np.zeros((h,w))
    for _ in range(n):
        x,y=r.integers(3,w-3),int(h*.55*r.random()**1.3)+3;b=r.choice([.35,.6,1.2],p=[.62,.28,.10]);s[y-1:y+2,x-1:x+2]+=b*np.array([[.15,.5,.15],[.5,1,.5],[.15,.5,.15]])
    return sky+s[...,None]*np.array([.85,.95,1.])
