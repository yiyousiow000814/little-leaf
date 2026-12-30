# 古树上的家和店：每一个尺寸都从 spec.json 来，只有这一段树皮是为了画图摆的
import os,json,sys
_v=next((a for a in sys.argv if a[0] in'古吊枝冠闭桥群'),'古远');_n={'古':'a','冠':'c','闭':'d','桥':'e','群':'f'}.get(_v[0],'b')
os.environ['CAMS']='/tmp/t/cams_gu.json'
exec(open('/tmp/t/chao.py').read().replace('/tmp/t/ao.json','/tmp/t/gu_%s.json'%_n).replace("setdefault('CAMS','/tmp/t/cams_ao.json')","setdefault('CAMS','/tmp/t/cams_gu.json')").replace("\nprep()\n","\nprep() if HO['屋'] else 0\n"))
from shapely.ops import unary_union
SG_={s['古树上']:s for s in json.load(open('/tmp/r/gu/spec.json')).values()}
_c=open('/tmp/t/chdi.py').read();exec(_c[_c.index('def planks('):_c.index('def hdi(')])
_mg=MATS
def MATS(E):
    _mg(E);E['mat']('vn','#7d7a4a',var=0.03);E['mat']('vlf0','#b9d67a',var=0);E['mat']('vlf1','#a3c868',var=0);E['mat']('vst','#8fa35a',var=0);m=E['mat'];c=set();l=set();[(c.update(s['外观']['墙色']),l.update(s['外观']['叶色'])) for s in SG_.values()];[m('nw'+x[1:],x,var=.04) for x in c];[m('nl'+x[1:],x,var=.03) for x in l];[m('gd'+x[1:],x) for v in list(TH.values())+[FRU] for x in v];m('brk0','#94805f',var=.02);m('brk1','#8a7556',var=.02)
