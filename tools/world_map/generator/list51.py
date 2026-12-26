# 51: parking for everybody. sites51.json (chosen by site51.py and cand51.py): open car parks and parking decks; then park50.py: a drive, a garage in the house or a kerb bay for every home; who is left walks to the nearest site
import json,random,shapely,numpy as np,collections
from shapely import affinity
exec(open('/tmp/h/park50.py').read())
_ELF51=[(b['g'].centroid.x,b['g'].centroid.y) for b in BL if b['k']=='tree_house']
_VIS51={'星川中央站','枫林中央站','小叶车站','星川百货','锦街市场','星川综合医院','枫林医院','星川水族馆','海边的摩天轮','滑雪坡','温泉谷','旧城大教堂','蓝顶集会堂','星川球场','城下百货','沙市百货','枫林旧宫','鹤寿寺','鹿鸣大殿','茶山','千层田','望枫台','花见庭','鹿之草地','星空塔','旧城图书馆','周末集市','早市集','灯河港站','旧城车站','海边车站','森林车站','绿洲车站','白鹤城站','樱花车站','长桥站','星川码头','灯河港码头','樱花码头','旧城港','谷口缆车站','铜栗缆车站','雾泉缆车站','公园游乐场','露营地','圆角稳稳汽车厂'}
_J51=json.load(open(__import__('os').environ.get('SITES51','/tmp/h/sites52.json')));_K51=_c28.Counter()
COACH51=('coach_b','coach_r','coach_g','coach_o');LK51={'fence','hedge','tea','lowwall','whitewall','notch','mudwall','stonewall','adobewall','wall2'};_TR51=dict(wood=('redmaple','jpine','sakura'),city=('ginkgo','round'),town=('round','sakura'),green=('pine','round'),stone=('olive','cypress'),sea=('round','palm'),sand=('palm','olive'),snow=('pine','pine'))
_BASE51={'urban','cloud','mist','oasis','walk','snow','asphalt'}
def _rect51(s,b=0): 
    t,n=s['t'],s['n'];a,d=s['size'][0]/2+b,s['size'][1]/2+b;return Polygon([(s['x']+t[0]*u+n[0]*v,s['y']+t[1]*u+n[1]*v) for u,v in((-a,-d),(a,-d),(a,d),(-a,d))])
def _pt51(s,u,v): t,n=s['t'],s['n'];return(s['x']+t[0]*u+n[0]*v,s['y']+t[1]*u+n[1]*v)
def _clear51(P,keep=()):                         # nothing of the old use stays on the plot
    for b in BL:
        if b['g'].intersects(P) and b['g'].intersection(P).area>.05*b['g'].area: b['_x']=1
    BL[:]=[b for b in BL if not b.pop('_x',0)]
