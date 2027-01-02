# 雾泉乡：照 spec.json 画外面（放在 /tmp/t 旁边跑，CFG=chwu）
import sys as _s,json as _j,os as _o,math
exec(open('/tmp/t/c_雾泉乡.py').read())
from gx import two,lam
from fang import face_,B
SP=_j.load(open('/tmp/w/spec.json'));VWN=_s.argv[2] if len(_s.argv)>2 else '';CAMS=_j.load(open(_o.environ['CAMS'])) if _o.environ.get('CAMS') else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);KIND[k_]=dict(sun=tuple(v_['sun']))
if VWN in KIND:A.update(KIND[VWN])
if VWN in CAMS:P['rel']=1
CLR=CAMS.get(VWN)
CK={'#e0773a':'nk0','#2f7f8a':'nk1','#b8443c':'nk2'};SHN={'#8d7c7a':'sh0','#7d7078':'sh1','#97857a':'sh2'}
def HOUSE(E,q):
    s=SP.get(str(q['id']))
    if q['kind']=='footbridge':return
    if s is None or not q['main']:return None
    if CLR and s['号'] not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx);h_=math.hypot(q['w'],q['d'])/2
        if -h_-2<p<n-5 and o<h_*.8+max(p,0)*.75:return
    P0=s['位置'];ox,oy=P['org'];a=math.atan2(P0['往右'][1],P0['往右'][0]);w,d=s['宽'],s['深'];hw,hd=w/2,d/2;x,y=P0['门面正中'][0]-ox+P0['往屋里'][0]*hd,P0['门面正中'][1]-oy+P0['往屋里'][1]*hd;z0=P0['一楼地板海拔']+.02
    f=E['Fr'](x,y,a,z0);X=s['外观'];NI=E['NIGHT'];D=E['dc'](x,y);near=D<60;mid=D<200;sd=s['编号'];R=random.Random(sd);ro=X['屋顶'];lit=lambda p:R.random()<p;old=sd==252
    L=lambda u,v,z=0:(u,hd-v,z)
    def roof(cx,cv,rw,rd,z,rise,ru,o,o2,k):                  # 两面坡木片顶
        g=E['Fr'](*f(cx,hd-cv,0)[:2],a,z0);A_=(rd if ru else rw)/2;o2=o2 or o*.8;wu.sroof(E,g,rw,rd,z,ru,rise/A_/2,o,k,near,mid)
    def steps():
        t=X.get('门前') or {};n=t.get('台阶') or 0
        if n:
            c=X['门']['中'] if X.get('门') else [0,0];h=t['每级高'];e=c[1]-.2 if X.get('门') else .0
            for i in range(n):f.box('bal',c[0]-1.6,hd-e+(0 if i else -.2),-2.2-h*n,c[0]+1.6,hd-e+.28*(i+1),-h*i-.02)
    if sd==13422:
        f.cyl('bal',(0,0,-2),(0,0,.2),5.3,26);f.cyl('cu1',(0,0,0),(0,0,6.5),5,30);[f.cyl('wl0',(0,0,z),(0,0,z+.22),5.08,30) for z in(.6,3.1,5.8)]
        for (r1,h1),(r2,h2) in zip([(5.1,0),(4.4,.6),(3,1.0),(1.4,1.2)],[(4.4,.6),(3,1.0),(1.4,1.2),(.1,1.25)]):
            for i in range(28):b,c=i*math.tau/28,(i+1)*math.tau/28;two(f,'cu1',[(r1*math.cos(b),r1*math.sin(b),6.5+h1),(r1*math.cos(c),r1*math.sin(c),6.5+h1),(r2*math.cos(c),r2*math.sin(c),6.5+h2),(r2*math.cos(b),r2*math.sin(b),6.5+h2)])
        for e in(-.28,.28):f.cyl('wl0',(e,5.2,0),(e,5.2,7.2),.05,5)
        for i in range(22):f.cyl('wl0',(-.28,5.2,.3+i*.32),(.28,5.2,.3+i*.32),.03,4)
        return
    if not X.get('墙'):
        for c in X.get('柱') or []:u,v=c['中'];f.cyl('wl0',L(u,v,-.6),L(u,v,c.get('高') or ro.get('檐口') or 2.7),.1,7)
        f.box('bal',-hw-.1,-hd-.1,-1.5,hw+.1,hd+.1,.0);z=ro.get('檐口')
        if ro['形']=='单坡':
            o=ro.get('出檐',.3);A_=[(-hw-o,hd+o,ro['前檐']),(hw+o,hd+o,ro['前檐']),(hw+o,-hd-o,ro['后檐']),(-hw-o,-hd-o,ro['后檐'])];two(f,'sh1',[(a_,b,c+.14) for a_,b,c in A_]);two(f,'wl1',A_);[two(f,'wl0',[A_[i],A_[(i+1)%4],(*A_[(i+1)%4][:2],A_[(i+1)%4][2]+.14),(*A_[i][:2],A_[i][2]+.14)]) for i in range(4)]
        elif '尖' in ro['形'] or ro['形']=='圆顶':
            o=ro.get('出檐',.4);C_=[(-hw-o,-hd-o,z),(hw+o,-hd-o,z),(hw+o,hd+o,z),(-hw-o,hd+o,z)] if '尖' in ro['形'] else [(math.cos(t*math.tau/20)*(hw+.3),math.sin(t*math.tau/20)*(hd+.3),z) for t in range(20)];n=len(C_)
            K=[(1,0),(.05,1)] if '尖' in ro['形'] else [(math.cos(t),math.sin(t)) for t in(0,.4,.8,1.2,1.5)]
            for (r1,h1),(r2,h2) in zip(K,K[1:]):
                for i in range(n):p,q_=C_[i],C_[(i+1)%n];two(f,'sh0' if '尖' in ro['形'] else 'cu1',[(p[0]*r1,p[1]*r1,z+ro['升高']*h1),(q_[0]*r1,q_[1]*r1,z+ro['升高']*h1),(q_[0]*r2,q_[1]*r2,z+ro['升高']*h2),(p[0]*r2,p[1]*r2,z+ro['升高']*h2)])
        else:roof(0,hd,w,d,z,ro['升高'],w>d,ro.get('出檐',.4),0,sd)
        if X.get('门外泡脚池') or sd==13556:f.box('wl1',-hw+2,-.5,0,hw-2,.5,.42);f.box('tur',-hw+2.2,-.36,.3,hw-2.2,.36,.40)
        steps();return
    M=X['墙'];body='pla' if '#eadcc4' in M['料'] else 'wl1';HH=ro['檐口'];FL=s['里面']+(X.get('楼上') or []);bw=X.get('边屋') or [];wings=((X.get('后面的澡堂') or {}).get('边') or [])+[b['边'] for b in bw]
    yb=[]
    f.box('bal',-hw-.12,-hd-.12,-6,hw+.12,hd-.0,-.02)
    from shapely.geometry import Polygon,Point,box
    for k,F in enumerate(FL):
        lo=F['底'];hi=FL[k+1]['底'] if k+1<len(FL) else HH;PG=Polygon(F['里面的边']).buffer(.2,join_style=2)
        for wg in wings:PG=PG.difference(box(wg[0]-(.5 if not bw else 0),wg[1]+.05,wg[2]+(.5 if not bw else 0),wg[3]+1))
        if PG.geom_type!='Polygon':PG=max(PG.geoms,key=lambda g_:g_.area)
        C_=list(PG.exterior.coords);m='wl2' if k==0 and len(FL)>1 and body!='pla' or k==0 and '一楼' in M else body
        for p,q_ in zip(C_,C_[1:]):
            l=math.dist(p,q_)
            if l<.05:continue
            two(f,m,[L(*p,lo-(.3 if k==0 else 0)),L(*q_,lo-(.3 if k==0 else 0)),L(*q_,hi),L(*p,hi)]);n=max(1,round(l/2.6))
            for i in range(n+1):u,v=p[0]+(q_[0]-p[0])*i/n,p[1]+(q_[1]-p[1])*i/n;f.cyl('wl0',L(u,v,lo),L(u,v,hi),.09,5)
            f.cyl('wl0',L(*p,hi-.1),L(*q_,hi-.1),.1,4);f.cyl('wl0',L(*p,lo+.05),L(*q_,lo+.05),.08,4)
        for c in F['窗']:
            u,v=c['中'];b=math.radians(c['朝']);nx,ny=math.cos(b),math.sin(b);p=f(*L(u+nx*.2,v+ny*.2));g=E['Fr'](p[0],p[1],a-b-math.pi/2,z0+lo+c['底']);r,h=c['宽']/2,c['高'];on=(lit(.68) if not old else 0);gm=('gloP' if on else 'gls0') if NI else ('paper' if lit(.8) else 'gls0')
            if '木板' in c['样']:
                g.box('wl0',-r-.08,-.02,-.08,r+.08,.05,h+.08);n=max(2,round(r*2/.35));q0=k==2 and abs(u)<4 and u<-1
                for i in range(n):
                    if q0 and i%2:g.box('gls0',-r+2*r*i/n,0,0,-r+2*r*(i+1)/n,.05,h);continue
                    g.box('wl1' if (i+sd)%3 else 'bal',-r+2*r*i/n+.015,0,0,-r+2*r*(i+1)/n-.015,.09,h)
                g.box('wl0',-r,.09,h*.25,r,.13,h*.32);g.box('wl0',-r,.09,h*.7,r,.13,h*.77);continue
            if not NI and '雾' in c['样']:gm='paper'
            g.box('wl0',-r-.08,-.02,-.08,r+.08,.05,h+.08);g.box(gm,-r,0,0,r,.07,h);n=max(1,round(c['宽']/.9))
            for i in range(n+1):t=-r+2*r*i/n;g.box('wl0',t-.04,0,0,t+.04,.12,h)
            if near or D<80:
                m_=max(2,round(c['宽']/.3));[g.box('wl2',-r+2*r*i/m_-.012,.05,0,-r+2*r*i/m_+.012,.09,h) for i in range(1,m_)];m_=max(2,round(h/.4));[g.box('wl2',-r,.05,h*i/m_-.012,r,.09,h*i/m_+.012) for i in range(1,m_)]
            if c['样']=='落地的纸门':g.box('wl1',-r,.03,0,r,.1,.32)
            if old and lit(.25):g.box('thd',-r*.5,.06,h*.4,r*.1,.1,h*.8)
    G=X.get('廊') or [];cols=M.get('柱') or []
    for k,g_ in enumerate(G):
        F=FL[k] if k<len(FL) else None
        if not F or not g_.get('深'):continue
        dp=g_['深'];lo=F['底'];hi=FL[k+1]['底'] if k+1<len(FL) else HH;f.box('wl1',-hw,hd-dp-.02,lo-.16,hw,hd,lo-.01);f.box('wl0',-hw-.05,hd-.1,lo-.2,hw+.05,hd+.03,lo+.02)
        for t in cols or [-hw+.12,hw-.12]:f.cyl('wl0',(t,hd-.1,lo-(1.6 if k==0 else 0)),(t,hd-.1,hi),.1 if k==0 else .07,6)
        if g_.get('栏杆高'):wu.rail(f,-hw,hw,hd-.03,lo,mid,R,0 if old else .16)
        for e in(-1,1):
            if k:f.box('wl0',e*hw-.04,hd-dp,lo+.92,e*hw+.04,hd,lo+1.0)
        if hi<HH+.1:f.box('wl0',-hw,hd-.22,hi-.22,hw,hd,hi-.05)
    dr=X.get('门')
    if dr:
        u,v=dr['中'];r,h=dr['宽']/2,dr['高'];g=E['Fr'](*f(*L(u,v-.2))[:2],a,z0);B_=lambda m,*q_:g.box(m,*q_);B_('wl0',-r-.12,-.02,0,r+.12,.06,h+.12);B_('gloP' if NI and not old else 'paper' if not old else 'gls0',-r,0,.5,r,.08,h);B_('wl1',-r,0,0,r,.1,.5);[B_('wl0',-r+2*r*i/4-.035,.03,0,-r+2*r*i/4+.035,.13,h) for i in range(5)];[B_('wl2',-r,.05,.5+(h-.5)*i/4-.015,r,.11,.5+(h-.5)*i/4+.015) for i in range(1,4)]
        ck=next((n for c,n in CK.items() if c in dr.get('说明','')),['nk0','nk1','nk2'][sd%3])
        for j in range(5):
            if old and j not in(0,3):continue
            c=-r-.1+(2*r+.2)*j/5;two(g,ck,[(c+.02,.3,h+.05),(c+(2*r+.2)/5-.02,.3,h+.05),(c+(2*r+.2)/5-.03,.36,h-.95),(c+.03,.36,h-.95)])
        g.cyl('wl0',(-r-.2,.3,h+.08),(r+.2,.3,h+.08),.04,5)
    steps()
    if G and len(FL)>1:z=FL[1]['底']-.12;two(f,SHN.get(ro.get('料'),'sh0'),[(-hw-.3,hd+.9,z-.42),(hw+.3,hd+.9,z-.42),(hw+.3,hd-.05,z+.02),(-hw-.3,hd-.05,z+.02)]);f.box('wl0',-hw-.3,hd+.86,z-.55,hw+.3,hd+.94,z-.4)
    ru=ro.get('屋脊','左右' if w>d else '前后')!='前后';v0=min(p[1] for p in s['外边']);k_=list(SHN).index(ro['料']) if ro.get('料') in SHN else sd%3
    main=max((p[1] for p in s['外边']),default=d)
    roof(0,hd,w,d,HH,ro['升高'],ru,ro.get('出檐',1),ro.get('侧面出檐'),k_)
    for x0,y0,x1,y1 in wings:
        h=3.2;y0=max(y0,d-.2) if not bw else y0;f.box('wl1',x0,hd-y1,-3,x1,hd-y0,h);g=E['Fr'](*f(*L((x0+x1)/2,(y0+y1)/2))[:2],a,z0);W_,D_=x1-x0,y1-y0;ru2=W_>D_;wu.sroof(E,g,W_,D_,h,ru2,1.4/min(W_,D_),.6,k_,near,mid)
        if bw:continue
        l=max(W_,D_)*.3;(g.box('wl0',-l,-.45,h+1.2,l,.45,h+2.0),g.box('thd',-l+.1,-.47,h+1.45,l-.1,.47,h+1.85),g.box(f'sh{k_}',-l-.3,-.75,h+2.0,l+.3,.75,h+2.12)) if ru2 else (g.box('wl0',-.45,-l,h+1.2,.45,l,h+2.0),g.box('thd',-.47,-l+.1,h+1.45,.47,l-.1,h+1.85),g.box(f'sh{k_}',-.75,-l-.3,h+2.0,.75,l+.3,h+2.12))
        p=g(0,0,h+2.2);[anime.puff(p[0]+.3*i,p[1],p[2]+.6*i,.7+.5*i,.36-.06*i,SMK) for i in range(5)]
    T=X.get('汽楼')
    if T:
        u,v=T['中'];S_=anime.puff
        if old:anime.puff=lambda *a_,**k:None
        E_=E;g=f
        if T.get('歪'):
            t=math.radians(T['歪']['往右']);b0=T['从'];fr=f
            class Lean:
                def __call__(s_,a_,b=0,c=0):a_,c=(u+(a_-u)+(c-b0)*math.sin(t),c) if c>b0 else (a_,c);return fr(a_,b,c)
                def cyl(s_,m,p,q_,r,n=6,r2=None):k=lambda p:(p[0]+max(0,p[2]-b0)*math.sin(t),p[1],p[2]);return fr.cyl(m,k(p),k(q_),r,n) if r2 is None else fr.cyl(m,k(p),k(q_),r,n,r2)
                def quad(s_,m,P_,*a_):return fr.quad(m,[(p[0]+max(0,p[2]-b0)*math.sin(t),p[1],p[2]) for p in P_],*a_)
                def __getattr__(s_,n):return getattr(fr,n)
            g=Lean();top=T['塔顶']-1.2;rz=HH+ro['升高']+.3
            for e in(-1,1):f.cyl('bam',(u+(top-b0)*math.sin(t),hd-v,top),((e*hw*.92,0,rz) if ru else (0,e*hd*.92,rz)),.035,5)
        wu.tower(E,g,u,hd-v,T['从'],T['塔顶']-T['从'],T['宽'],sd if not old else sd*3,near or D<90,not old);anime.puff=S_
    if X.get('铜管') and T:
        e=1 if X['铜管']['在']=='右' else -1;vv=hd-T['中'][1]
        for j in(0,1):
            o=(j-.5)*.4;c='cu%d'%j;f.cyl(c,(e*(hw+.14),vv+o,-.4),(e*(hw+.14),vv+o,HH-.1),.085,7)
            for z in(1.4,4.2,7.0):
                if z<HH:f.cyl(c,(e*(hw+.14),vv+o,z),(e*(hw+.14),vv+o,z+.12),.13,7)
    if X.get('水垢'):
        for i in range(int(w/1.0)):
            if lit(.6):f.ball('tv%d'%R.randrange(2),(-hw+.5+i,hd+.04,R.uniform(-.5,-.15)),R.uniform(.25,.5),.5,7)
    t=X.get('门外泡脚池')
    if t:
        u,v=t['中'];w2,d2=t['宽']/2,t['深']/2;f.box('wl1',u-w2,hd-v-d2,0,u+w2,hd-v+d2,t['高']);f.box('tur',u-w2+.12,hd-v-d2+.1,t['高']-.1,u+w2-.12,hd-v+d2-.1,t['高']+.01);p=f(u,hd-v,.7);[anime.puff(p[0]+.15*i,p[1],p[2]+.45*i,.45+.25*i,.24-.05*i,SMK) for i in range(4)]
    if mid and G and len(FL)>1 and not old:
        for t in [(p+q_)/2 for p,q_ in zip(cols,cols[1:])]:
            if NI or lit(.55):f.cyl('gloP' if NI else 'paper',(t,hd-.5,2.3),(t,hd-.5,2.7),.16,9,.19);lam(E,f,(t,hd+.3,2.2),40,'#ffb066',near=75)
    if sd==17364:f.box('wl0',-.09,hd,5.0,.09,hd+1.3,5.2);f.cyl('bam',(0,hd+1.15,3.35),(0,hd+1.15,4.0),.42,12,.58);[f.ball('pl',(u,hd+1.15+v,4.1),.25,1.25,8) for u,v in((-.2,0),(.2,.05),(0,-.2),(0,.2))]