def thing(E,t,p,a,w,d,h,R):        # 门前摆的东西；p(du,dv,z) 是贴着墙的小坐标
    c=E['cyl'];b=E['ball'];q=lambda m,x0,x1,y0,y1,z0,z1:[two(E,m,[p(*k) for k in F]) for F in(((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),((x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)),((x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)),((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)))];W=w/2;V=d/2
    if '布' in t and '藤' in t or '斗篷' in t or '一卷布' in t:
        [tube(E,'bk1',[p(e*W,0,0),p(e*W,0,h)],.045,5) for e in(-1,1)];tube(E,'vn',[p(-W,0,h-.02),p(0,0,h-.1),p(W,0,h-.02)],.02,4);[two(E,m,[p(x,.01,h-.08),p(x+.42,.01,h-.1),p(x+.4,.05,h-.85),p(x+.03,.05,h-.8)]) for x,m in((-W+.12,'paper'),(-.2,'th3'),(W-.55,'nor3')) if x+.42<W]
    elif '盆' in t and '花' not in t or '桶' in t or '木桩' in t:c('rs0' if '石' in t else 'wv1',p(0,0,0),p(0,0,h),W*.9,14,W*1.0);c('gloL' if 0 else 'wv0',p(0,0,h-.03),p(0,0,h+.005),W*.75,12)
    elif '枯枝' in t or '弯枝' in t:[c('bk%d'%(k%2),p(-W+.03*k,-V+.09+(k%4)*.1,.08+.13*(k//4)),p(W-.04*k,-V+.09+(k%4)*.1,.08+.13*(k//4)),.055,7) for k in range(14)]
    elif '蘑菇的旧' in t:c('bk0',p(-W,0,.18),p(W,0,.2),.18,9);[(c('mst',p(x,.05,.3),p(x,.08,.42),.03,6),b('cap',p(x,.08,.43),.09,.5,9)) for x in(-.35,-.2,.05,.3,.42)]
    elif '花盆' in t or '槽' in t or '苗' in t:q('wv1',-W,W,-V,V,0,h*.6);[jing.fern(E,*p(x,0,h*.55),.34+.1*R.random(),int(x*9),True) for x in np.arange(-W+.12,W,.27)]
    elif '梯' in t:[tube(E,'bk1',[p(e*W*.8,V,0),p(e*W*.7,-V,h)],.04,5) for e in(-1,1)];[tube(E,'bk1',[p(-W*.8,V-d*k/6,h*k/6),p(W*.8,V-d*k/6,h*k/6)],.03,4) for k in range(1,6)]
    elif any(k in t for k in('筐','篮','袋','箱','船')):n=3 if '叠' in t or '一摞' in t else 1;[(c('wv%d'%(k%2),p(0,0,h*k/n),p(0,0,h*(k+.85)/n),min(W,V)*(.8-.1*k),12,min(W,V)*(1-.1*k))) for k in range(n)];[good(E,'nut' if '坚' in t or '橡' in t else 'veg',p(R.uniform(-.2,.2),R.uniform(-.15,.15),h*.86),R,k) for k in range(6)]
    elif '墩' in t or '小桌' in t:c('bk0',p(0,0,0),p(0,0,h),min(W,V)*.95,12,min(W,V)*.86);c('wv1',p(0,0,h),p(0,0,h+.02),min(W,V)*.8,12)
    elif '喂鸟' in t:tube(E,'bk1',[p(0,0,0),p(.03,0,h)],.04,5);c('wv1',p(.03,0,h),p(.03,0,h+.05),.2,10);b('cap',p(.08,0,h+.11),.06,.9,7)
    elif '靴' in t or '鞋' in t and '架' not in t:[c('gd8a5a35',p(x,0,0),p(x,0,.28),.07,8,.06) for x in np.arange(-W+.1,W,.2)]
    elif '凳' in t or '椅' in t:q('wv1',-W,W,-V,V,h*.5-.05,h*.5);[tube(E,'bk1',[p(x,y,0),p(x,y,h*.5)],.03,4) for x in(-W+.05,W-.05) for y in(-V+.05,V-.05)];'椅' in t and [tube(E,'bk1',[p(x,-V+.05,h*.5),p(x*.9,-V,h)],.03,4) for x in np.linspace(-W+.05,W-.05,4)]
    else:q('wv0',-W,W,-V,V,h*.5,h*.55);q('wv1',-W,W,-V,V,h-.06,h);[tube(E,'bk1',[p(x,y,0),p(x,y,h)],.035,4) for x in(-W+.04,W-.04) for y in(-V+.04,V-.04)];[good(E,('jar','bread','soap')[k%3],p(x,0,h),R,k) for k,x in enumerate(np.arange(-W+.12,W,.22))]
def poly_l(g):return [q for q in getattr(g,'geoms',[g]) if q.length>.5]
def pane(E,V,q,lit,i,R,bo):         # 方窗：小格子
    a,b,lo,hi=q;j=lambda:R.uniform(-.03,.03);Q=[(a+j(),lo+j()),(b+j(),lo+j()),(b+j(),hi+j()),(a+j(),hi+j())];two(E,'gloG%d'%(i%4) if lit else 'dim%d'%(i%3),[V(*p,-.02) for p in Q]);tube(E,bo,[V(*p,.07) for p in Q+Q[:1]],.055,5);n=max(1,round((b-a)/.45))
    for k in range(1,n):x=a+(b-a)*k/n;tube(E,'bk1',[V(x+j(),lo,.03),V(x+j(),hi,.03)],.026,4)
    z=lo+(hi-lo)*R.uniform(.5,.68);tube(E,'bk1',[V(a,z,.03),V(b,z+j(),.03)],.024,4)
def stall(E,V,a,b,zz,things,bo,wc,R):      # 店窗：一个真的洞，里面看得到架子，外面一块窗台板
    A,B=a,b;two(E,'drk',[V(A,zz+.9,-.3),V(B,zz+.9,-.3),V(B,zz+2.12,-.3),V(A,zz+2.12,-.3)]);two(E,'gloG3',[V(A,zz+1.95,-.28),V(B,zz+1.95,-.28),V(B,zz+2.12,-.28),V(A,zz+2.12,-.28)])
    for z in(1.35,1.7):two(E,'wv0',[V(A,zz+z,-.27),V(B,zz+z,-.27),V(B,zz+z,-.08),V(A,zz+z,-.08)]);[good(E,things,V(x,zz+z+.02,-.16),R,k) for k,x in enumerate(np.arange(A+.15,B,.27))]
    two(E,'wv1',[V(A-.1,zz+.93,-.1),V(B+.1,zz+.93,-.1),V(B+.1,zz+.93,.38),V(A-.1,zz+.93,.38)]);tube(E,bo,[V(A-.12,zz+.92,.38),V(B+.12,zz+.92,.38)],.045,5);[good(E,things,V(x,zz+.95,.2),R,k+5) for k,x in enumerate(np.arange(A+.1,B,.3))];Q=[(A,zz+.93),(B,zz+.93),(B,zz+2.12),(A,zz+2.12)];tube(E,bo,[V(*p,.07) for p in Q+Q[:1]],.06,5)
def cover(E,V,r,cols,R,bo):       # 屋顶：叶瓦、树皮瓦、厚苔、垂叶，一头高一头低
    a,b,zb,zf,dp,k=r['从'],r['到'],r['后面高'],r['前面高'],r['伸出'],r['做法'];xc=(a+b)/2;U=lambda x,z,o=0:V(x,z+r['斜']*(x-xc),o);mm={'叶瓦':cols,'树皮瓦':['bb1','bb0','bb4']}.get(k,['mo0','mo1','mo2'])
    if k=='垂叶':
        tube(E,bo,[U(x,zf+.05,.12) for x in np.linspace(a,b,7)],.13,6);two(E,'mo0',[U(a,zf+.1,-.3),U(b,zf+.1,-.3),U(b,zf+.12,.25),U(a,zf+.12,.25)])
        for rw in(1,0):
            x=a+.1
            while x<b:w=R.uniform(.34,.6);l=r['垂']*R.uniform(.55,1.1)*(1.15 if rw else .7);c=cols[R.randrange(3)];o=.32+.14*(1-rw);p=[U(x,zf+.16,o-.1),U(x+w*.5,zf-l*.35,o+.12),U(x,zf-l,o+.06),U(x-w*.5,zf-l*.35,o+.12)];two(E,c,[p[0],p[1],p[2]]);two(E,c,[p[0],p[2],p[3]]);x+=w*.72
        return
    if k=='厚苔':
        S=lambda x,t,o=0:U(x,zb+(zf-zb)*t+o,dp*t);two(E,'bk1',[S(a,0,-.1),S(b,0,-.1),S(b,1,-.1),S(a,1,-.1)]);tube(E,bo,[S(x,1,-.12) for x in np.linspace(a,b,7)],.1,6)
        for j in range(int((b-a)*dp*5)):x,t=R.uniform(a,b),R.random();q=S(x,t,-.02);E['ball']('mo%d'%R.randrange(3),q,R.uniform(.2,.42),.4,8) if R.random()<.75 else jing.fern(E,q[0],q[1],q[2]+.08,R.uniform(.3,.65),j,True)
        for x in np.arange(a+.2,b,.42):
            l=R.uniform(.2,1.0);q=S(x+R.uniform(-.1,.1),1,-.1);tube(E,'vn',[q,(q[0]+.03,q[1]-.03,q[2]-l*.5),(q[0],q[1],q[2]-l)],.022,4);[petal(E,'lv%d'%(j%3),(q[0],q[1],q[2]-l*j/3),j*2.1+x,0,0,.2,-.15,.1,.2,3) for j in range(4)]
        return
    thatch(E,U,a,b,zb,zf,dp,mm,R,.3)
def front(E,h):
    s=SG_[h['号']];W=s['外观'];F=W['前墙'];R=random.Random(h['号']*13);x,yw,z=h['x'],h['yw'],h['z'];bo='bk%d'%(h['号']%2);wc=['nw'+c[1:] for c in W['墙色']];cols=['nl'+c[1:] for c in W['叶色']];V=lambda u,v,o=0:(x+u,yw-o,Z0+z+v);P=Polygon(F['轮廓']).buffer(0);BP=P.buffer(.7);top=F['墙顶'];tz=W.get('叶顶',{}).get('斜',0);xm=(W['叶顶']['从']+W['叶顶']['到'])/2 if '叶顶' in W else 0;BP=BP.intersection(Polygon([(xm-9,-.2),(xm+9,-.2),(xm+9,top+.1+tz*9),(xm-9,top+.1-tz*9)])) if '叶顶' in W else BP
    ops=[];fl=s['里面']
    for f,Q in enumerate(fl):
        for q in Q['窗']:ops.append(('店' if q['样']=='店窗' else '窗',box(q['中'][0]-q['宽']/2,Q['底']+q['底'],q['中'][0]+q['宽']/2,Q['底']+q['底']+q['高']),q,Q['底']))
    for q in F.get('气窗',[]):ops.append(('气',box(q['u']-q['宽']/2,q['z']-q['高']/2,q['u']+q['宽']/2,q['z']+q['高']/2),q,0))
    dm=next(d for d in fl[0]['门'] if d['种']=='大门')['中'][0];dr=box(dm-.56,-.3,dm+.56,2.2);A=BP.difference(unary_union([dr]+[o[1] for o in ops]));zb=[Q['底'] for Q in fl[1:]]+[99]
    for p in F['板']:
        L_=[q for q in F['板'] if q['层']==p['层']];l=p['层']-1;C=box(p['从']-(1. if p is L_[0] else 0),fl[l]['底']-(.2 if l==0 else 0),p['到']+(1. if p is L_[-1] else 0),zb[l]).intersection(A)
        if C.is_empty:continue
        x_,z_,X_,Z_=C.bounds;m=p['做法']
        if m=='编枝':
            for r in range(int((Z_-z_)/.115)+1):
                for c in range(int((X_-x_)/.34)+2):
                    o=.05*((r+c)%2)
                    for g in poly(box(x_+(c-.5)*.34,z_+r*.115,x_+(c+.5)*.34,z_+(r+1)*.115).intersection(C)):two(E,wc[(r+c)%2],[V(*k,o) for k in list(g.exterior.coords)[:-1]])
        else:
            t=x_ if m=='竖木片' else z_;e_=X_ if m=='竖木片' else Z_
            while t<e_:
                w_=R.uniform(.18,.38);q=(box(t,z_,t+w_-.015,Z_) if m=='竖木片' else box(x_,t,X_,t+w_-.015)).intersection(C);o=.05*R.random()
                for g in poly(q):two(E,(wc[R.random()<.4] if m!='树皮片' else ('bb%d'%R.randrange(6))),[V(*k,o) for k in list(g.exterior.coords)[:-1]])
                t+=w_
    for k,(kd,b_,q,zf) in enumerate(ops):
        a,lo,b,hi=b_.bounds
        if kd=='店':stall(E,V,a,b,zf,s['架子上'],bo,wc,R);continue
        pane(E,V,(a,b,lo,hi),R.random()<.6,h['号']+k,R,bo)
        if q.get('窗台'):two(E,'wv1',[V(a-.1,lo-.06,.05),V(b+.1,lo-.06,.05),V(b+.1,lo-.06,.34),V(a-.1,lo-.06,.34)]);[jing.fern(E,*V(u,lo-.05,.2),R.uniform(.22,.36),int(u*9),True) for u in np.arange(a+.08,b,.38)]
        if q.get('木窗板'):e=-1 if q['木窗板']=='左' else 1;xx=a-.04 if e<0 else b+.04;w_=min(.45,(b-a)*.55);two(E,'dkw',[V(xx,lo,.1),V(xx+e*w_,lo,.24),V(xx+e*w_,hi,.24),V(xx,hi,.1)])
    simple_door(E,V,dm,0,1.0,2.12,R);tube(E,bo,[V(dm-.85,2.24,.1),V(dm,2.28,.12),V(dm+.9,2.22,.1)],[.1,.09,.07],6);[tube(E,bo,[V(dm+e*.58,-.1,.09),V(dm+e*.6,1.2,.1),V(dm+e*.58,2.3,.09)],[.1,.085,.075],6) for e in(-1,1)]
    for c in F['柱子']:
        g=LineString([(c['u'],c['从']-.2),(c['u'],c['到']+.1)]).intersection(BP)
        if g.length>.4:g=max(getattr(g,'geoms',[g]),key=lambda q:q.length);a,b=g.bounds[1],g.bounds[3];tube(E,bo,[V(c['u'],a,.08),V(c['u']+c['上头歪']*.6,(a+b)/2,.1),V(c['u']+c['上头歪'],b,.08)],[c['粗'],c['粗']*.88,c['粗']*.75],7,.05,h['号'])
    for c in F['横梁']:tube(E,bo,[V(c['从']-.3,c['z']-.03,.1),V((c['从']+c['到'])/2,c['z']+.04,.12),V(c['到']+.3,c['z'],.1)],[c['粗'],c['粗']*.95,c['粗']*.8],7,.05,h['号'])
    if '叶顶' in W:cover(E,V,W['叶顶'],cols,R,bo)
    if '腰檐' in W:r=W['腰檐'];thatch(E,V,r['从'],r['到'],r['后面高'],r['前面高'],r['伸出'],cols,R,.15)
    if '门檐' in W:r=W['门檐'];thatch(E,V,dm-r['宽']/2,dm+r['宽']/2,r['后面高'],r['高'],r['伸出'],cols,R,.12);[tube(E,'bk1',[V(dm+e*r['宽']*.36,1.9,.08),V(dm+e*r['宽']*.38,r['高']-.02,r['伸出']*.85)],.04,5) for e in(-1,1)]
    if '店檐' in W:r=W['店檐'];c=r['中'][0];thatch(E,V,c-r['宽']/2,c+r['宽']/2,r['后面高'],r['前面高'],r['伸出'],cols,R,.15);[tube(E,'bk1',[V(c+e*r['宽']*.42,1.85,.08),V(c+e*r['宽']*.42,r['前面高']-.02,r['伸出']*.85)],.045,5) for e in(-1,1)]
    for g in W['门灯']:p=V(dm+g['偏'],g['高']-.15,.5);tube(E,'bk1',[V(dm+g['偏'],g['高']-.1,.05),V(dm+g['偏'],g['高']+.12,.3),p],.03,4);fruit(E,p,.25,.12) if g['亮'] else E['ball']('wv1',p,.1,1.2,8)
    G=W['门前'];w2=lambda u,v:(x+u,yw+v);Yd=Polygon([w2(*p) for p in G['边']]).buffer(0);Yd=Yd.union(box(*w2(P.bounds[0]-.3,-.2),*w2(P.bounds[2]+.3,.1)));Yd=max(getattr(Yd,'geoms',[Yd]),key=lambda q:q.area);planks(E,Yd,Z0+z,R.uniform(-.12,.12),R);tube(E,'bk1',[(a,b,Z0+z-.13) for a,b in Yd.exterior.segmentize(.8).coords],.09,5)
    x0,y0,x1,y1=Yd.bounds;L_=LineString([(x0+.1,y0+.05),(x1-.1,y0+.05)])      # 图里的路从旁边来，所以栏杆照图里的路开口
    for g in poly_l(L_.difference(unary_union([Point(q[0],y0).buffer(1.) for p in HO['根路'] for q in p['线'] if abs(q[2]-z)<.4]+[Polygon()]))):railing(E,list(g.coords),Z0+z,R)
    for a in np.arange(x0+.7,x1-.4,2.2):y=E['Y'](a,z-2.4);tube(E,'bk0',[(a,y0+.35,Z0+z-.15),(a+R.uniform(-.1,.1),(y0+y)/2,Z0+z-1.4),(a+R.uniform(-.2,.2),y+.3,Z0+z-2.5)],[.09,.1,.11],6)
    for m in G['摆']:u,v=m['心'];thing(E,m['东西'],lambda a,b,c,u=u,v=v:(x+u+a,yw+v-b,Z0+z+c),0,m['宽'],m['深'],m['高'],R)
_ns=dict(globals());_a=open('/tmp/t/chxin.py').read();_a=_a[_a.index('def dense('):_a.index('def bush(')].replace("(r+i//2)%2","((i//2) if s.get('竖') else r if s.get('横') else (r+i))%2").replace("    if s.get('门'):i=near(s['门']);f,nn=fr(i,1);door(E,f,nn,bo,cols);op.append(i)","    for q in s['门']:i=near(q);f,nn=fr(i,1);door(E,f,nn,bo,cols);op.append(i)").replace('cols=[','cols=s["瓦"] if s.get("瓦") else [').replace("    # 屋顶：一片片","    if not s.get('脊'):two(E,'wv1',[W(i,0) for i in range(0,n,2)]);return P\n    # 屋顶：一片片").replace('top.max()/.24','top.max()/(.24 if s.get("竖") else .125)').replace('(r+i//2)%2','(r+i)%2').replace("    op=[]\n","    for i in range(n):face(wc[1],[W(i,0,-.05),W(i+1,0,-.05),W(i+1,top[(i+1)%n],-.05),W(i,top[i],-.05)],None,True)\n    op=[]\n",1);exec(_a,_ns)
def _door(E,f,n,bo,cols,lamp=1):
    V=lambda x,z,o=0:f(x,o+.08,z);R=random.Random(5);simple_door(E,V,0,0,1.05,2.05,R);[tube(E,bo,[V(e*.58,-.05,.1),V(e*.6,2.2,.1)],.085,6) for e in(-1,1)];tube(E,bo,[V(-.8,2.16,.12),V(.85,2.2,.12)],.085,6);thatch(E,V,-1.,1.,2.75,2.32,.85,cols,R,.12)
def _win(E,f,n,wd,h0,ht,arch,bo,cols):
    V=lambda x,z,o=0:f(x,o+.1,z);R=random.Random(int(wd*99+h0*7))
    if arch!=9:pane(E,V,(-wd/2,wd/2,h0,h0+ht),R.random()<.65,int(wd*50),R,bo);return
    two(E,'drk',[V(-wd/2,h0),V(wd/2,h0),V(wd/2,h0+ht),V(-wd/2,h0+ht)]);stall(E,lambda x,z,o=0:V(x,z,max(o,-.3)+.31 if o<0 else o+.02),-wd/2,wd/2,0,TH_,bo,cols,R);thatch(E,V,-1.15,1.15,2.95,2.4,1.2,cols,R,.15)
_ns['door']=_door;_ns['window']=_win
from scipy.ndimage import gaussian_filter1d
def aroot(E,A,B,r1,r0,ns,pit,k,face,surf=None):      # 活的粗气根：几股长在一起，轴线是直的，上头张开连进大枝
    from PIL import Image
    A=np.array(A,float);B=np.array(B,float);L=np.linalg.norm(B-A);R=np.random.default_rng(k);D=(B-A)/L;v1=np.cross(D,[0,1.,0]);v1/=np.linalg.norm(v1);v2=np.cross(D,v1);n=22;a=np.arange(n)*math.tau/n;f0=R.uniform(0,6.28);H=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
    S_=np.r_[np.linspace(-face,0,4)[:-1],np.arange(0,6,.2),np.arange(6,L,.35),L];m=len(S_);s0=min(R.uniform(3.2,5.5),L*.4)
    for j in range(ns+int(R.integers(1,3))):
        thin=j>=ns;am=R.uniform(.82,1.2) if not thin else R.uniform(.22,.38);sp=(R.uniform(.35,1.5) if not thin else R.uniform(.9,2.0));c0=f0+(j+R.uniform(-.25,.25))*math.tau/ns;ox=(v1*math.cos(c0)+v2*math.sin(c0))*(r0*.46+sp*r0/.4);so=s0*R.uniform(.7,1.25);zs=surf(A[0]+ox[0],A[1]+ox[1]) if surf else None;s1=0 if zs is None else float(np.clip(A[2]-zs,-6,3));S_=np.r_[np.linspace(s1-face,s1,4)[:-1],np.arange(s1,s1+3,.2),np.arange(s1+3,L,.35),L];m=len(S_);P=[];bw=gaussian_filter1d(R.normal(size=m),3);bw/=bw.std()
        for i,s_ in enumerate(S_):
            t=max(s_,0)/L;r=(r1+(r0-r1)*(1-t)**1.5);y_=1-max(s_,0)/so;y_=.5*(y_+math.sqrt(y_*y_+.004));c=c0+max(s_-so,0)*math.tau/pit;q_=r*.6*am;of=(r*.40 if not thin else r*.98)+sp*y_*(r0/.4);fl=1+1.0*math.exp(-max(s_-s1,0)/.6)+.9*math.exp(-max(s_-s1,0)/2.2)
            P.append((A+D*s_+(v1*math.cos(c)+v2*math.sin(c))*of,q_*fl*(1+.035*bw[i])))
        RG=[]
        bm=gaussian_filter(R.normal(size=(m,n)),(2.,1.4),mode=('nearest','wrap'));bm/=bm.std()
        for i,(p,q_) in enumerate(P):RG.append([tuple(p+(v1*math.cos(x)+v2*math.sin(x))*q_*(1+.03*bm[i,l])) for l,x in enumerate(a)])
        h_,w_=int(min(L-s1,34)*34),128;fb=gaussian_filter(R.normal(size=(h_,w_)),(26,1.1),mode=('nearest','wrap'));fb/=fb.std();lg=gaussian_filter(R.normal(size=(h_,w_)),(40,9),mode=('nearest','wrap'));lg/=lg.std();t=fb*.5+lg*.5+R.uniform(-.25,.25)
        C=np.stack([np.interp(t,[-1.5,-.8,-.65,.25,.4,1.5],[H(c)[e] for c in('#54432f','#695640','#7c6850','#8c775b','#9d8868','#ad9a78')]) for e in range(3)],-1);yy=np.arange(h_)[:,None]/34.;ms=sm((np.exp(-yy/3.)*.9+lg*.5-1.0)/.2);C=C*(1-ms[...,None])+H('#6f8f4e')*ms[...,None]
        tb=np.exp(-(yy/3.2)**2)[...,None] if '_t' in HO else 0;C=C*(1-tb)+(H('#8f7850')*(1+.09*fb+.06*lg)[...,None])*tb;th=np.arange(w_)*math.tau/w_;cc_=c0+np.maximum(yy+s1-so,0)*math.tau/pit;gr=np.cos(th[None]-cc_);C*=(.60+.40*sm((gr+.55)/.8))[...,None] if not thin else 1      # 股和股中间的缝暗一点
        f=f'/tmp/t/_ar{k}_{j}.png';Image.fromarray(np.clip(C,0,255).astype('uint8')[::-1]).save(f,compress_level=1);mt=f'ar{k}_{j}';E['mat'](mt,'#8a7454','img',c2=f,rough=.9);V=lambda s_:float(np.clip((s_-s1)/(L-s1),.004,.996))
        for i in range(m-1):
            for e in range(n):l=(e+1)%n;E['face'](mt,[RG[i][e],RG[i][l],RG[i+1][l],RG[i+1][e]],[(e/n,V(S_[i])),((e+1)/n,V(S_[i])),((e+1)/n,V(S_[i+1])),(e/n,V(S_[i+1]))],True)
import inspect as _in
_bridge0=bridge;_bs=open('/tmp/t/chao.py').read();_bs=_bs[_bs.index('def bridge('):];_bs=_bs[:_bs.index('\ndef ',5)] if '\ndef ' in _bs[5:] else _bs
_i=_bs.index('S=lambda t');_j=_bs.index(';m=int(L/.3)',_i)
_bs=_bs[:_i]+"S=PS(PL,sg)"+_bs[_j:]
_bs=_bs.replace('def bridge(E,a,b,k)','def bridgeP(E,PL,k)').replace("R=random.Random(k);","R=random.Random(k);a,b=PL[0],PL[-1];",1)
def PS(PL,sg):          # 真的木桥是慢慢弯的，照它的中线走
    P=np.array(PL,float);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))];u/=u[-1]
    def S(t,o=0,h=0):
        q=[np.interp(t,u,P[:,i]) for i in range(3)];d=np.array([np.interp(min(t+.01,1),u,P[:,i])-np.interp(max(t-.01,0),u,P[:,i]) for i in(0,1)]);d/=np.linalg.norm(d);return (q[0]-d[1]*o,q[1]+d[0]*o,Z0+q[2]-sg*4*t*(1-t)+h)
    return S
exec(_bs)
def canopy(E,B,cam):          # 底下和远处的树冠：一簇一簇长圆形的叶子，近小远大
    import bpy,tk;R=np.random.default_rng(3);VV=[];CC=[];NN=[];FF=[];o=0
    W_=np.array([0,.7,1.,.86,.45,0]);T_=np.array([0,.2,.45,.7,.9,1.]);pal=np.array([[int(h[i:i+2],16)/255 for i in(1,3,5)] for h in('#86bd62','#97c96c','#74ae5a','#a8d273','#69a155')])**2.2
    for x,y,z,r in B:
        d=math.dist((x,y,z),cam);l=float(np.clip(d*.0135,.42,2.6));N=int(min(9000,4.2*r*r/(l*l*.45)*1.15));u=R.uniform(-.15,1,N);a=R.uniform(0,math.tau,N);k=np.sqrt(np.maximum(1-u*u,0));n=np.stack([k*np.cos(a),k*np.sin(a),u],-1);lump=1+.13*np.sin(n[:,0]*6+x)*np.sin(n[:,1]*6+y)+.07*np.sin(n[:,0]*13+y)*np.sin(n[:,1]*11);p=np.array([x,y,z+Z0])+n*np.array([1,1,.62])*r*(lump*R.uniform(.95,1.03,N))[:,None]
        t=np.cross(n,R.normal(size=(N,3)));t[:,2]-=.5;t/=np.linalg.norm(t,axis=1)[:,None];f=n+R.normal(0,.28,(N,3));f/=np.linalg.norm(f,axis=1)[:,None];s=np.cross(t,f);s/=np.linalg.norm(s,axis=1)[:,None]+1e-9;ln=(l*R.uniform(.75,1.2,N))[:,None]
        P=[];
        for e in(-1,0,1):
            for w,q in zip(W_,T_):P.append(p+t*ln*(q-.5)+s*ln*w*.24*e+f*ln*(-.10*w*abs(e)+.10*math.sin(q*3.14)))
        P=np.stack(P,1);VV.append(P.reshape(-1,3));nn=n+f*.25;nn/=np.linalg.norm(nn,axis=1)[:,None];NN.append(np.repeat(nn,18,0));c_=pal[R.integers(0,5,N)]*(R.uniform(.9,1.1,N)*(.72+.33*np.clip((lump-.85)/.3,0,1)))[:,None];cc=np.repeat(c_,18,0).reshape(N,18,3);cc[:,6:12]*=1.12;CC.append(cc.reshape(-1,3))
        q=np.array([[6*g+i,6*g+i+1,6*(g+1)+i+1,6*(g+1)+i] for g in(0,1) for i in range(5)]);FF.append((q[None]+np.arange(N)[:,None,None]*18).reshape(-1,4)+o);o+=N*18
        E['ball']('lvdk',(x,y,z+Z0-.02*r),r*.87,.62,14)
    V=np.concatenate(VV)*[1,-1,1];N_=np.concatenate(NN)*[1,-1,1];C=np.concatenate(CC);F=np.concatenate(FF)[:,::-1];m=tk.mkmat(E['mat']('lvcn','#6fa552',var=0));N=m.node_tree.nodes;L=m.node_tree.links;a=N.new('ShaderNodeVertexColor');a.layer_name='Col';b=N['Principled BSDF'];[L.remove(k) for k in list(b.inputs['Base Color'].links)];L.new(a.outputs[0],b.inputs['Base Color'])
    me=bpy.data.meshes.new('cn');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();me.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([C,np.ones(len(C))]).astype('f').ravel());me.normals_split_custom_set_from_vertices(N_.tolist());me.materials.append(m);ob=bpy.data.objects.new('cn',me);bpy.context.scene.collection.objects.link(ob);print('树冠叶',len(V)//18)
def realwood(E):          # 古树的对话做的真正位置的大枝、小枝、叶子
    import bpy,glbr,tk;from scipy.spatial import cKDTree
    for nm,mt in(('大枝','bkgl'),('小枝','bkgt'),('叶子','lvgl'),('藤','lvgv')):
        v,n,cc,f=glbr.load('/mnt/project-files/story/精灵古树_树形/大枝近看/%s.glb'%nm);v=v.astype(float)
        if nm=='大枝':HO['_v']=v;HO['_t']=cKDTree(v[:,:2])
        E['mat'](mt,'#8a7454',var=0,rough=.95);m=tk.mkmat(mt);N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];[L.remove(k) for k in list(b.inputs['Base Color'].links)];a=N.new('ShaderNodeVertexColor');a.layer_name='Col';L.new(a.outputs[0],b.inputs['Base Color'])
        V=(v+[0,0,Z0])*[1,-1,1];F=f[:,::-1];me=bpy.data.meshes.new(mt);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();at=me.color_attributes.new('Col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.column_stack([cc,np.ones(len(cc))]).astype('f').ravel());nn=n*[1,-1,1];me.normals_split_custom_set_from_vertices(nn.astype(float).tolist());me.materials.append(m);o=bpy.data.objects.new(mt,me);bpy.context.scene.collection.objects.link(o)
def hang(E,T,w2,z,q,W):
    w=np.concatenate([(lambda w:(lambda u:np.column_stack([np.interp(np.arange(0,u[-1],.25),u,w[:,i]) for i in range(4)]))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(w[:,:3],axis=0),axis=1))]))(np.array(w_,float)-[E['OX'],E['OY'],0,0]) for w_ in POS['绕着的木头']]);R=random.Random(q['号'])
    def up(x,y):
        if '_t' in HO:
            k=[j for j in HO['_t'].query_ball_point((x,y),.7) if HO['_v'][j,2]+Z0>z+7]
            return x,y,float(np.quantile(HO['_v'][k,2],.6))+Z0+.7 if k else z+25          # 画里的大枝：正上方的底面；不在正下方就往枝里斜一点
        d=np.hypot(w[:,0]-x,w[:,1]-y);m=(w[:,3]>1.2)&(w[:,2]>z+8);j=np.flatnonzero(m)[np.argmin((d-w[:,3])[m])];c=w[j];k=min(1,c[3]*.8/max(d[j],.01));x,y=c[0]+(x-c[0])*k,c[1]+(y-c[1])*k;d=np.hypot(w[:,0]-x,w[:,1]-y);m&=d<w[:,3]*.97;return x,y,float((w[m,2]-np.sqrt(w[m,3]**2-d[m]**2)).min())
    BMt={b_:b for b in T['大梁'] for b_ in b['挂在']}
    for t in T['气根']:
        x,y=w2(*t['下'][:2]);X,Y,h=up(x,y);b=BMt[t['号']];zb=z+t['下'][2];rb=b['粗'];k=q['号']*10+t['号'];aroot(E,(X,Y,h),(x,y,zb+rb+.42),t['上头粗'],t['粗'],t['几股'],t['绕一圈'],k,5.5 if '_t' in HO else 1.3,lambda x,y:up(x,y)[2])
        p0,p1=np.array(w2(*b['从'][:2])),np.array(w2(*b['到'][:2]));e=(p1-p0)/np.linalg.norm(p1-p0);nn=np.array([-e[1],e[0]]);rf=t['粗']*.42
        for o in((-.62,.62) if t['几股']==2 else (-.95,0,.95)):          # 根尾分开，绕过大梁底下又长回自己身上
            o_=o*t['粗'];g=rb+rf*.75;Q=[(o_*.35,-t['粗']*.35,rb+.85),(o_*.8,-g*.8,rb*.75),(o_*1.1,-g,0),(o_*1.15,-g*.72,-g*.72),(o_*1.1,0,-g),(o_*1.05,g*.72,-g*.72),(o_*1.1,g,0),(o_*.8,g*.8,rb*.75),(o_*.35,t['粗']*.35,rb+.85)]
            tube(E,f'ar{k}' if 0 else 'bk0',curve([(x+e[0]*a_+nn[0]*b_,y+e[1]*a_+nn[1]*b_,zb+c_) for a_,b_,c_ in Q],4),rf,8)
    for i,b in enumerate(T['大梁']):
        a_,b_=w2(*b['从'][:2]),w2(*b['到'][:2]);zz=z+b['从'][2];P=[(a_[0]+(b_[0]-a_[0])*k/8,a_[1]+(b_[1]-a_[1])*k/8,zz) for k in range(9)];tube(E,'bk1',P,[b['粗']*(1.06-.012*k+R.uniform(-.02,.02)) for k in range(9)],14)
        e=np.array([b_[0]-a_[0],b_[1]-a_[1]]);e/=np.linalg.norm(e)
        for p,s_ in((a_,-1),(b_,1)):
            for r_,mt,o in((b['粗']*1.0,'wv0',.012),(b['粗']*.62,'wv1',.02),(b['粗']*.25,'wv0',.028)):two(E,mt,[(p[0]+e[0]*s_*o-e[1]*r_*math.cos(v),p[1]+e[1]*s_*o+e[0]*r_*math.cos(v),zz+r_*math.sin(v)) for v in np.arange(12)*math.tau/12])
    for (a_,b_),r_ in zip(T['小梁'],T['小梁粗']):tube(E,'bk0',[(*w2(*a_[:2]),z+a_[2]),(*w2(*b_[:2]),z+b_[2])],r_,8)
    for i,l in enumerate(T['细藤']):
        x,y=w2(*l['上'][:2]);X,Y,h=up(x,y);n=max(4,int(l['长']/1.1));a=R.uniform(0,6);P=[];sw=[R.uniform(-.16,.16) for _ in range(2*n+2)]
        for k in range(n+1):P.append((X+sw[2*k]*min(1,k/2),Y+sw[2*k+1]*min(1,k/2),h+.4-(l['长']+.4)*k/n))
        P[-1]=(P[-1][0]+.18*math.cos(a),P[-1][1]+.18*math.sin(a),P[-1][2]+.25);Q=curve(P,4);tube(E,'vst',Q,[l['粗']*(1.2-.8*k/len(Q)) for k in range(len(Q))],5)
        for k in range(3,len(Q)):          # 藤叶：心形，浅一点，左右一片一片
            a_=k*math.pi+R.uniform(-.5,.5)+i;s_=R.uniform(.13,.21)*(1.15-.5*k/len(Q));o=(math.cos(a_),math.sin(a_));t_=(-o[1],o[0]);b0=(Q[k][0]+o[0]*.07,Q[k][1]+o[1]*.07,Q[k][2]);HP=[(0,0),(.55,.28),(1.,.05),(.98,-.5),(.55,-1.1),(0,-1.75)];pt=lambda u,v:(b0[0]+t_[0]*u*s_+o[0]*(.35-.30*v)*s_,b0[1]+t_[1]*u*s_+o[1]*(.35-.30*v)*s_,b0[2]+v*s_-abs(u)*.18*s_)
            for g in(1,-1):two(E,'vlf%d'%(k%2),[pt(g*u,v) for u,v in HP])