def _sites51():
    global _GONE51
    PS=[_rect51(s,.25) for s in _J51];T=_T48(PS);n0=len(BL);kill=[];_GONE51=[b for b in BL if b['k']!='shed' and len(T.query(b['g'],predicate='intersects'))]
    BL[:]=[b for b in BL if not len(T.query(b['g'],predicate='intersects')) or b['k'] in('arcade','footbridge') ];_K51['houses taken down']=len(_GONE51);_K51['with a person']=sum(bool(b.get('who') or b.get('n')) for b in _GONE51)
    PT[:]=[p for p in PT if not len(T.query(Point(p[1:3]),predicate='intersects')) and not (('boat' in p[0] or p[0] in('bus','skiff','canoe','truck','tractor')) and len(T.query(Point(p[1:3]),predicate='dwithin',distance=4)))]
    out=[]
    for a in AR:
        if a['k'] in _BASE51: out.append(a);continue
        q=T.query(a['g'],predicate='intersects')
        if len(q):
            g=a['g'].difference(unary_union([PS[int(i)] for i in q]))
            for u in _pg(g,6): out.append(dict(a,g=u))
        else: out.append(a)
    AR[:]=out;L2=[]
    for l in LN:
        q=T.query(l['l'],predicate='intersects')
        if len(q):
            for e in _ls48(l['l'].difference(unary_union([PS[int(i)] for i in q]))):
                if e.length>.8: L2.append(dict(l,l=e))
        else: L2.append(l)
    LN[:]=L2
    for k in('w','f'):
        o=[]
        for g in S[k]:
            q=T.query(g,predicate='intersects') if k=='f' else []
            o+=_pg(g.difference(unary_union([PS[int(i)] for i in q])),1) if len(q) else [g]
        S[k][:]=o
    adr={(b['a'][0],b['a'][1]) for b in _GONE51 if b.get('a')};nm={f'{a} {n} 号' for a,n in adr};near=_T48([p.buffer(16) for p in PS]);cut=[]
    for a in AR:
        if a['k'] in('yard','garden','jgarden','court','court_d') and a.get('t') and any(a['t'].startswith(z) for z in nm) : cut.append(a['g']);a['_x']=1
        elif a['k'] in('yard','garden','jgarden') and a['g'].area<34 and len(near.query(a['g'],predicate='intersects')): cut.append(a['g']);a['_x']=1
    AR[:]=[a for a in AR if not a.pop('_x',0)]
    if cut:
        ct=_T48(cut);yt=_T48([a['g'] for a in AR if a['k'] in('yard','garden','jgarden','court','court_d','parking')]);L2=[]
        for l in LN:
            if l['k'] in LK51 and len(ct.query(l['l'],predicate='dwithin',distance=.8)):
                z=unary_union([cut[int(i)].buffer(.9) for i in ct.query(l['l'],predicate='dwithin',distance=.8)]);kp=unary_union([yt.geometries[int(i)].buffer(.9) for i in yt.query(l['l'],predicate='dwithin',distance=.8)] or [Polygon()]);L2+=[dict(l,l=e) for e in _ls48(l['l'].difference(z.difference(kp))) if e.length>.9]
            else: L2.append(l)
        LN[:]=L2;PT[:]=[p for p in PT if not len(ct.query(Point(p[1:3]),predicate='intersects')) or p[0]=='lamp']
    MM=[g for v in S['m'].values() for g in v];mt=_T48(MM);wt=_T48(S['w']);ft=_T48(S['f']);bt=_T48([b['g'] for b in BL]);at=_T48([a['g'] for a in AR if a['k'] not in _BASE51 and a['g'].area<30000]);rg=random.Random(51)
    for s,P in zip(_J51,PS):                     # planting round a deck
        if s['kd'] not in('deck','coach'): continue
        G=P.buffer(4.6 if s['kd']=='deck' else 2.4).difference(P);b=G.bounds;G=G.difference(unary_union([g.buffer(.1) for T_,A_ in((mt,MM),(wt,S['w']),(ft,S['f']),(bt,[b_['g'] for b_ in BL])) for g in [A_[int(i)] for i in T_.query(G,predicate='intersects')]]+[at.geometries[int(i)] for i in at.query(G,predicate='intersects')] or [Polygon()]))
        for g in _pg(G.buffer(-.5).buffer(.5),5):
            AR.append(dict(k={'sand':'court_d','snow':'snowlot'}.get(s['st'],'pkisle'),g=g,pri=1.2));n=0;c=g.bounds
            for _ in range(60):
                z=Point(rg.uniform(c[0],c[2]),rg.uniform(c[1],c[3]))
                if n<g.area/34 and g.buffer(-1.5).contains(z) and P.distance(z)>1.8: PT.append((rg.choice(_TR51[s['st']]),round(z.x,2),round(z.y,2),rg.uniform(0,6),round(rg.uniform(.4,.55),2)));n+=1
    # the way in: from the street over the pavement, away from junctions and zebras
    AL=[r['l'] for r in RD if r['c'] in('main','street','lane','rural','hw','ramp')];at=_T48(AL);nd=[]
    for l in AL:
        for e in(0,-1):
            p=Point(l.coords[e][:2])
            if len(at.query(p,predicate='dwithin',distance=1.4))>1: nd.append(p)
    nd+=[Point(p[1:3]) for p in PT if p[0][:3]=='zeb' or p[0]=='busbox' or p[0].startswith('bs_')];nt=_T48(nd)
    global MO51,LOTS;MO51=[];LOTS=[]
    for s in _J51:
        w,d=s['size'];best=max((0,-w*.16,w*.16,-w*.3,w*.3),key=lambda u:min(18,nt.geometries[int(nt.query_nearest(Point(_pt51(s,u,-d/2-s['off'])))[0])].distance(Point(_pt51(s,u,-d/2-s['off']))))-abs(u)*.03)
        if w<20: best=0
        if s['lev']>1 and w<30: best=0
        s['mu']=best;o=s['off'];r=math.atan2(s['n'][1],s['n'][0]);ap=Polygon([_pt51(s,best+u,v) for u,v in((-3.6,-d/2-o-.15),(3.6,-d/2-o-.15),(3.6,-d/2+.3),(-3.6,-d/2+.3))])
        AR.append(dict(k='parking',g=ap,pri=1.7));x,y=_pt51(s,best,-d/2-o+1.5);e_=Point(_pt51(s,best,-d/2-o+.7));ww=any(g.contains(e_) for g in [S['w'][int(i)] for i in _wt51.query(e_,predicate='intersects')])
        if ww: PT.append(('dropw',round(x,2),round(y,2),round(r,3),1))
        z=Polygon([_pt51(s,best+u,v) for u,v in((-5.2,-d/2-o),(5.2,-d/2-o),(4,-d/2+.5),(-4,-d/2+.5))])
        PT[:]=[p for p in PT if p[0]=='dropw' or abs(p[1]-x)>9 or abs(p[2]-y)>9 or p[0] in('grate','lid') or not z.contains(Point(p[1:3]))]
        for l in LN:
            if l['l'].intersects(z) and l['k'] not in('tram','hv','drain','canal','cargo','ferry'): e=[q for q in _ls48(l['l'].difference(z)) if q.length>.6];l['l']=e[0] if e else LineString([(0,0),(0,.01)]);kill.extend(dict(l,l=q) for q in e[1:])
        if s['kd'] in('ug','tw'):                # underground hall with a ramp and a stair house, or a parking tower with a turntable
            u=s['kd']=='ug';nm=(max((k for k in s['who'] if k!='住家'),key=lambda k:s['who'][k],default='') or s['reg'])+('地下停车场' if u else '停车塔');s['cap']=s['lev']*40 if u else 36;s['name']=nm;tt,nn=s['t'],s['n']
            AR.append(dict(k='court',g=_rect51(s,0),pri=1.69));m=dict(t='pug' if u else 'ptw',n=nm,x=round(s['x'],2),y=round(s['y'],2),a=round(math.atan2(tt[1],tt[0]),4),f=1 if tt[0]*nn[1]-tt[1]*nn[0]>0 else -1,w=w,d=d,lev=s['lev'],st=s['st'],sd=int(s['x']*7+s['y'])%997,r=26,cap=s['cap'])
            if u: m['hx'],m['hy']=s['hall']
            else: q=_pt51(s,0,2.9);BL.append(dict(parts=[(q[0],q[1],8,8.4,math.atan2(tt[1],tt[0]),'flat','#b9b2a4')],k='pdeck',n=None,a=None,h=8,g=Polygon([_pt51(s,a_,b_) for a_,b_ in((-4,-1.3),(4,-1.3),(4,7.1),(-4,7.1))]),door=_pt51(s,0,-1.3),use=None))
            W['marks'].append(m);W['labels'].append(dict(t=f"{'地下停车场' if u else '停车塔'} {s['cap']} 位",x=round(s['x']),y=round(s['y']),c='bay'))
        elif s['kd']=='deck':
            c=_rect51(s,-.6);nm=(max((k for k in s['who'] if k!='住家'),key=lambda k:s['who'][k],default='') or s['reg'])+'停车楼'
            pl=27 if min(w,d)>30 else 16;s['cap']=s['lev']*pl;s['name']=nm;BL.append(dict(parts=[(s['x'],s['y'],w-1.2,d-1.2,math.atan2(s['t'][1],s['t'][0]),'flat','#b9b2a4')],k='pdeck',n=None,a=None,h=s['lev']-1,g=c,door=_pt51(s,best,-d/2),use=None))
            AR.append(dict(k='court',g=_rect51(s,0),pri=1.69));tt,nn=s['t'],s['n'];W['marks'].append(dict(t='pdeck',n=nm,x=round(s['x'],2),y=round(s['y'],2),a=round(math.atan2(tt[1],tt[0]),4),f=1 if tt[0]*nn[1]-tt[1]*nn[0]>0 else -1,w=w,d=d,lev=s['lev'],mu=round(best,2),st=s['st'],sd=int(s['x']*7+s['y'])%997,r=34,cap=s['cap']))
            W['labels'].append(dict(t=f"{'停车楼'} {s['cap']} 位",x=round(s['x']),y=round(s['y']),c='bay'))
        elif s['kd']=='coach':                   # coaches back into their bays from a yard of 12 m
            nm=max(s['who'],key=lambda k:s['who'][k])+'旅游大巴停车场';n_=int((w-1.2)//3.8);s['cap']=0;s['coach']=n_;s['name']=nm;AR.append(dict(k='parking',g=_rect51(s,0),pri=1.7));tt,nn=s['t'],s['n'];fc=math.atan2(-nn[1],-nn[0]);cr=random.Random(int(s['x']*3+s['y']))
            for i in range(n_):
                z=_pt51(s,(i-(n_-1)/2)*3.8,d/2-7.6);PT.append(('cbay',round(z[0],2),round(z[1],2),round(fc,3),1))
                if cr.random()<.5: PT.append((cr.choice(COACH51),round(z[0],2),round(z[1],2),round(fc,3),1))
            z=_pt51(s,best+4.6,-d/2+.9);PT.append(('psign',round(z[0],2),round(z[1],2),0,1));W['labels'].append(dict(t=f'旅游大巴 {n_} 位',x=round(s['x']),y=round(s['y']),c='bay'))
        else:
            a=dict(k='parking',g=_rect51(s,0),pri=1.7);AR.append(a);p,q=_pt51(s,best-3.3,-d/2),_pt51(s,best+3.3,-d/2);MO51.append(LineString([p,q]));LOTS.append(dict(a=a,st=None,rest=None,ex=None,n0=s['need']));s['_a']=a
            W['labels'].append(dict(t=f"停车场 {s['need']} 位",x=round(s['x']),y=round(s['y']),c='bay'))
    LN.extend(kill)
_wt51=_T48(list(S['w']));_sites51()
def _sty51(x,y):
    if any(math.dist((x,y),q)<700 for q in[(15150,7000),(16800,7950),(14300,7900)]): return 'desert'
    r=min(_RG50,key=lambda q:math.dist((x,y),q[1:3])/q[3])
    return {'雪山村庄':'snow','雪笠村':'snow','云端城市':'snow','沙漠绿洲':'desert','欧洲旧城区':'old','海边小镇':'sea','热带岛屿':'sea','小叶镇':'town','森林小镇':'town','星川':'city','枫林城':'tile','樱花小镇':'tile','白鹤城':'tile','灯河港':'tile','长桥镇':'tile'}.get(r[0]) if math.dist((x,y),r[1:3])<r[3]*1.4 else None
_src=open('/tmp/h/parks.py').read().replace("S=sty(c.x,c.y,nm)","S=_sty51(c.x,c.y) or sty(c.x,c.y,nm)").replace("_ml=W['surf']['mo']","_ml=MO51").replace("json.dump(PKREC,open('/tmp/h/parks.json','w'),ensure_ascii=False,indent=1)","0")
def _run51():
    NTx=_c28.Counter();g=dict(globals());g.update(NT=NTx,poly=lambda q:[u for u in getattr(q,'geoms',[q]) if u.geom_type=='Polygon'],shapely=shapely,affinity=affinity,np=np,_uu=unary_union,UP=[u for v in S['m'].values() for u in v],collections=collections,STRtree=STRtree)
    g['UT']=_T48(g['UP']);g['dirat']=lambda l,q:(lambda a,b:math.atan2(b.y-a.y,b.x-a.x))(l.interpolate(max(0,q-.5)),l.interpolate(min(l.length,q+.5)));exec(_src,g);print('open car parks',dict(NTx));return g['PKREC']
_PK51=_run51()
for s in _J51:
    if s['kd']=='lot':
        z=[r for r in _PK51 if abs(r['x']-s['x'])<16 and abs(r['y']-s['y'])<16]
        if z: z=min(z,key=lambda r:abs(r['x']-s['x'])+abs(r['y']-s['y']));s['cap']=z['车位'];s['name']=z['名']
        else: s['cap']=0;s['name']='停车场'
rec,un,new,used,H=_homes50();PT.extend(new);r2,un2,n2,sp=_kerb50(un,used);PT.extend(n2)
_vis=[(p['n'],p['x'],p['y']) for p in W['pois'] if p['n'] in _VIS51];_CB=_coach51(_vis);print('coach places',len(_CB),'at',len({z[5] for z in _CB}),'of',len(_vis))
# who is left walks to the nearest car park with a free bay
_q=[(s['x'],s['y'],s) for s in _J51 if s.get('cap')];free={id(s):s['cap'] for *_,s in _q};HP=[]
from scipy.optimize import linear_sum_assignment as _lsa    # everybody together: the shortest way for all, nobody further than needed
_sl=[i for i,q in enumerate(_q) for _ in range(q[2]['cap'])];_cx=np.array([(b['g'].centroid.x,b['g'].centroid.y) for b in un2]);_sx=np.array([_q[i][:2] for i in _sl]);_dm=np.hypot(_cx[:,None,0]-_sx[None,:,0],_cx[:,None,1]-_sx[None,:,1]);_as=dict(zip(*_lsa(np.where(_dm<420,(_dm/100)**3,1e4))))
_CR51=[r['l'] for r in RD if r['c'] in('main','street','lane','rural','hw') and not r.get('tn')];_CT51=_T48(_CR51);_far51=lambda c:_CR51[int(_CT51.nearest(c))].distance(c)   # huts and farms that only a path leads to
for i,b in enumerate(un2):
    c=b['g'].centroid;j=_as.get(i)
    if j is not None and _dm[i,j]<420: HP.append(dict(x=round(c.x,1),y=round(c.y,1),停在=_q[_sl[j]][2]['name'],走=round(_dm[i,j]*1.25)))
    else: HP.append(dict(x=round(c.x,1),y=round(c.y,1),停在=('树上的家，没有车；外来的车停在森林小镇' if any(math.dist((c.x,c.y),e)<120 for e in _ELF51) else '屋子离车路远，走小路进去，门口没有车' if _far51(c)>150 else '车停在村口路边，没有画线的车位'),走=0))
for b,k,d,z in rec: c=b['g'].centroid;HP.append(dict(x=round(c.x,1),y=round(c.y,1),停在=k,走=d))
for b,k,d,z in r2: c=b['g'].centroid;HP.append(dict(x=round(c.x,1),y=round(c.y,1),停在=k,走=d))
json.dump(dict(每户=HP,停车场和停车楼=[{k:v for k,v in dict(名=s.get('name'),x=round(s['x'],1),y=round(s['y'],1),宽=s['size'][0],深=s['size'][1],层=s['lev'],形式={'ug':'地下停车场','tw':'停车塔','deck':'停车楼','lot':'露天停车场','coach':'旅游大巴停车场'}[s['kd']],车位=s.get('cap',0),大厅中心=s.get('hall'),给谁=s['who']).items() if v is not None} for s in _J51],说明='每间住屋和店铺的车停在哪里。走：从车位走到门口的米数'),open(__import__('os').environ.get('OUT51','/tmp/h/')+'homepark.json','w'),ensure_ascii=False)
_n=_c28.Counter(h['停在'] if h['停在'] in('自己的车位','屋里的车库','路边车位','小巷边的公用车位') or h['停在'][:2] in('树上','车停') else '公共停车场' for h in HP);json.dump(_PK51,open(__import__('os').environ.get('OUT51','/tmp/h/')+'parks51.json','w'),ensure_ascii=False)
print('list51',dict(_K51),dict(_n),'cap',sum(s.get('cap',0) for s in _J51),'need',sum(s['need'] for s in _J51),'no bays',sum(not s.get('cap') for s in _J51),'far',sorted((h['走'] for h in HP),reverse=True)[:8],dict(_Q50))
