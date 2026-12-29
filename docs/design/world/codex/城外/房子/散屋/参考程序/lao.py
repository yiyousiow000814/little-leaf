# 大房子和公用建筑：尺寸 → 墙、门、窗、楼梯、屋顶、家具。单位米。u 往右 v 往屋里 z 向上（一楼地板 0）
import json,math,sys,random,os
sys.path[:0]=['/tmp/h/小叶镇/改过的共用程序','/tmp/h/小叶镇','/tmp/h/lao']
import numpy as np
from scipy import ndimage
from shapely.geometry import box,Polygon,Point,MultiPolygon
from shapely.ops import unary_union
from geo import houses,Fr
from furn import K
from bigk import KB
import newk
from newk import KN,KH,KF
KS=dict(K);KS.update(KB);KS.update({k:v for k,v in KH.items() if k not in KS});KS.update({k:v for k,v in KF.items() if k not in KS});KS.update(KN);KS.update(newk.KW)
if '灯河港' in sys.argv or 1:KS.update({k:tuple(v) for k,v in json.load(open('/tmp/h/lao/deng.json'))['K'].items()})
r2=lambda x:round(float(x)+0,2);R4=lambda q:[r2(t) for t in q]
TO,TI=.45,.15
ALL={}
ROT={'S':(0,-1),'N':(0,1),'W':(-1,0),'E':(1,0)}
def ov(a,b,e=.01):return a[0]<b[2]-e and b[0]<a[2]-e and a[1]<b[3]-e and b[1]<a[3]-e
def polys(g):
    o=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon' and p.area>.003:o.append([[R4(c) for c in p.exterior.coords[:-1]]]+[[R4(c) for c in i.coords[:-1]] for i in p.interiors])
        elif p.geom_type in('MultiPolygon','GeometryCollection'):o+=polys(p)
    return o