def freeh(E,q0):
    global TH_
    q=dict(q0);x_,y_,a=q['x'],q['y'],0;s=SG_[q['号']];W=s['外观'];TH_=s['架子上'];a=math.radians(q['转']);ca,sa=math.cos(a),math.sin(a);R=random.Random(q['号']);z=Z0+q['z'];w2=lambda u,v:(q0['x']+ca*u-sa*v,q0['y']+sa*u+ca*v);bo='bk%d'%(q['号']%2)
    for b in W['屋身']:
        F=s['里面'][b['层']-1];gx=b.get('墙顶斜');k=dict(号=q['号']*7+b['层'],z=q['z']+b['底'],边=[w2(*p) for p in b['边']],墙高=b['墙高'],墙=W['墙色'] if b['层']%2 else W['墙色'][::-1],叶=W['叶色'],竖=b['墙']=='竖木片',横=b['墙']=='横木片',门=[w2(*d['中']) for d in F['门'] if d['种']=='大门'],窗=[(*w2(*v['中']),v['宽'],v['底'],v['高'],9 if v['样']=='店窗' else 0) for v in F['窗']])
        if '屋脊' in b:cc=w2(gx[2],gx[3]);k.update(脊靠树=1,坡向=[gx[0]*ca-gx[1]*sa,gx[0]*sa+gx[1]*ca,*cc],脊=[(*w2(p[0],p[1]),q['z']+p[2]) for p in b['屋脊']],檐=b['檐'],排=b['叶子几排'],弯=.95,垂=.22,瓦={'树皮瓦':['bb1','bb0','bb4'],'厚苔':['mo0','mo1','mo2']}.get(b['屋顶做法']))
        _ns['build'](E,k)
        for g in b.get('露出来的顶',[]):two(E,'mo0',[(*w2(*p),z+b['底']+b['墙高']+.1) for p in g])
    G=W['门前'];D=Polygon([w2(*p) for p in G['边']]).buffer(0);body=Polygon([w2(*p) for p in W['屋身'][0]['边']]);D=D.union(body.buffer(.05));planks(E,D,z,R.uniform(0,3),R);tube(E,'bk1',[(a_,b_,z-.13) for a_,b_ in D.exterior.segmentize(.8).coords],.09,5);[railing(E,[w2(*p) for p in l],z,R) for l in G['栏杆']]
    for m in G['摆']:
        c=w2(*m['心']);e=math.radians(m['朝']+q['转']);dx,dy=math.cos(e),math.sin(e);thing(E,m['东西'],lambda a_,b_,h_,c=c,dx=dx,dy=dy:(c[0]-dy*a_+dx*b_,c[1]+dx*a_+dy*b_,z+h_),0,m['宽'],m['深'],m['高'],R)
    if '气根' in W['托']:hang(E,W['托'],w2,z,q,W)
    else:
        for t in W['托']['腿']:tube(E,'bk0',[(*w2(*t['上'][:2]),z-.1),(*w2(*t['下'][:2]),z-4.5)],[t['粗']*.8,t['粗']],7)
    dm=next(d for d in s['里面'][0]['门'] if d['种']=='大门')['中']
    for g in W['门灯']:p=(*w2(dm[0]+g['偏'],dm[1]-.5),z+g['高']-.15);tube(E,'bk1',[(*w2(dm[0]+g['偏'],dm[1]),z+g['高']-.1),(p[0],p[1],p[2]+.25),p],.03,4);fruit(E,p,.25,.12) if g['亮'] else E['ball']('wv1',p,.1,1.2,8)
    return [(*w2(*G['门前的点']),q['z'])]
