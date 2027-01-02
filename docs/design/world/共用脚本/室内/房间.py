# 把 装修/*.json 跟 里面/*.json 对起来，读出每一间的墙、门窗、家具（连 转椅子）和东西的占地。别的脚本 from 房间 import *
# norm(x)：P 房间形状，F 家具 [(名,形状,高,正面,离地)]，op 门窗，wl 墙上和台面的东西，ob 楼梯
import sys,json,math,re,collections,pickle,glob,os
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box as sbox,MultiPolygon
from shapely.affinity import rotate,translate
from shapely import prepare,contains_xy
from shapely.ops import unary_union
R=sys.argv[1].rstrip('/')+'/'      # 第一个参数永远是 codex 夹
LIB={}
for e in json.load(open(R+'共用/装修/东西/清单.json')):
    for k,v in e['文件'].items(): LIB[k]=v['盒']
def libbox(n):
    if n in LIB: return LIB[n]
    b=re.sub(r'_\d+$','',n)
    return LIB.get(b)
FACE={'前':(0,1),'后':(0,-1),'左':(1,0),'右':(-1,0)}   # 背靠 → 正面朝
SEAT=[(re.compile('沙发|坐榻|长榻|懒人|船舱座|围炉和坐垫|软垫|沙发床'),1.0),(re.compile('扶手椅|靠椅|圆背椅|开背椅|藤椅|摇椅|躺椅|秋千椅|吊椅|吊床|箱椅|高背椅|厚圆毯|头等车'),.9),(re.compile('长凳|长椅|坐垫|灰泥长凳|土台'),.7),(re.compile('床(?!头|边|单)'),.6),(re.compile('凳|椅|饭桌'),.35)]
NOTSEAT=re.compile('床头|床边小台|梯凳|床架')
def quad(cx,cy,ang,x0,y0,x1,y1):
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    return Polygon([(cx+x*c-y*s,cy+x*s+y*c) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
def itembox(t,g=0):
    b=libbox(t[0])
    if not b: return None
    return quad(t[1],t[2],t[4],b[0]-g,b[1]-g,b[3]+g,b[4]+g)
VH={}
def villagehouse(pl):
    if pl not in VH:
        VH[pl]={}
        for p in glob.glob(R+pl+'/房子/*.json'):
            for h in json.load(open(p)):
                if isinstance(h,dict) and isinstance(h.get('编号'),int): VH[pl][h['编号']]=h
    return VH[pl]
NOF=re.compile('屏风|地毯')
def norm(x):
    "one room → dict(poly, furn[(name,poly,h,face,center)], openings, wallthings, obst)"
    rr,L,o,r=x['rr'],x['L'],x['o'],x['r'];N={}
    if rr.get('形'): P=Polygon(rr['形'])
    elif rr.get('边'): P=Polygon(rr['边'])
    else: a=rr['范围'];P=sbox(*a)
    if not P.is_valid: P=P.buffer(0)
    N['P']=P;x0,y0,x1,y1=P.bounds;F=[]
    fl=rr.get('家具')
    if fl is None: fl=[f for f in L.get('家具',[]) if f.get('房间')==rr['名']]
    for f in fl:
        n=f.get('东西') or f['型号'].split('_')[0]
        if '范围' in f: q=sbox(*f['范围']);d=FACE.get(f.get('背靠'),(0,-1))
        elif '弧' in f:
            k=f['弧'];A=[math.radians(k['从']+(k['到']-k['从'])*i/10) for i in range(11)];c=k['心'];q=Polygon([(c[0]+k['外']*math.cos(a),c[1]+k['外']*math.sin(a)) for a in A]+[(c[0]+k['内']*math.cos(a),c[1]+k['内']*math.sin(a)) for a in A[::-1]]);m=math.radians((k['从']+k['到'])/2);d=(-math.cos(m),-math.sin(m))
        else:
            a=f['朝'];d=(math.cos(math.radians(a)),math.sin(math.radians(a)))
            q=quad(f['心'][0],f['心'][1],a+90,-f['宽']/2,-f['深']/2,f['宽']/2,f['深']/2)
        F.append((n,q,f.get('高',.8),d,f.get('离地',0)))
    for t in rr.get('土台') or []:
        q=sbox(*t);c=((t[0]+t[2])/2,(t[1]+t[3])/2);ds=sorted([(c[0]-x0,(1,0)),(x1-c[0],(-1,0)),(c[1]-y0,(0,1)),(y1-c[1],(0,-1))],key=lambda z:z[0]);F.append(('土台',q,.45,ds[0][1],0))
    for z_ in r.get('转椅子') or []:
        for j,f in enumerate(fl):
            if z_['椅子']==(f.get('型号') or f.get('东西')) and z_.get('范围',z_.get('原来的心'))==f.get('范围',f.get('心')):
                n,q,h,d,zz=F[j];c=q.centroid;q=translate(rotate(q,z_['朝']-math.degrees(math.atan2(d[1],d[0])),origin=(c.x,c.y)),z_['心'][0]-c.x,z_['心'][1]-c.y);a_=math.radians(z_['朝']);F[j]=(n,q,h,(math.cos(a_),math.sin(a_)),zz)
    N['F']=F;ob=[];wl=[];cush=[]
    for c in rr.get('坐垫') or []: cush.append((c[0],c[1]))
    for t in rr.get('不能走') or []: ob.append(('不能走',sbox(*t)))
    if rr.get('落脚台'):
        k=rr['落脚台'];ob.append(('楼梯',sbox(*k['梯'])))
    s=o.get('楼梯') or []
    for s in (s if isinstance(s,list) else [s]): 
        if s.get('范围') and len(s['范围'])==4: ob.append(('楼梯',sbox(*s['范围'])))
    for s in (L.get('楼梯') or []):
        if isinstance(s,dict) and s.get('范围'): ob.append(('楼梯',sbox(*s['范围'])))
    for k in('上楼','楼梯口'):
        s=L.get(k)
        if isinstance(s,dict) and '心' in s:
            A=[math.radians(s['起']+(s['止']-s['起'])*i/12) for i in range(13)];c=s['心'];ob.append(('楼梯',Polygon([(c[0]+s['外']*math.cos(a),c[1]+s['外']*math.sin(a)) for a in A]+[(c[0]+s['内']*math.cos(a),c[1]+s['内']*math.sin(a)) for a in A[::-1]]).buffer(0)))
    w=o.get('热气井')
    if w: h=w['宽']/2;ob.append(('热气井',sbox(w['中'][0]-h,w['中'][1]-h,w['中'][0]+h,w['中'][1]+h)))
    N['ob']=[(n,q) for n,q in ob if q.intersection(P).area>.02]
    # 墙上的东西
    for f in (rr.get('墙上') or []):
        if f.get('离地') is not None and '范围' in f: wl.append((f['东西'],sbox(*f['范围']),f['离地'],f['离地']+f.get('高',.4)))
    N['items']=[]
    for i,t in enumerate(r['东西']):
        if i==x['ti']: continue
        b=libbox(t[0]);k=t[0][:2]
        if k=='墙_' and b: wl.append((t[0],itembox(t),t[3]+b[2],t[3]+b[5]))
        elif k=='挂_' and b: wl.append((t[0],itembox(t),t[3]+b[2],t[3]+b[5]))
        elif (k in('地_','椅_') or t[0].startswith('大_墙格')) and b: N['items'].append((t[0],itembox(t),b[5],t[3]))
        elif t[0].startswith('大_长搁板') and b: wl.append((t[0],itembox(t),t[3]+b[2],t[3]+b[5]))
        elif k=='台_' and b: wl.append((t[0],itembox(t),t[3]+b[2],t[3]+b[5]))
    N['wl']=wl;N['cush']=cush
    # 门窗
    op=[];lv=L.get('层') or (1 if L.get('地板高',0)==0 else 2)
    def add(kind,c,d,w,z0,z1,nm=''): op.append((kind,c,d,w/2,z0,z1,nm))
    for g in(L.get('内门') or []):
        c,d=((g['中'],g['在']),(1,0)) if g['向']=='u' else ((g['在'],g['中']),(0,1));add('门',c,d,g['宽'],0,g['高'],g.get('种',''))
    for g in(L.get('内窗') or []):
        c,d=((g['中'],g['在']),(1,0)) if g['向']=='u' else ((g['在'],g['中']),(0,1));add('窗',c,d,g['宽'],g['底'],g['底']+g['高'])
    for kind in('门','窗'):
        for g in L.get(kind) or []:
            if '朝' in g: a=math.radians(g['朝']+90);add(kind,g['中'],(math.cos(a),math.sin(a)),g['宽'],g.get('底',0),g.get('底',0)+g['高'],g.get('种',''))
            elif '向' in g or '面' in g:
                u=(g.get('向') or ('u' if g['面'] in 'SN' else 'v'))=='u';c=(g['中'],g['在']) if u else (g['在'],g['中']);add(kind,c,(1,0) if u else (0,1),g['宽'],g.get('底',0),g.get('底',0)+g['高'])
    src=o.get('外观') if isinstance(o.get('外观'),dict) else {}
    vil=False
    if not isinstance(src.get('窗'),list):
        v=villagehouse(x['pl']).get(x['no'])
        if v: src=v['外观'];vil=True
    base={q['层']:q['底'] for q in src.get('层',[]) if isinstance(q,dict) and '底' in q} if vil else {}
    extra=[dict(g,门=1) for g in o.get('新加外门') or []]
    for kind in('门','窗'):
        for g in (src.get(kind) if isinstance(src.get(kind),list) else [])+(extra if kind=='门' else []):
            if g.get('层',1)!=lv: continue
            z=g.get('底',0)-(base.get(lv,0) if vil else 0);f=g['面']
            if '墙' in g and isinstance(g['墙'],list):
                a=g['墙'];l=math.hypot(a[2]-a[0],a[3]-a[1]);d=((a[2]-a[0])/l,(a[3]-a[1])/l)
                if '沿墙' in g: c=(a[0]+d[0]*g['沿墙'],a[1]+d[1]*g['沿墙'])
                else: c=(a[0]+d[0]*g['中'],a[1]+d[1]*g['中'])
            else:
                w=g.get('墙在',g.get('在')); nm=g.get('间')
                if w is None:
                    if nm==rr['名']: w={'S':y0,'N':y1,'W':x0,'E':x1}[f]
                    elif f=='S' and not g.get('块'): w=0
                    elif f=='N' and not g.get('块'): w=o['深']
                    elif not g.get('块'): w=o['宽']/2*(1 if f=='E' else -1)
                    elif kind=='门': w={'S':y0,'N':y1,'W':x0,'E':x1}[f]
                    else: continue
                c=(g['中'],w) if f in'SN' else (w,g['中']);d=(1,0) if f in'SN' else (0,1)
            add(kind,c,d,g['宽'],z,z+g['高'],g.get('种') or g.get('式') or '')
    N['op']=[q for q in op if P.exterior.distance(Point(q[1]))<.75 and (lambda p:P.exterior.distance(Point(p)))(q[1])<.75]
    return N
def decor():
    for p in sorted(glob.glob(R+'**/装修/**/*.json',recursive=True)):
        q=p[len(R):]
        if q.startswith('共用/'): continue
        yield q.split('/装修')[0],q,json.load(open(p))
def key(r): return (r.get('层'),r.get('名'),tuple(r.get('范围') or ()))
def houses(pl):
    "every dict with 编号 and a 里面-like structure in this place, non 装修"
    out=collections.defaultdict(list)
    for p in glob.glob(R+pl+'/**/*.json',recursive=True):
        q=p[len(R):]
        if '/装修' in q or '三家里面' in q: continue
        if os.path.getsize(p)<200: continue
        try: d=json.load(open(p))
        except Exception: continue
        def w(o):
            if isinstance(o,dict):
                if isinstance(o.get('编号'),(int,str)) and '里面' in o: out[o['编号']].append((q,o))
                else:
                    for v in o.values(): w(v)
            elif isinstance(o,list):
                for v in o: w(v)
        w(d)
    return out
def same(a,b): return len(a)==4 and all(abs(x-y)<.03 for x,y in zip(a,b))
def rooms_of(o):
    for i,L in enumerate(o['里面'] if isinstance(o['里面'],list) else [o['里面']]):
        for rr in L.get('房间') or []: yield i,L,rr
    for x in o.get('旁屋') or []:
        if isinstance(x.get('里面'),dict):
            for rr in x['里面'].get('房间') or []: yield 'side',x['里面'],rr
def 找房间(OLD,FUR=re.compile('^$x')):
    "装修 里有 OLD 的东西，或者 里面 有 FUR 的家具的每一间 → [dict(pl 地方,no 编号,r 装修,rr 里面,L 那一层,o 那一户,A 东西的序号,B 家具)]，对不上的"
    out=[];miss=[];H={};C=collections.Counter()
    for pl,q,d in decor():
        if pl not in H: H[pl]=houses(pl)
        for h in d:
            c=sorted(H[pl].get(h['编号'],[]),key=lambda x:('程序' in x[0],x[0]))
            for r in h['房间']:
                A=[i for i,t in enumerate(r.get('东西',[])) if OLD.match(t[0])]
                if not c:
                    if A: miss.append((pl,h['编号'],r['名'],0))
                    continue
                f,o=c[0];hit=[]
                for i,L,rr in rooms_of(o):
                    if rr.get('名')!=r['名']: continue
                    rg=rr.get('范围')
                    if not rg: e=rr.get('边');rg=[min(p[0] for p in e),min(p[1] for p in e),max(p[0] for p in e),max(p[1] for p in e)]
                    lv=L.get('层',None)
                    if lv is None and i!='side': lv=i+1
                    if same(rg,r['范围']) and (lv==r['层'] or i=='side' or '散屋' in pl): hit.append((i,L,rr))
                if not hit:
                    if A: miss.append((pl,h['编号'],r['层'],r['名'],0))
                    continue
                L,rr=hit[0][1:];fl=rr.get('家具');fl=fl if fl is not None else [f_ for f_ in L.get('家具',[]) if f_.get('房间')==rr['名']];B=[f_ for f_ in fl if FUR.search(f_.get('型号') or '') ]
                if A or B:
                    for i in A: C[r['东西'][i][0]]+=1
                    for f_ in B: C[re.sub('[_@].*','',f_['型号'])]+=1
                    out.append(dict(pl=pl,q=q,no=h['编号'],unit=h.get('单元'),half=h.get('哪一半'),r=r,ti=-1,t=None,f=f,o=o,L=L,rr=rr,col=h['色'],A=A,B=B))
    return out,miss