def circ(c,r,n=32,a0=0):return Polygon([(c[0]+r*math.cos(a0+2*math.pi*i/n),c[1]+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)])
class B:
    def __init__(s,ids,name,use,who,line,place='旧城区',front=0,turn=0,H=(3.2,3.0,3.0,3.0,3.0,3.0),traces=(),win=(1.1,1.6,.95,'cross'),inw='#efe6d2',col=None,**o):
        s.ids=[ids] if isinstance(ids,int) else list(ids);s.id=s.ids[0];s.name,s.use,s.who,s.line,s.place=name,use,who,line,place;s.traces=list(traces);s.win=win;s.inw=inw;s.o=o;s.H=H
        P,Hh=houses(place);s.fr=Fr(P[s.id]['parts'][front],turn);s.z0=o.get('zfix',{}).get(s.id,Hh[s.id][1]);s.parts={};s.info={}
        for i in s.ids:
            for n,k in enumerate(P[i]['parts']):s.parts[(i,n)]=s.fr.rect(k)
            s.info[i]=Hh[i]
        s.tg=s.id if not isinstance(front,int) or len(P[s.id]['parts'])<2 or not o.get('tag') else o['tag'];s.masses=[];s.fl=[];s.ex=[];s.err=[];s.cams=[];s.doors=[];s.key=o.get('key',name);ALL[s.key]=s
    # 一块体量：r 平面，z0 底，z1 檐口，walls 每层外墙料，roof=(形,起高,料,方向)
    def mass(s,r,z1,walls,roof,z0=0,round_=0,plinth=.5,band=1,holes=(),name=''):
        if isinstance(r,tuple):r=s.parts[r]
        m=dict(r=R4(r),z0=z0,z1=z1,walls=list(walls),roof=dict(zip(('k','h','m','ax','ov'),roof)),round=round_,plinth=plinth,band=band,name=name);s.masses.append(m);return m
    def shp(s,m):
        r=m['r'];
        if m['round']:return circ(((r[0]+r[2])/2,(r[1]+r[3])/2),(r[2]-r[0])/2,m['round'],math.pi/m['round'])
        return box(*r)
    def floor(s,H,flr='wood',ceil='beam',z=None,ms=None,inw=None,wp=None,name=None,mh=None,nb=(),ex=None):
        z=z if z is not None else (s.fl[-1]['z']+s.fl[-1]['H'] if s.fl else 0)
        s.f=dict(mh=mh or {},nb=list(nb),**(ex or {}),z=r2(z),H=H,flr=flr,ceil=ceil,rooms=[],doors=[],wins=[],ms=ms,inw=inw or s.inw,wp=wp or (s.o.get('wp') if s.place=='枫林城' else None),sts=[],cols=[],vo=[],name=name or '一二三四五六七八九'[min(8,len(s.fl))]+'楼');s.fl.append(s.f);return s.f
    def rm(s,name,k,r,items=(),**o):
        m=dict(n=name,k=k,r=R4(r),items=list(items),**o);s.f['rooms'].append(m);return m
    def d(s,u,v,w=1.0,h=2.15,t='门',kind=None,**o):s.f['doors'].append(dict(p=(u,v),w=w,h=h,t=t,kind=kind,**o))
    def w(s,face,c,z,w,h,st='cross',at=None):s.f['wins'].append(dict(face=face,c=c,z0=z,w=w,h=h,st=st,at=at,man=1))
    # U 形楼梯：r 是梯井，side 是上下的口在哪边；up=1 这层往上，dn=1 从下面上来
    def st(s,r,side='S',kind='U',up=1,dn=0,flip=0,room='楼梯',**o):
        q=dict(r=R4(r),side=side,kind=kind,up=up,dn=dn,flip=flip,**o);s.f['sts'].append(q)
        if room:s.rm(room,'stair',r,o.get('items',[]),open=side)
        return q
    def col(s,u,v,r=.35,h=None,m='stone',sq=0):s.f['cols'].append(dict(u=r2(u),v=r2(v),r=r,h=h,m=m,sq=sq))
    # 一排房间 + 过道。ax：房间沿哪个方向排；cs：过道在哪边。L=[(名,类,宽|None,家具,选项)]
    def corr(s,r,ax,cs,cw,L,name='过道',items=(),two=1,nodoor=()):
        u0,v0,u1,v1=r
        if ax=='u':
            c=[u0,v0,u1,v0+cw] if cs=='S' else [u0,v1-cw,u1,v1];q=[u0,v0+cw+TI,u1,v1] if cs=='S' else [u0,v0,u1,v1-cw-TI];a,b=u0,u1
        else:
            c=[u0,v0,u0+cw,v1] if cs=='W' else [u1-cw,v0,u1,v1];q=[u0+cw+TI,v0,u1,v1] if cs=='W' else [u0,v0,u1-cw-TI,v1];a,b=v0,v1
        s.rm(name,'pass',c,items);s.row(q,ax,cs,L,two);return c
    def row(s,q,ax,cs,L,two=1):
        a,b=(q[0],q[2]) if ax=='u' else (q[1],q[3]);fx=sum(x[2] or 0 for x in L);fr=[x for x in L if not x[2]];w=(b-a-TI*(len(L)-1)-fx)/max(1,len(fr));t=a
        for j,x in enumerate(L):
            o=dict(x[4]) if len(x)>4 else {};e=b if j==len(L)-1 else t+(x[2] or w);rr=[t,q[1],e,q[3]] if ax=='u' else [q[0],t,q[2],e];dd=rr[3]-rr[1] if ax=='u' else rr[2]-rr[0];wd=e-t
            if x[1]=='stair':s.st(rr,cs,**{k:v for k,v in o.items()},room=x[0])
            else:
                it=x[3]
                if callable(it):it=it(rr[2]-rr[0],rr[3]-rr[1],ax,cs)
                s.rm(x[0],x[1],rr,it,**(dict(opt=1) if s.place=='城外' else {}),**{k:v for k,v in o.items() if k not in('dw','dh','dc')});at={'S':q[1]-TI/2,'N':q[3]+TI/2,'W':q[0]-TI/2,'E':q[2]+TI/2}[cs];dw=o.get('dw',1.0)
                cs_=o['dc'] if 'dc' in o else [t+1.0,e-1.0] if two and wd>6.5 else [(t+e)/2] if wd<2.6 else [t+.95]
                for c in ([cs_] if not isinstance(cs_,list) else cs_):c=c if 'dc' not in o else t+c;s.d(*((c,at) if ax=='u' else (at,c)),dw,o.get('dh',2.15))
            t=e+TI
    # —— 完工 ——
    def finish(s):
        for fi,f in enumerate(s.fl):
            ms=[m for i,m in enumerate(s.masses) if (i in f['ms'] if f['ms'] is not None else m['z0']<=f['z']+.1 and m['z1']>=f['z']+min(f['H'],2.4)-.4)];f['_ms']=ms;assert ms,(s.name,fi)
            out=unary_union([s.shp(m) for m in ms]);f['_out']=out
            f['_vo']=unary_union([box(*q) for q in f['vo']]) if f['vo'] else Polygon()
            rs=[]
            for m in f['rooms']:
                g=box(*m['r'])
                if m.get('round'):r=m['r'];g=circ(((r[0]+r[2])/2,(r[1]+r[3])/2),(r[2]-r[0])/2,m['round'],math.pi/m['round'])
                for q in m.get('cut',[]):g=g.difference(box(*q))
                for q in m.get('add',[]):g=g.union(box(*q))
                m['_g']=g
                if g.difference(out.buffer(.01)).area>.05:s.err.append((f['name'],m['n'],'房间伸出外墙',round(g.difference(out).area,1)))
                for a in rs:
                    if a['_g'].intersection(g).area>.02:s.err.append((f['name'],m['n'],a['n'],'房间相叠',round(a['_g'].intersection(g).area,2)))
                rs.append(m)
            U=unary_union([m['_g'] for m in rs]) if rs else Polygon();f['_U']=U
            for m in rs:
                c=m['_g'].representative_point() if not m.get('mi') else None
                m['H']=next((f['mh'].get(i,f['H']) for i,x in enumerate(s.masses) if x in ms and s.shp(x).contains(c)),f['H'])
            ops=[]
            def side(p,dx,dy):
                for t in np.arange(0,1.6,.05):
                    q=Point(p[0]+dx*t,p[1]+dy*t)
                    if U.contains(q):return t,'in'
                    if not out.contains(q) :return t,'out'
                return None
            for d in f['doors']:
                p=d['p'];best=None
                for ax,(dx,dy) in(('u',(0,1)),('v',(1,0))):
                    a,b=side(p,-dx,-dy),side(p,dx,dy)
                    if a and b and not(a[1]==b[1]=='out'):
                        g=a[0]+b[0]
                        if best is None or g<best[0]:best=(g,ax,a,b)
                if not best:s.err.append((f['name'],'门没有落在墙上',p));continue
                g,ax,a,b=best
                if g>1.8:s.err.append((f['name'],'门的墙太厚',p,g))
                d['ax']=ax;i=1 if ax=='u' else 0;lo,hi=p[i]-a[0],p[i]+b[0];c=p[1-i];d['at'],d['th'],d['c']=r2((lo+hi)/2),r2(hi-lo),r2(c)
                d['r']=[c-d['w']/2,lo-.06,c+d['w']/2,hi+.06] if ax=='u' else [lo-.06,c-d['w']/2,hi+.06,c+d['w']/2]
                d['ext']=a[1]=='out' or b[1]=='out';d['face']=None
                if d['ext']:d['face']=({'u':'S','v':'W'} if a[1]=='out' else {'u':'N','v':'E'})[ax];d['at']=r2(lo if a[1]=='out' else hi)
                if U.intersection(box(*d['r'])).area<d['w']*.02:s.err.append((f['name'],'门两边不通',p))
                ops.append((box(*d['r']),0,d['h']))
            for m in rs:
                if m.get('open'):  # 楼梯间：口子那面敞开
                    r=m['r'];F=m['open'];w=.25
                    q={'S':[r[0]+.05,r[1]-.25,r[2]-.05,r[1]+.02],'N':[r[0]+.05,r[3]-.02,r[2]-.05,r[3]+.25],'W':[r[0]-.25,r[1]+.05,r[0]+.02,r[3]-.05],'E':[r[2]-.02,r[1]+.05,r[2]+.25,r[3]-.05]}[F];m['oq']=q;ops.append((box(*q),0,min(f['H']-.3,2.5)))
            s.autowin(f,fi,out,U)
            for w in f['wins']:
                a,n=w['at'],ROT[w['face']];t=w['t']+.06;c,hw=w['c'],w['w']/2
                q=[c-hw,a-.05 if w['face']=='S' else a-t,c+hw,a+t if w['face']=='S' else a+.05] if w['face'] in'SN' else [a-.05 if w['face']=='W' else a-t,c-hw,a+t if w['face']=='W' else a+.05,c+hw];w['r']=R4(q);ops.append((box(*q),w['z0'],w['z0']+w['h']))
            wall=out.difference(U);wall=wall.difference(f['_vo']);f['_wall']=wall
            HM=lambda i:f['mh'].get(i,f['H']);H=max(HM(s.masses.index(m)) for m in ms);zs=sorted({0,H}|{HM(s.masses.index(m)) for m in ms}|{r2(z) for o in ops for z in o[1:] if 0<z<H});f['bands']=[]
            f['_ops']=ops
            for a,b in zip(zs,zs[1:]):
                if b-a<.02:continue
                g=wall.difference(unary_union([o[0] for o in ops if o[1]<b-.01 and o[2]>a+.01]+[Polygon()]));lst=[];left=g
                for mi,m in enumerate(sorted(ms,key=lambda m:-HM(s.masses.index(m)))):
                    q=left.intersection(s.shp(m));left=left.difference(s.shp(m).buffer(.001))
                    i=s.masses.index(m)
                    if q.area>.003 and a<HM(i)-.01 and i not in f['nb']:lst.append([i,polys(q)])
                f['bands'].append(dict(z0=a,z1=b,m=lst))
            f['cut']=polys(wall.difference(unary_union([o[0] for o in ops if o[1]<1.2<o[2]]+[Polygon()])))
        for f in s.fl:      # 楼梯好不好走
            for q in f['sts']:
                if not q['up'] or q['kind']=='sp':continue
                r=q['r'];W,L=(r[2]-r[0],r[3]-r[1]) if q['side'] in'SN' else (r[3]-r[1],r[2]-r[0]);H=q.get('H') or f['H'];n=math.ceil(H/.18);q['n'],q['rise']=n,round(H/n,3)
                if q['kind']=='U':a=math.ceil(n/2);lw=min(1.25,W/2-.05);ld=max(1.05,min(lw,L-a*.26));t=min(.31,(L-ld)/(a-1))
                else:t=min(.32,L/n);lw=W
                q['run'],q['fw']=round(t,3),round(lw,2)
                if t<.245 or lw<1.0:s.err.append((f['name'],'楼梯太陡或太窄',r,'踏面',round(t,2),'宽',round(lw,2)))
        s.arrange()
        # 太空的房间：在最空的地方补一件，还空就再补
        for fi,f in enumerate(s.fl):
            for m in f['rooms']:
                L=FILL.get(m.get('fill',m['k']))
                if not L or m.get('nofill'):continue
                lim=m.get('lim',1.75);R=random.Random(s.id+len(m['n'])+fi);n0=R.randrange(9)
                for t in range(14):
                    if (m.get('free') or 0)<=lim:break
                    cx,cy=m['at'];ok=False
                    for q in range(len(L)):
                        n=L[(n0+t+q)%len(L)];w,d,h,_=KS[n]
                        for F in('SE' if (n0+t)%2 else 'ES'):
                            a,c=(d,w) if F in'WE' else (w,d);r=[cx-a/2,cy-c/2,cx+a/2,cy+c/2]
                            if math.hypot(a,c)/2>m['free']-.62:continue
                            if not m['_g'].buffer(.03).contains(box(*r)) or any(ov(r,x['r']) for x in f['furn']) or any(ov(r,z) for z in f['_zone']) or f['_vo'].intersects(box(*r)):continue
                            ok=dict(n=n,r=R4(r),F=F,h=h,rm=m['n'],i=(s.id+len(f['furn']))%3);break
                        if ok:break
                    if not ok:break
                    f['furn'].append(ok);s.walk(fi)
        if getattr(s,'shel',0) and not any(e.get('dup') for e in s.ex):s.ex+=[dict(k='furn',n=x['n'],r=x['r'],F=x['F'],h=x['h'],i=x['i'],z=s.fl[0]['z'],dup=1) for x in s.fl[0]['furn']]
        s.err=list(dict.fromkeys(map(lambda e:tuple(str(x) for x in e),s.err)));return s
    def autowin(s,f,fi,out,U):
        man=[w for w in f['wins']];new=[]
        for w in man:      # 手放的窗：找墙
            n=ROT[w['face']]
            if w['at'] is None:
                b=out.bounds;ln=[b[1],b[3],b[0],b[2]]['SNWE'.index(w['face'])];w['at']=r2(ln)
            P=lambda t:Point(w['c'],w['at']-n[1]*t) if w['face'] in'SN' else Point(w['at']-n[0]*t,w['c']);w['t']=next((r2(t) for t in np.arange(.2,1.6,.05) if U.contains(P(t))),TO)
        for m in f['rooms']:
            if m['k'] in('void','stair0') or m.get('nowin'):continue
            r=m['r'];sm=m['k'] in('wc','bath','store');W=m.get('win') or ((.6,.8,1.5,s.win[3]) if sm else s.win);ww,wh,sl,sty=W;wh=min(wh,m['H']-sl-.35)
            if m['k']=='stair':sl,wh=1.3,min(1.4,f['H']-1.7)
            for F in 'SNWE':
                if F in m.get('nof',''):continue
                n=ROT[F];a,c=(r[0],r[2]) if F in'SN' else (r[1],r[3]);e={'S':r[1],'N':r[3],'W':r[0],'E':r[2]}[F];k=max(1,int((c-a)/(ww*m.get('gap',s.o.get('gap',1.9))+.5)));k=min(k,2) if sm else k
                if c-a<ww+.4:continue
                for i in range(k):
                    x=a+(c-a)*(i+.5)/k;P=lambda t,dx=0:Point(x+dx,e+n[1]*t) if F in'SN' else Point(e+n[0]*t,x+dx)
                    T=next((t for t in np.arange(.2,.95,.05) if all(not out.buffer(.001).contains(P(t,q)) for q in(-ww/2-.1,0,ww/2+.1))),None)
                    if T is None or U.contains(P(T-.1)) or T>.7:continue
                    if U.distance(P(T+.0))>.9:continue
                    at=e+(n[1] if F in'SN' else n[0])*T;T=round(T,2)
                    bx=(x-ww/2-.25,x+ww/2+.25)
                    if any(d.get('face')==F and abs(d['at']-at)<.8 and d['c']-d['w']/2<bx[1] and d['c']+d['w']/2>bx[0] and d['h']>sl for d in f['doors']):continue
                    if any(w['face']==F and abs(w['at']-at)<.3 and abs(w['c']-x)<(w['w']+ww)/2+.15 for w in man+new):continue
                    # 别的矮一点的体量贴在外面
                    new.append(dict(face=F,c=r2(x),z0=sl,w=ww,h=r2(wh),st=sty,at=r2(at),t=T,room=m['n']))
        f['wins']+=new
    # 家具
    def furnish(s,f,fi):
        R=random.Random(s.id*13+fi+getattr(s,'sd',0)*101);f['furn']=[]
        zone=[]
        for d in f['doors']:
            if 'at' not in d:continue
            r=d['r'];zone.append([r[0]-.02,r[1]-.95,r[2]+.02,r[3]+.95] if d['ax']=='u' else [r[0]-.95,r[1]-.02,r[2]+.95,r[3]+.02])
        for q in f['sts']:
            r=q['r'];F=q['side'];zone.append(r);zone.append({'S':[r[0],r[1]-1.2,r[2],r[1]],'N':[r[0],r[3],r[2],r[3]+1.2],'W':[r[0]-1.2,r[1],r[0],r[3]],'E':[r[2],r[1],r[2]+1.2,r[3]]}[F])
        f['_zone']=zone
        cb=[[c['u']-c['r'],c['v']-c['r'],c['u']+c['r'],c['v']+c['r']] for c in f['cols']]
        for m in f['rooms']:
            r=m['r'];mine=[];auto=[]
            def put(n,cx,cy,F,t=None,why=1):
                w,d,h,fr=KS[n];w,d=(d,w) if F in'WE' else (w,d);q=[cx-w/2,cy-d/2,cx+w/2,cy+d/2]
                e=None
                if not m['_g'].buffer(.03).contains(box(*q)):e='出界'
                elif h<2.6 and any(ov(q,z) for z in zone) or h>=2.6 and any(ov(q,z) for z in zone):e='挡门或楼梯'
                elif any(ov(q,z) for z in cb):e='撞柱子'
                elif f['_vo'].intersects(box(*q)) and f['_vo'].intersection(box(*q)).area>.02:e='在洞口上'
                elif any(ov(q,x['r']) for x in mine if '慢慢走的地台' not in (n,x['n'])):e='相叠'
                if e:
                    if why:s.err.append((f['name'],m['n'],n,e,R4([cx-r[0],cy-r[1]])))
                    return False
                mine.append(dict(n=n,r=R4(q),F=F,h=h,rm=m['n'],i=t if t is not None else (s.id+len(f['furn'])+len(mine))%3));return True
            for it in m['items']:
                if isinstance(it,str):auto.append(it);continue
                if it[0]=='G':      # 一排排
                    _,n,nx,ny,gx,gy,F=it[:7];q=it[7] if len(it)>7 else [0,0,r[2]-r[0],r[3]-r[1]];cx,cy=r[0]+(q[0]+q[2])/2,r[1]+(q[1]+q[3])/2;sk=it[8] if len(it)>8 else ()
                    for j in range(ny):
                        for i in range(nx):
                            if (i,j) in sk:continue
                            put(n,cx+(i-(nx-1)/2)*gx,cy+(j-(ny-1)/2)*gy,F,why=0 if len(it)>9 else 1)
                elif it[0]=='A':put(it[1],it[2],it[3],it[4],*(it[5:6]))
                else:
                    _,n,u,v,F=it[:5];W_,D_=r[2]-r[0],r[3]-r[1];u=u if u>=0 else W_+u;v=v if v>=0 else D_+v;w,d,h,fr=KS[n];w,d=(d,w) if F in'WE' else (w,d)
                    if u==0:u=w/2
                    if v==0:v=d/2
                    u=min(u,W_-w/2);v=min(v,D_-d/2);u=max(u,w/2);v=max(v,d/2);put(n,r[0]+u,r[1]+v,F)
            if m.get('round'):      # 圆房间：贴着圆墙找位置
                Rn=(r[2]-r[0])/2*math.cos(math.pi/m['round'])+.02;Rn=Rn*Rn
                cr=((r[0]+r[2])/2,(r[1]+r[3])/2)
                for n in auto:
                    w,d,h,fr=KS[n];C=[]
                    for F in 'SNWE':
                        a,c=(d,w) if F in'WE' else (w,d);fx,fy=ROT[F]
                        for x in np.arange(r[0]+a/2,r[2]-a/2+.01,.1 if r[2]-r[0]<11 else .3):
                            for y in np.arange(r[1]+c/2,r[3]-c/2+.01,.1 if r[2]-r[0]<11 else .3):
                                if (x-cr[0])*fx+(y-cr[1])*fy>.1:continue
                                q=[x-a/2,y-c/2,x+a/2,y+c/2]
                                if max(abs(q[0]-cr[0]),abs(q[2]-cr[0]))**2+max(abs(q[1]-cr[1]),abs(q[3]-cr[1]))**2>Rn or any(ov(q,z) for z in zone+cb+[k['r'] for k in mine]):continue
                                C.append((-math.hypot(x-cr[0],y-cr[1])+R.random()*.15,F,q))
                    if not C:s.err.append((f['name'],m['n'],n,'圆墙边放不下'));continue
                    _,F,q=min(C);mine.append(dict(n=n,r=R4(q),F=F,h=h,rm=m['n'],i=(s.id+len(f['furn'])+len(mine))%3))
                auto=[]
            for n in auto:
                w,d,h,fr=KS[n];C=[]
                for F in 'SNWE':        # F = 正面朝哪边，背靠对面的墙
                    a,c=(r[0],r[2]) if F in'SN' else (r[1],r[3])
                    if c-a<w:continue
                    for t in np.arange(a+w/2+.02,c-w/2,.15 if c-a<24 else .6):
                        if F=='S':q=[t-w/2,r[3]-d,t+w/2,r[3]];fz=[q[0],q[1]-max(fr,.6),q[2],q[1]]
                        elif F=='N':q=[t-w/2,r[1],t+w/2,r[1]+d];fz=[q[0],q[3],q[2],q[3]+max(fr,.6)]
                        elif F=='W':q=[r[2]-d,t-w/2,r[2],t+w/2];fz=[q[0]-max(fr,.6),q[1],q[0],q[3]]
                        else:q=[r[0],t-w/2,r[0]+d,t+w/2];fz=[q[2],q[1],q[2]+max(fr,.6),q[3]]
                        if any(ov(q,z) for z in zone+cb+[x['r'] for x in mine]) or any(ov(fz,x['r']) for x in mine):continue
                        if any(ov(q,x['fz']) for x in mine if 'fz' in x):continue
                        if not m['_g'].buffer(.03).contains(box(*q)):continue
                        bf={'S':'N','N':'S','W':'E','E':'W'}[F];wn=sum(1 for x in f['wins'] if x['face']==bf and x['z0']<h-.1 and abs(x['c']-t)<(x['w']+w)/2 and abs(x['at']-{'N':r[3],'S':r[1],'E':r[2],'W':r[0]}[bf])<.9)
                        if wn and h>1.3:continue
                        C.append((wn*.8+R.random()+(-.35 if min(t-w/2-a,c-t-w/2)<.2 else 0),t,F,q,fz))
                if not C:
                    if not m.get('opt'):s.err.append((f['name'],m['n'],n,'靠墙放不下'))
                    continue
                _,t,F,q,fz=min(C);mine.append(dict(n=n,r=R4(q),F=F,h=h,rm=m['n'],i=(s.id+len(f['furn'])+len(mine))%3,fz=fz))
            for x in mine:x.pop('fz',None)
            f['furn']+=mine
    # 走一遍：身宽 0.58
    def walk(s,one=None):
        g=.1
        for fi,f in enumerate(s.fl):
            if one is not None and fi!=one:continue
            b=f['_out'].bounds;nx,ny=int((b[2]-b[0]+3)/g),int((b[3]-b[1]+3)/g);X0,Y0=b[0]-1.5,b[1]-1.5
            from PIL import Image,ImageDraw
            im=Image.new('1',(nx,ny),1);dr=ImageDraw.Draw(im);P=lambda p:[((x-X0)/g,(y-Y0)/g) for x,y in p]
            wl=f['_wall'].difference(unary_union([o[0] for o in f['_ops'] if o[1]<.3]+[Polygon()])).union(f['_vo'] if not f['_vo'].is_empty else Polygon())
            for p in polys(wl):
                dr.polygon(P(p[0]),fill=0)
                for h in p[1:]:dr.polygon(P(h),fill=1)
            # 画洞会把洞里的小墙盖掉，再补一次小块
            for p in sorted(polys(wl),key=lambda p:-Polygon(p[0]).area)[1:]:
                dr.polygon(P(p[0]),fill=0);[dr.polygon(P(h),fill=1) for h in p[1:]]
            for x in f['furn']:
                if KS[x['n']][2]<.1 or x['n'] in WALKON:continue
                r=x['r'];dr.rectangle(P([(r[0],r[1]),(r[2],r[3])]),fill=0)
            for c in f['cols']:dr.ellipse(P([(c['u']-c['r'],c['v']-c['r']),(c['u']+c['r'],c['v']+c['r'])]),fill=0)
            for q in f['sts']:dr.rectangle(P([(q['r'][0],q['r'][1]),(q['r'][2],q['r'][3])]),fill=0)
            a=np.array(im);n=3;yy,xx=np.ogrid[-n:n+1,-n:n+1];a=~ndimage.binary_dilation(~a,structure=xx*xx+yy*yy<=8.4)
            L,_=ndimage.label(a);at=lambda p:L[min(max(int((p[1]-Y0)/g),0),ny-1),min(max(int((p[0]-X0)/g),0),nx-1)]
            st=[]
            if f['z']==0 or f.get('ground'):st+=[at((d['p'][0]+ROT[d['face']][0]*1.1,d['p'][1]+ROT[d['face']][1]*1.1)) for d in f['doors'] if d.get('ext')]
            for q in f['sts']:
                r=q['r'];F=q['side'];c=((r[0]+r[2])/2,(r[1]+r[3])/2);e={'S':(c[0],r[1]-.6),'N':(c[0],r[3]+.6),'W':(r[0]-.6,c[1]),'E':(r[2]+.6,c[1])}[F]
                if fi or q['dn']:st.append(at(e))
                elif not at(e):s.err.append((f['name'],'楼梯口站不了'))
            for e in f.get('enter',[]):st.append(at(e))
            ok={x for x in st if x}
            if not ok:s.err.append((f['name'],'没有入口能走进来'));continue
            G=np.isin(L,list(ok))
            for q in f['sts']:
                r=q['r'];F=q['side'];c=((r[0]+r[2])/2,(r[1]+r[3])/2);e={'S':(c[0],r[1]-.6),'N':(c[0],r[3]+.6),'W':(r[0]-.6,c[1]),'E':(r[2]+.6,c[1])}[F]
                if at(e) not in ok:s.err.append((f['name'],'走不到楼梯',q['r']))
            def area(r,pad=0):
                x0,y0,x1,y1=[int(t) for t in((r[0]-pad-X0)/g,(r[1]-pad-Y0)/g,(r[2]+pad-X0)/g,(r[3]+pad-Y0)/g)];return G[max(y0,0):max(y1,0)+1,max(x0,0):max(x1,0)+1]
            D=ndimage.distance_transform_edt(a)*g+.29
            for m in f['rooms']:
                if m['k'] in('void','stair') or m.get('nowalk'):continue
                if area(m['r']).sum()<4:s.err.append((f['name'],m['n'],'走不进去'));continue
                r=m['r'];x0,y0,x1,y1=[int(t) for t in((r[0]-X0)/g,(r[1]-Y0)/g,(r[2]-X0)/g,(r[3]-Y0)/g)];q=D[max(y0,0):y1,max(x0,0):x1]
                if not q.size:s.err.append((f['name'],m['n'],'房间尺寸不对',r));continue
                k=np.unravel_index(q.argmax(),q.shape);m['free']=r2(q.max());m['at']=(X0+(x0+k[1])*g,Y0+(y0+k[0])*g)
            for x in f['furn']:
                if x['n'] in WALKON or KS[x['n']][3]<0:continue
                if not area(x['r'],.45).any():
                    if any(m['n']==x['rm'] and m.get('opt') for m in f['rooms']):x['_bad']=1;continue
                    s.err.append((f['name'],x['rm'],x['n'],'走不到旁边',x['r']))
    # 摆家具、走一遍；要紧的东西（床、马桶）放不下就换一种摆法
    def arrange(s):
        base=list(s.err);best=None
        for sd in range(14 if any(m.get('opt') for f in s.fl for m in f['rooms']) else 1):
            s.sd=sd;s.err=list(base)
            for fi,f in enumerate(s.fl):s.furnish(f,fi)
            s.walk()
            for _ in range(3):
                if not any(x.get('_bad') for f in s.fl for x in f['furn']):break
                for f in s.fl:f['furn']=[x for x in f['furn'] if not x.pop('_bad',0)]
                s.err=list(base);s.walk()
            want=[(f['name'],m['n'],n) for f in s.fl for m in f['rooms'] if m.get('opt') for n in {q if isinstance(q,str) else q[1] for q in m['items']} if not any(x['rm']==m['n'] and x['n']==n for x in f['furn'])]
            ess=[w for w in want if '床' in w[2] and '床头' not in w[2] or w[2] in('马桶','小洗手盆','洗手台') or '灶' in w[2] and '壁' not in w[2]]
            sc=(len(s.err)-len(base))*10+len(ess)*4+len(want)
            if best is None or sc<best[0]:best=(sc,sd,[dict(f_=f['furn']) for f in s.fl],list(s.err),ess)
            if sc==0:break
        if best[1]!=s.sd:
            s.sd=best[1];s.err=list(base)
            for fi,f in enumerate(s.fl):s.furnish(f,fi);f['furn']=best[2][fi]['f_']
            s.err=list(base);s.walk()
        s.err+=[(a,b,c,'要紧的没有放进去') for a,b,c in best[4]]
    def dump(s):
        c=lambda o:{k:(R4(v) if k in('r','oq') else v) for k,v in o.items() if not k.startswith('_') and k not in('items','p','man','at' if 'k' in o and 'n' in o else '_')}
        F=[]
        for f in s.fl:
            q=c(f);q['rooms']=[dict(c(m),g=polys(m['_g'].difference(f['_vo']) if m['k']!='void' else m['_g'])) for m in f['rooms']];q['doors']=[c(d) for d in f['doors'] if 'at' in d];q['wins']=[c(w) for w in f['wins']];q['slab']=polys(f['_out'].difference(f['_vo']));q['cut']=f['cut'];F.append(q)
        return dict(id=s.id,ids=s.ids,key=s.key,name=s.name,use=s.use,who=s.who,line=s.line,place=s.place,z0=s.z0,pos=dict(x=r2(s.fr.x),y=r2(s.fr.y),a=round(s.fr.a,4)),traces=s.traces,masses=s.masses,floors=F,ex=s.ex,o=s.o,cams=s.cams)
WALKON={'地毯','铁轨','药圃','地上的水沟','慢慢走的地台'}

FILL=dict(study=['阅读桌','地毯桌椅','圆饭桌','棋桌','大圆桌'],living=['地毯桌椅','圆饭桌','饭桌','棋桌','咖啡桌椅'],work=['大工作台','工作台','木箱','货桌','麻袋','工具车'],store=['旧物箱堆','木箱','货桌','麻袋','木箱'],shop=['货桌','货桌','木箱','花草台'],ware=['货堆','桶堆','货堆','麦袋堆','旧物箱堆'],kitchen=['备菜台','长饭桌和长凳','货桌','木箱'])
