# coach parks for the sights, and car parks for sights that have none: added to sites51.json
import json,math
exec(open('/tmp/bt/cand52.py').read().split("dt=cKDTree(D)")[0])
from shapely.geometry import Point as Pt,Polygon as Pg,LineString as Ls
from shapely import STRtree as Tr
from shapely.affinity import rotate as _ro
J=[s for s in json.load(open('/tmp/h/sites51.json')) if s.get('from')!='more52'];rb=json.load(open('/tmp/h/roundabouts.json'))
VIS=eval(open('/tmp/h/list51.py').read().split('_VIS51=')[1].split('\n')[0])
POI={p['n']:(p['x'],p['y']) for p in W['pois']}
CO=[(n,POI[n],520) for n in sorted(VIS) if n in POI]
CAR=[('温泉谷',30),('温泉谷',22),('渔获市场',12),('千层田',16),('修道院',12),('雪笠站',12),('北角冷库',12),('雪松小学',12),('海风小学',12),('北角小学',12),('千层湾小学',12),('北角鱼罐头厂',10),('极光毛毯厂',12),('半山石板场',10),('海门铆钉厂',12),('海豹滩',12),('瀑布看台',10)]
exec(open('/tmp/bt/filt51.py').read())
zk=cKDTree([p[1:3] for p in W['pts'] if p[0][:3]=='zeb' and p[0][3:].isdigit()]);nk=cKDTree([(q['x'],q['y'],) for q in rb])
def rc(s): 
    t,n=s['t'],s['n'];a,b=s['size'][0]/2+3,s['size'][1]/2+3;return Pg([(s['x']+t[0]*u*a+n[0]*v*b,s['y']+t[1]*u*a+n[1]*v*b) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
SR=[rc(s) for s in J];PB=[r['l'].buffer(r['w']/2+3.5) for r in W['roads'] if r['c'] not in('main','street','lane','rural','hw','ramp') and not r.get('tn')]+[g.buffer(1) for g in list(W['surf']['w'])];PT_=Tr(PB);PS_=Tr([b['g'] for b in W['blds']]);MB=[g for r in W['roads'] if r['c'] in('main','street','lane','rural','hw','track') and r.get('br') and any(hasattr(b,'length') for b in r['br']) for b in r['br'] if hasattr(b,'length') for g in [b.buffer(12)]];MT=Tr(MB)
bk_=cKDTree([p[1:3] for p in W['pts'] if p[0]=='busbox' or p[0].startswith('bs_')]);IC=Tr([a['g'].buffer(4) for a in W['areas'] if a['k'] in('ice','rink','icerink','frozen','lakeice','skate')] or [Pt(0,0)])
RR=[(Ls([z[:2] for z in r['l'].coords]),r) for r in W['roads'] if r['c'] in('main','street','rural','hw','lane') and not r.get('tn') and r['l'].length>20];RT=Tr([l for l,_ in RR])
def rc0(x,y,t,n,a,b): return Pg([(x+t[0]*u*a/2+n[0]*v*b/2,y+t[1]*u*a/2+n[1]*v*b/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
def find(q,rad,sizes,minw,coach,rep=0):
    best=None
    for i in RT.query(Pt(q),predicate='dwithin',distance=rad):
        l,r=RR[int(i)]
        if r['w']<minw or coach and r['c']=='lane': continue
        s=10
        while s<l.length-10:
            c=l.interpolate(s);s+=7
            if math.dist((c.x,c.y),q)>rad: continue
            c2=l.interpolate(s-6);h=math.dist((c.x,c.y),(c2.x,c2.y)) or 1;t=((c2.x-c.x)/h,(c2.y-c.y)/h)
            if min(s-7,l.length-s+7)<18: continue
            for sd in(1,-1):
                n=(-t[1]*sd,t[0]*sd)
                for a,b in sizes:
                    for off in(1.2,4.2,7):
                        o=r['w']/2+off+b/2;x,y=c.x+n[0]*o,c.y+n[1]*o;w=math.dist((x,y),q)
                        if best and w>best[0]+60: continue
                        u,v=np.meshgrid(np.linspace(-a/2,a/2,int(a/1.9)+1),np.linspace(-b/2,b/2,int(b/1.9)+1));X=x+t[0]*u+n[0]*v;Y=y+t[1]*u+n[1]*v;I,K=(X/2).astype(int),(Y/2).astype(int)
                        F=FR[K,I]
                        if (F==0).any() if not rep else (RE[K,I]==0).any(): continue
                        if not rep and (F==2).mean()>.04: continue
                        nb=[W['blds'][int(j)] for j in PS_.query(rc0(x,y,t,n,a,b),predicate='intersects')] if rep else []
                        if len([g for g in nb if g['k']!='shed'])>2 or any(g.get('who') or g.get('n') or g['k']=='shop' for g in nb): continue
                        hh=HT[K//3,I//3];sl=float(hh.max()-hh.min());mt=math.dist((x,y),(11500,3300))<2200
                        if sl>(b*.33 if mt else b*.2): continue
                        sc=w+sl*(6 if mt else 16)+(off-1.2)*4+((F==2).mean()*60)+(F==4).mean()*20+(F==3).mean()*10+len(nb)*35
                        if best and sc>=best[0]: continue
                        e=(c.x+n[0]*(r['w']/2),c.y+n[1]*(r['w']/2))
                        if zk.query(e)[0]<11 or bk_.query(e)[0]<14 or min(math.dist(e,(z['x'],z['y']))-z['半径'] for z in rb)<30: continue
                        s_=dict(x=x,y=y,t=t,n=n,size=(a,b));R_=rc(s_)
                        if any(R_.intersects(g) for g in SR) or len(PT_.query(rc0(x,y,t,n,a,b),predicate='intersects')) or len(IC.query(R_,predicate='intersects')) or not okay(x,y,*t,*n,a+4,b+3) or len(MT.query(R_,predicate='intersects')) : continue
                        
                        if rep and (a,b)==(11,25):
                            hl=hall(x,y,*t,*n,11,25)
                            if hl is None: continue
                            s_['hall']=hl
                        best=(sc,s_,off,int(i),sl,w)
    return best
out=[];T0=time.time()
def add(b,kd,need,who):
    s_=b[1];s=dict(kd=kd,hall=s_.get('hall'),x=round(s_['x'],2),y=round(s_['y'],2),t=list(s_['t']),n=list(s_['n']),size=list(s_['size']),lev=3 if kd=='ug' else 1,need=need,who=who,off=b[2],reg=reg((s_['x'],s_['y'])),st=min(J,key=lambda q:math.dist((q['x'],q['y']),(s_['x'],s_['y'])))['st'],sl=round(b[4],1));s['from']='more52'
    for k in J[0]:
        s.setdefault(k,J[0][k] if k in('md','big') else None)
    SR.append(rc(s_));out.append(s)
for n,q in CAR:
    if n not in POI: print('no poi',n);continue
    b=find(POI[n],430,[(46,26),(26,20.5),(26,14.6),(20.5,14.6)] if q>24 else [(26,20.5),(26,14.6),(20.5,14.6)],4,0)
    if b: add(b,'lot',q,{n:q});print(n,q,'at',round(b[5]),'size',b[1]['size'],'slope',round(b[4],1))
    else: print('NONE',n)
for x,y,q in json.load(open('/tmp/bt/left52.json')):
    b=find((x,y),330,[(46,26),(26,20.5),(26,14.6)] if q>20 else [(26,20.5),(26,14.6),(20.5,14.6)],3.4,0)
    if b: add(b,'lot',q,{'住家':q});print('homes',x,y,q,'at',round(b[5]),b[1]['size'],round(b[4],1))
    else: print('NONE homes',x,y,q)
for x,y,q in json.load(open('/tmp/bt/far52.json')):
    b=find((x,y),170,[(26,20.5),(26,14.6),(20.5,14.6)],4,0)
    k='lot'
    if not b or q>22:
        c=find((x,y),170,[(11,25)],4,0,1) if q>18 else None;k='ug'
        if not c and reg((x,y)) in('星川','枫林城','白鹤城','灯河港','长桥镇','樱花小镇'): c=find((x,y),200,[(9,15)],4,0,1);k='tw'
        if c: b=c
        else: k='lot'
    if not b: b=find((x,y),270,[(26,20.5),(26,14.6),(20.5,14.6)],4,0);k='lot'
    if b: add(b,k,q,{'住家':q});print('far',x,y,q,k,'at',round(b[5]),b[1]['size'],round(b[4],1))
    else: print('NONE far',x,y,q)
print(round(time.time()-T0));DN=[]
CB=[]
for n,q,rad in CO:
    near=[(math.dist((s['x'],s['y']),q),s) for s in out if s['kd']=='coach'];near=min(near,key=lambda z:z[0],default=(9e9,))
    if near[0]<420: near[1]['who'][n]=2;near[1]['need']+=2;continue
    b=find(q,rad,[(30,27),(19,27)],5.6,1)
    if b: add(b,'coach',2,{n:2});print('coach',n,round(b[5]),b[1]['size'],round(b[4],1),round(time.time()-T0))
    else: DN.append(n)
print('none',DN,len(out),round(time.time()-T0));json.dump(J+out,open('/tmp/h/sites52.json','w'),ensure_ascii=False)
