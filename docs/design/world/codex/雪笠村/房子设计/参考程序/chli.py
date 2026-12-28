# 雪笠村：照 spec.json 画外面（放在 /tmp/t 旁边跑，CFG=chli）
import sys as _s,json as _j,os as _o,math
import xue_li;_s.modules['xue']=xue_li
exec(open('/tmp/t/c_雪笠村.py').read())
from gx import two,lam
_old=HOUSE;SP=_j.load(open('/tmp/r/li/spec.json'));VWN=_s.argv[2] if len(_s.argv)>2 else '';CAMS=_j.load(open(_o.environ['CAMS'])) if _o.environ.get('CAMS') else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);KIND[k_]=dict(sun=tuple(v_['sun']))
if VWN in KIND:A.update(KIND[VWN])
if VWN in CAMS:P['rel']=1
CLR=CAMS.get(VWN);WG={}
def HOUSE(E,q):
    k=str(q['id'])
    if not q['main']:
        c=[s for n,s in SP.items() if n==k+'b'];
        if not c:return _old(E,q)
        k+='b'
    s=SP.get(k)
    if s is None:return _old(E,q)
    if CLR and s['号'] not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx);hd=math.hypot(q['w'],q['d'])/2
        if -hd-2<p<n-5 and o<hd*.8+max(p,0)*.75:return
    P0=s['位置'];ox,oy=P['org'];a=math.atan2(P0['往右'][1],P0['往右'][0]);W_,D_=s['宽'],s['深'];x,y=P0['门面正中'][0]-ox+P0['往屋里'][0]*D_/2,P0['门面正中'][1]-oy+P0['往屋里'][1]*D_/2;q=dict(q,a=a,w=W_,d=D_,x=x,y=y,z=P0['一楼地板海拔'])
    if s['外观']['屋顶'].get('种子'):q['sd']=s['外观']['屋顶']['种子']
    _old(E,q);f=E['Fr'](x,y,a,q['z']+.02);NI=E['NIGHT']
    if s['外观'].get('墙') is None and q['w']*q['d']<8:
        r=s['外观']['屋顶'];hw,hd=W_/2,D_/2
        for u in(-hw+.1,hw-.1):f.cyl('wl0',(u,hd-.1,-.5),(u,hd-.1,r['前檐']),.07,6);f.cyl('wl0',(u,-hd+.1,-.5),(u,-hd+.1,r['后檐']),.07,6)
        o=.35;A_=[(-hw-o,hd+o,r['前檐']),(hw+o,hd+o,r['前檐']),(hw+o,-hd-o,r['后檐']),(-hw-o,-hd-o,r['后檐'])];S=[(u,v,z+.3) for u,v,z in A_];two(f,'th1',A_);two(f,'snw',S);[two(f,'th0' if i%2 else 'th1',[A_[i],A_[(i+1)%4],S[(i+1)%4],S[i]]) for i in range(4)];return
    for w in s['里面'][0]['窗']:
        if '矮窗' in w['样']:u,v=w['中'];g=E['Fr'](*f(u,D_/2-v,0)[:2],a-math.radians(w['朝'])-math.pi/2,f(0,0,w['底'])[2]);b,h=w['宽']/2,w['高'];g.box('wl0',-b-.08,.05,-.08,b+.08,.42,h+.08);g.box('gloP' if NI else 'gls0',-b,.1,0,b,.45,h);g.box('wl0',-.03,.1,0,.03,.47,h)
    n=s['外观'].get('门前',{}).get('台阶',0)
    if n>1:
        t=s['外观']['门前']['每级高'];hd=D_/2*.93
        for i in range(n):f.box('wl1',-1.2,hd,-1.4,1.2,hd+.5+.32*(n-1-i+1),-t*(n-1-i)-t+t-.0-(0 if 1 else 0) if 0 else -t*(i+1)+t if i else -.02) if 0 else f.box('wl1',-1.2,hd,-1.6,1.2,hd+.45+.32*i,-t*i-.02)