def things(E):
    _t4(E)
    if HO['屋']:
        bark_wall(E)
        for p in HO['根路']:
            y=[None if q[1] is not None else min(E['Y'](min(max(q[0]+d,-33.5),61.5),q[2]+e) for d in(-1.6,-.8,0,.8,1.6) for e in(0,.9,1.8)) for q in p['线']]
            if y[0] is not None:
                y=[min(y[max(0,i-1):i+2])*.6+y[i]*.4 for i in range(len(y))]
                for q,v in zip(p['线'],y):q[1]=v-.55
        for q in HO['人']:
            if q[1] is None:L_=HO['根路'][2]['线'];q[1]=float(np.interp(q[0],[a[0] for a in L_],[a[1] for a in L_]))
    for h in HO['屋']:front(E,h)
    realwood(E) if HO.get('真枝') else [btube(E,w,i) for i,w in enumerate(POS['绕着的木头'])];[freeh(E,q) for q in HO['自由']]
    [rootpath(E,p['线'],k,p.get('半宽',.75),p.get('rail',1)) for k,p in enumerate(HO['根路'])];[bridge(E,*b,k) if len(b)==2 else bridgeP(E,b,k) for k,b in enumerate(HO['木桥'])]
    for i,b in enumerate(HO['叶丛']):bush(E,*b,i,.9)
    if HO.get('林'):E['mat']('lvdk','#3f6b40',var=0);v_=json.load(open('/tmp/t/cams_gu.json'))[_v]['v'][0];canopy(E,HO['林'],(v_[0],v_[1],v_[2]-Z0))
    for i,b in enumerate([]):bush(E,*b,i,HO.get('叶大',2.6))
    for i,(x,z,s_) in enumerate(HO['蕨']):jing.fern(E,x,E['Y'](x,z)-.05,Z0+z,s_,i,True)
    for x,y,z,f,c in HO['人']:E['person'](x,y,Z0+z,f,c,ear=1,skin='sk1')

if _n in'cd':exec(open('/tmp/t/guan.py').read())
