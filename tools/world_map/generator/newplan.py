# newplan.place(D,G): puts a redesigned place (format: 地图资料/新平面怎么交给地图.md) into the map state; G = globals() of the list that calls it
import math,shapely
from collections import Counter
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge,nearest_points
from shapely.strtree import STRtree
from shapely import affinity
pp=lambda g,a=.05:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
def ll(g,a=.3):
    g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.01]
    if len(g)>1: g=linemerge(g);g=list(getattr(g,'geoms',[g]))
    return [u for u in g if u.length>a]
rect=lambda p:affinity.rotate(box(p[0]-p[2]/2,p[1]-p[3]/2,p[0]+p[2]/2,p[1]+p[3]/2),p[4],origin=(p[0],p[1]),use_radians=True)
WALKY={'path','steps','track','trail','ped'}
SW={'main':(2.5,2.5),'street':(2.4,2.4),'rural':(2,2),'lane':(0,0),'alley':(0,0)}
CLS={'main':4,'street':3,'rural':5,'lane':1,'alley':1};MAT={'巷子':1,'石砖':2,'石板':2,'卵石':2,'砖':2,'柏油':3,'大街':4,'公路':5}
STAY={'urban','green','water','canalw','sea','reef','brook','sand','beach'}
def cut(W,P,keep=lambda p:False,blds=()):
    """empties P: houses not in blds, yards, lanes, kerbs, fences, small things, names"""
    AR,PT,LN,BL,RD,S=W['areas'],W['pts'],W['lines'],W['blds'],W['roads'],W['surf'];n=Counter();hit=lambda g:g.intersects(P);o=[]
    for a in AR:
        if a['k'] in STAY or not hit(a['g']): o.append(a);continue
        o+=[{**a,'g':u} for u in pp(a['g'].difference(P),.6)];n['ground']+=1
    AR[:]=o
    for v in [S['w'],S['f'],*S['m'].values()]: v[:]=[u for g in v for u in([g] if not hit(g) else pp(g.difference(P)))]
    for k in('ed','pa','bo','mo','fl'): S[k][:]=[u for g in S[k] for u in([g] if not hit(g) else ll(g.difference(P)))]
    S['mk'][:]=[(t[0],u,*t[2:]) for t in S['mk'] for u in([t[1]] if not hit(t[1]) else ll(t[1].difference(P)))]
    S['jz'][:]=[t for t in S['jz'] if not P.contains(Point(t[0],t[1]))]
    LN[:]=[{**l,'l':u} for l in LN for u in([l['l']] if l['k'] in('brook','xbd') or not hit(l['l']) else ll(l['l'].difference(P)))]
    o=[]
    for r in RD:
        if r.get('gone') or not hit(r['l']): o.append(r);continue
        for u in ll(r['l'].difference(P),1.5): o.append({**r,'l':u,**{k:[q for q in(r.get(k) or []) if hasattr(q,'distance') and q.distance(u)<1] for k in('br','tn','bt','ov','un') if k in r},**({'ks':[],'bay9':[]} if 'ks' in r else {})})
        n['road']+=1
    RD[:]=o;k0=len(PT);PT[:]=[p for p in PT if not P.contains(Point(p[1],p[2])) or keep(p)];n['thing']=k0-len(PT)
    for i,b in enumerate(BL):
        if i not in blds and P.contains(b['g'].representative_point()): b['_out']=1;n['house']+=1
    for k in('marks','labels','pois'): W[k][:]=[m for m in W[k] if 'x' not in m or not P.contains(Point(m['x'],m['y']))]
    return n
def place(D,W):
    AR,PT,LN,BL,RD,S=W['areas'],W['pts'],W['lines'],W['blds'],W['roads'],W['surf'];K=D.get('保留',{});A=Polygon(D['范围']).buffer(0);R0=[r['l'] for r in W['rails'] if r['l'].intersects(A)] if W['rails'] and isinstance(W['rails'][0],dict) else [r for r in W['rails'] if hasattr(r,'intersects') and r.intersects(A)]
    rz=unary_union([l.buffer(4.5) for l in R0]);kr=set(K.get('道路',[]));kept=[r for r in RD if not r.get('gone') and r.get('n') in kr and r['l'].intersects(A)];kz=unary_union([r['l'].buffer(r['w']/2+(r.get('sw') or 0)+.3,cap_style=2) for r in kept])
    ids={int(i) for i in K.get('房子',[])};old={int(h['旧编号']):BL[int(h['旧编号'])] for h in D.get('房子',[]) if str(h.get('旧编号') or '').isdigit()};named={int(h['旧编号']):dict(BL[int(h['旧编号'])]) for h in D.get('房子',[]) if str(h.get('旧编号') or '').isdigit()}
    poi={i:[q for q in W['pois'] if b['g'].buffer(3).contains(Point(q['x'],q['y']))] for i,b in old.items()}
    P=A.difference(kz);st={'lift','gate','xgate','signal'};n=cut(W,P,keep=lambda p:rz.contains(Point(p[1],p[2])) and p[0] not in('tree','bush'),blds=ids)
    for i in ids: P=P.difference(BL[i]['g'].buffer(.2))
    # roads: surface per class, one body with what stays outside, rounded corners, pavements, kerbs
    new=[];cls={};wk=[];foot=[]
    for r in D.get('路',[]):
        if r.get('名字') in kr: continue
        l=LineString(r['线']).simplify(.05);l=LineString([p[:2] for p in l.coords]);c=r.get('种类','street');w=r.get('宽') or 5
        q=dict(c=c,n=r.get('名字') or None,l=l,w=w,br=[],tn=[],bt=[],ov=[],oa=[],un=[],bus=bool(r.get('巴士')),trk=False)
        if r.get('单行'): q['ow']=1
        new.append(q);b=l.buffer(w/2,cap_style=2,join_style=1)
        if c in WALKY: foot.append((r,b));continue
        s=r.get('人行道',SW.get(c,(0,0)));s=(s,s) if isinstance(s,(int,float)) else tuple(s);q['sw']=max(s) if max(s)>0 else None
        cls.setdefault(MAT.get(r.get('路面')) or CLS.get(c,3),[]).append(b)
        for side,v in zip((1,-1),s):
            if v>0: wk.append(l.buffer(side*(w/2+v),single_sided=True,join_style=1))
    AS=unary_union([g for v in cls.values() for g in v]) if cls else Polygon();near=unary_union([g for v in S['m'].values() for g in v if g.distance(A)<15]);full=unary_union([AS,near]).buffer(.02);full=full.buffer(4,join_style=1).buffer(-8,join_style=1).buffer(4,join_style=1).union(full).buffer(3.5).buffer(-3.52)
    AS=full.difference(near.buffer(.001)).intersection(unary_union([AS.buffer(5),Polygon()])).intersection(A.buffer(.05));done=Polygon()
    for k in sorted(cls,reverse=True):
        g=unary_union(cls[k]).buffer(4).intersection(AS).difference(done) if k!=min(cls) else AS.difference(done);g2=unary_union(cls[k]);oth=unary_union([x for j in cls if j<k for x in cls[j]] or [Polygon()]);g=g.difference(oth.difference(g2.buffer(.01)));done=done.union(g)
        for u in pp(g.buffer(.02),.3):                      # one piece with the road outside, so no seam
            t=[h for h in S['m'][k] if h.distance(u)<.06];S['m'][k][:]=[h for h in S['m'][k] if not any(h is x for x in t)];S['m'][k]+=pp(unary_union([u,*[h.buffer(.02) for h in t]]).buffer(-.02),.3) if t else [u]
    allr=unary_union([AS,near]);PW=unary_union(wk).difference(allr).intersection(A.buffer(.05)) if wk else Polygon()
    pz=[(Polygon(a['边']).buffer(0),a) for a in D.get('广场和地',[])];hs=[]
    for h in D.get('房子',[]): hs.append(unary_union([rect((b['x'],b['y'],b['w'],b['d'],b.get('angle',0))) for b in h['块']]))
    HB=unary_union(hs) if hs else Polygon();PW=PW.difference(HB);S['w']+=pp(PW,.8);S['ed']+=ll(AS.boundary.difference(near.buffer(.2)).difference(A.exterior.buffer(.2)),.8)
    for r,b in foot:
        g=b.difference(unary_union([allr,PW,HB]))
        for u in pp(g,.5): AR.append(dict(k={'track':'gravelc','trail':'gravelc'}.get(r['种类'],'pkwalk'),g=u,pri=2.2))
    RD+=new
    for r in new:                                           # centre line on wide roads
        if r['c'] in('main','street','rural') and r['w']>=6:
            x=unary_union([q['l'].buffer(q['w']/2+5,cap_style=2) for q in new+[q for q in RD if not q.get('gone') and q['l'].distance(A)<9] if q is not r and q['c'] not in WALKY and q['l'].distance(r['l'])<.5 and q['c'] in CLS])
            for u in ll(r['l'].intersection(A).difference(x),8): S['mk'].append(('m',u))
    # squares, greens, fields
    for g,a in pz:
        hole=unary_union([allr,PW]) if a.get('种类') not in('water',) else Polygon()
        for u in pp(g.difference(hole),.5): AR.append({**dict(k=a.get('种类','plaza'),g=u),**({'n':a['名字']} if a.get('名字') else {}),**({'d':a['说明']} if a.get('说明') else {}),**({'pri':2.1} if a.get('种类') in('plaza','walk','court') else {})})
        if a.get('名字'): c=g.representative_point();W['labels'].append(dict(t=a['名字'],x=round(c.x,1),y=round(c.y,1),c='part'))
    # houses
    line=unary_union([PW,allr,*[g for g,a in pz if a.get('种类') in('plaza','walk','court')],*[b for _,b in foot]]);idm={}
    for h,g in zip(D.get('房子',[]),hs):
        i=h.get('旧编号');i=int(i) if str(i or '').isdigit() else None;b0=named.get(i,{}) if i is not None else {}
        parts=[(b['x'],b['y'],b['w'],b['d'],b.get('angle',0),b.get('roof','gable'),b.get('color','#b9725a')) for b in h['块']];d=h.get('门')
        if not d: s=nearest_points(g.exterior if g.geom_type=='Polygon' else g.boundary,line)[0];d=(s.x,s.y)
        q=nearest_points(Point(d),line)[1];c=g.centroid;f=math.atan2(q.y-d[1],q.x-d[0]) if q.distance(Point(d))>.4 else math.atan2(d[1]-c.y,d[0]-c.x)
        e=min((round((f-parts[0][4])/(math.pi/2))*(math.pi/2)+parts[0][4],),key=abs)
        b={k:v for k,v in b0.items() if k in('use','public','town','n','k')};b.update(parts=parts,k=h.get('种类') or b.get('k') or 'house',n=h.get('名字') or b.get('n'),a=(h['街'],h['门牌']) if h.get('街') and h.get('门牌') else None,h=h.get('层数') or 1,g=g,door=(d[0],d[1]),dr=(math.atan2(math.sin(e),math.cos(e)),2))
        if h.get('用途') and h['用途']!='住家': b['use']=h['用途']
        if i is not None: BL[i].clear();BL[i].update(b);j=i          # an old number stays the same house, so its people and its text follow
        else: BL.append(b);j=len(BL)-1
        idm[h.get('编号')]=j
        for p in poi.get(i,[]): W['pois'].append({**p,'x':round(d[0],1),'y':round(d[1],1)})
        if q.distance(Point(d))>.5:
            u=LineString([d,(q.x+math.cos(f)*.2,q.y+math.sin(f)*.2)]).buffer(.65,cap_style=2).difference(unary_union([g,PW,allr]))
            for v in pp(u,.4)[:1]: AR.append(dict(k='pkwalk',g=v,pri=2.2));n['path to a door']+=1
    # yards, gates, cars, lines, things
    road=unary_union([allr,PW])
    for y in D.get('院子',[]):
        g=Polygon(y['边']).buffer(0).difference(road)
        for u in pp(g.difference(HB),2): AR.append(dict(k=y.get('种类','garden'),g=u))
        f=g.boundary.difference(HB.buffer(.25));t=y.get('大门')
        if t: f=f.difference(Point(t).buffer(1.75))
        if y.get('围栏','fence') not in(None,'','无'): LN.extend(dict(k=y.get('围栏','fence'),l=u) for u in ll(f,.8))
        v=y.get('车位')
        if v:
            r=rect((v[0],v[1],6,3.4,v[2] if len(v)>2 else 0));AR.append(dict(k='dvc',g=r,a=v[2] if len(v)>2 else 0));PT.append((['car_a','car_b','car_c'][len(PT)%3],v[0],v[1],v[2] if len(v)>2 else 0,1))
            if t:
                q=nearest_points(Point(t),road)[1];w=LineString([(v[0],v[1]),tuple(t),(q.x,q.y)]).buffer(1.6,cap_style=2).difference(unary_union([HB,road,r]))
                for u in pp(w,.5): AR.append(dict(k='dvc',g=u))
    LN.extend(dict(k=l['种类'],l=LineString(l['线'])) for l in D.get('线',[]));PT.extend((t['种类'],t['x'],t['y'],t.get('角度',0),t.get('大小',1)) for t in D.get('东西',[]))
    n['new road']=len(new);n['new house']=len(idm);n['left out']=sum(1 for b in BL if b.get('_out'));print('new plan',D.get('地方'),dict(n));return idm
def small(D,W):
    """a small change (方式: 小改): only what the file names, everything else stays"""
    AR,PT,LN,BL,RD,S=W['areas'],W['pts'],W['lines'],W['blds'],W['roads'],W['surf'];n=Counter()
    for t in D.get('拿走',[]):
        k=min((i for i,p in enumerate(PT) if p[0]==t['种类']),key=lambda i:math.dist(PT[i][1:3],(t['x'],t['y'])));e=math.dist(PT[k][1:3],(t['x'],t['y']));
        if e>1: print('not a placed thing, a wild tree?',t['种类'],t['x'],t['y']);n['not found']+=1;continue
        PT.pop(k);n['taken']+=1
    for t in D.get('加东西',[]): PT.append((t['种类'],t['x'],t['y'],t.get('角度',0),t.get('大小',1)));n['thing']+=1
    for l in D.get('加线',[]): LN.append(dict(k=l['种类'],l=LineString(l['线'])));n['line']+=1
    for a in D.get('加地',[]):
        g=Polygon(a['边']).buffer(0);hard=unary_union([h for v in [*S['m'].values(),S['w'],S['f']] for h in v if h.intersects(g)]+[b['g'] for b in BL if b['g'].intersects(g)]+[q['g'] for q in AR if q['g'].intersects(g) and q['k'] in('pkwalk','walk','court','parking','water','gravelc','plaza')]);u0=g.difference(hard)
        for q in AR:
            if q['k'] not in STAY and q['k'] not in('pkwalk','walk','court','parking','water','gravelc','plaza') and q['g'].intersects(u0) and q['g'].intersection(u0).area>.5: n['under it: '+q['k']]+=1
        for u in pp(u0,3): AR.append({**dict(k=a['种类'],g=u),**({'a':a['角度']} if '角度' in a else {}),**({'t':a['作物'],'pri':2.05} if a.get('作物') else {}),**({'n':a['名字']} if a.get('名字') else {}),**({'d':a['说明']} if a.get('说明') else {})});n['ground m2']+=round(u.area)
    FIX=('sr_','neon');FX={'gdoor','bstep','roofsun','roofgear','watertank','acfl','ladder'}
    def fixed(g): return [i for i,p in enumerate(PT) if (p[0] in FX or str(p[0]).startswith(FIX)) and g.distance(Point(p[1],p[2]))<.9]
    parts=lambda h:[(q['x'],q['y'],q['w'],q['d'],q.get('angle',0),q.get('roof','gable'),q.get('color','#b9725a')) for q in h['块']]
    def clear(g,me):                                       # the ground a changed house needs: yards and lines give way, roads and pavements do not
        hz=unary_union([h for v in [*S['m'].values(),S['w']] for h in v if h.intersects(g)]);o=g.intersection(hz).area
        if o>.3: print('  on road or pavement',me,round(o,1));n['TOO NEAR A ROAD']+=1
        for q in BL:
            if q is not me and q.get('g') is not None and q['g'].intersects(g) and q['g'].intersection(g).area>.3: print('  on another house',q.get('n'),[round(c) for c in g.centroid.coords[0]]);n['ON A HOUSE']+=1
        LN[:]=[{**l,'l':u} for l in LN for u in([l['l']] if l['k'] in('brook','xbd') or not l['l'].intersects(g) else ll(l['l'].difference(g.buffer(.1))))]
        k0=len(PT);PT[:]=[p for p in PT if not g.buffer(-.1).contains(Point(p[1],p[2])) or p[0] in FX or str(p[0]).startswith(FIX)];n['thing gave way']+=k0-len(PT)
    def path(d,g):
        ln=unary_union([h for v in [*S['m'].values(),S['w'],S['f']] for h in v if h.distance(Point(d))<30]+[q['g'] for q in AR if q['k'] in('pkwalk','court','walk','plaza') and q['g'].distance(Point(d))<30])
        if ln.is_empty: n['door without a way']+=1;return
        q=nearest_points(Point(d),ln)[1]
        if q.distance(Point(d))<.4: return
        for v in pp(LineString([d,(q.x,q.y)]).buffer(.65,cap_style=2).difference(unary_union([g,ln])),.4)[:1]: AR.append(dict(k='pkwalk',g=v,pri=2.2));n['path to a door']+=1
    turn=lambda t:math.atan2(math.sin(t),math.cos(t))
    for h in D.get('改房子',[]):
        b=BL[int(h['旧编号'])];o=b['g']
        if h.get('块'):
            b['parts']=parts(h);b['g']=unary_union([rect(p) for p in b['parts']]);clear(b['g'],b);b.pop('deco',None) if not h.get('造型留着') else None
            for i in sorted(fixed(o),reverse=True): PT.pop(i)
        if h.get('门'): d=h['门'];e=min((LineString(x) for x in zip(b['g'].exterior.coords,b['g'].exterior.coords[1:])),key=lambda x:x.distance(Point(d))) if b['g'].geom_type=='Polygon' else None;b['door']=tuple(d);c=b['g'].centroid;f=math.atan2(e.coords[1][1]-e.coords[0][1],e.coords[1][0]-e.coords[0][0])+math.pi/2 if e is not None else 0;f=f if math.cos(f)*(d[0]-c.x)+math.sin(f)*(d[1]-c.y)>0 else f+math.pi;b['dr']=(turn(f),2);path(d,b['g'])
        for a,k in(('名字','n'),('种类','k'),('层数','h'),('用途','use')):
            if h.get(a): b[k]=h[a]
        n['house changed']+=1
    for h in D.get('搬房子',[]):
        b=BL[int(h['旧编号'])];o=b['g'];c=b['parts'][0];t=h.get('转',0);X,Y=h['到'];C_,S_=math.cos(t),math.sin(t);T=lambda x,y:(X+(x-c[0])*C_-(y-c[1])*S_,Y+(x-c[0])*S_+(y-c[1])*C_);fx=fixed(o)
        b['parts']=[(*T(q[0],q[1]),q[2],q[3],q[4]+t,*q[5:]) for q in b['parts']];b['g']=unary_union([rect(q) for q in b['parts']])
        for i in fx: q=PT[i];PT[i]=(q[0],*T(q[1],q[2]),q[3]+t,*q[4:])
        for q in W['pois']:
            if o.buffer(1).contains(Point(q['x'],q['y'])): q['x'],q['y']=T(q['x'],q['y'])
        if b.get('dr'): b['dr']=(turn(b['dr'][0]+t),*b['dr'][1:])
        if b.get('door'): b['door']=(*T(*b['door'][:2]),*b['door'][2:]);path(b['door'][:2],b['g'])
        clear(b['g'],b);n['house moved']+=1
    for h in D.get('新房子',[]):
        P=parts(h);g=unary_union([rect(q) for q in P]);d=h.get('门') or tuple(g.centroid.coords[0]);c=g.centroid;b=dict(parts=P,k=h.get('种类','house'),n=h.get('名字') or None,a=(h['街'],h['门牌']) if h.get('街') and h.get('门牌') else None,h=h.get('层数',1),g=g,door=tuple(d),dr=(math.atan2(d[1]-c.y,d[0]-c.x),2))
        if h.get('用途') and h['用途']!='住家': b['use']=h['用途']
        BL.append(b);clear(g,b);path(d,g);n['new house']+=1
    for r in D.get('改路',[]):
        x=Point(r['在']);q=min((q for q in RD if not q.get('gone')),key=lambda q:q['l'].distance(x));assert q['l'].distance(x)<3,('no road here',r)
        if r.get('名字'): q['n']=r['名字']
        if r.get('路面'):
            m=MAT[r['路面']];z=q['l'].buffer(q['w']/2+.3,cap_style=2)
            for k in S['m']:
                if k==m: continue
                o=[]
                for g in S['m'][k]:
                    if not g.intersects(z): o.append(g);continue
                    o+=pp(g.difference(z),.3);S['m'][m]+=pp(g.intersection(z),.3)
                S['m'][k][:]=o
        assert not r.get('宽') or abs(r['宽']-q['w'])<.3,('a new width needs the whole block',r);n['road changed']+=1
    for r in D.get('加路',[]):
        assert r['种类'] in WALKY,('only paths here, a street needs the whole block',r);l=LineString(r['线']);g=l.buffer(r.get('宽',2.4)/2,cap_style=2,join_style=1).difference(unary_union([h for v in [*S['m'].values(),S['w'],S['f']] for h in v if h.distance(l)<5]+[b['g'] for b in BL if b['g'].distance(l)<5]))
        for u in pp(g,.5): AR.append(dict(k='gravelc' if r['种类'] in('track','trail') else 'pkwalk',g=u,pri=2.2))
        RD.append(dict(c=r['种类'],n=r.get('名字') or None,l=l,w=r.get('宽',2.4),br=[],tn=[],bt=[],ov=[],oa=[],un=[]));n['path']+=1
        LN[:]=[{**q,'l':u} for q in LN for u in([q['l']] if q['k'] in('brook','xbd') or not q['l'].intersects(g) else ll(q['l'].difference(g.buffer(.2))))]
    for t in D.get('街上的造型',[]):
        b=BL[int(t['房子'])] if str(t.get('房子') or '').isdigit() else min(BL,key=lambda b:b['g'].distance(Point(t['边'][0])));b.setdefault('deco',[]).append(['p',t['边'],t['名字'],t.get('顶',3),t.get('颜色','#d9a441')]);n['figure']+=1
    print('small change',D.get('地方'),dict(n))
STONE={'圆石':['卵石',.34,.3],'石板':['错缝石板',.9,.45],'碎石砖':['碎拼石',.6,.45],'白石':['错缝石板',.8,.4],'陶砖':['人字砖',.6,.3],'沙':['细沙',0,0],'船板':['木板',2.1,.24]}
def dress(D,W,PV,CO,trim=False):
    """own paving for single streets (PV: street -> [pattern, long, wide, colours, joint]) and the things of the streets (CO: word in the name -> colour)"""
    AR,PT,LN,BL,RD,S=W['areas'],W['pts'],W['lines'],W['blds'],W['roads'],W['surf'];n=Counter();S.setdefault('own',[]);dn=unary_union([g.buffer(.01) for _,_,v in S['own'] for g in v] or [Polygon()]);live=[q for q in RD if not q.get('gone')]
    A=[Polygon(t['边']).centroid for t in D.get('街上的造型',[]) if t.get('边')];mid=(sum(p.x for p in A)/len(A),sum(p.y for p in A)/len(A)) if A else None
    order={'main':0,'street':1,'rural':2,'lane':3,'alley':4}
    at={r['名字']:Point(r['在']) for r in D.get('改路',[]) if r.get('在')}
    def roads(nm):
        L=[q for q in live if q.get('n')==nm]
        if not L and nm in at:
            q=min(live,key=lambda q:q['l'].distance(at[nm]));L=[q] if q['l'].distance(at[nm])<6 and not q.get('n') else []
            if not L: print('  a name on a street that has one, or none near:',nm,q.get('n'),q['c'],round(q['l'].distance(at[nm]),1))
            for q in L: q['n']=nm
        return [q for q in L if mid is None or q['l'].distance(Point(mid))<2500]
    for r in sorted(D.get('改路',[]),key=lambda r:order.get((roads(r['名字']) or [{'c':'alley'}])[0]['c'],9)):
        L=roads(r['名字'])
        if not L: print('  no such street',r['名字']);n['STREET NOT FOUND']+=1;continue
        for q in L: q['pave']=r['路面'];n['street']+=1
        if r['名字'] not in PV: print('  only noted, not painted:',r['名字'],r['路面'],L[0]['c']);continue
        z=unary_union([q['l'].buffer(q['w']/2+6,cap_style=2) for q in L]);core=unary_union([q['l'].buffer(q['w']/2+.35) for q in L]);ks=[k for k in S['m'] if k!=5 and sum(g.intersection(core).area for g in S['m'][k] if g.intersects(core))>.3*core.area]
        oth=unary_union([q['l'].buffer(q['w']/2+.3) for q in live if q.get('n')!=r['名字'] and q['c'] in order and q['l'].distance(z)<1 and order[q['c']]<=order.get(L[0]['c'],4)]+[Polygon()])
        if trim:                                           # the street ends at the edge of the street it runs into, no tongue into it
            for q in live:
                if q.get('n')!=r['名字'] and q['c'] in order and q['l'].distance(core)<1 and order[q['c']]<=order.get(L[0]['c'],4) and any(q['l'].distance(Point(e))<1.5 and min(math.dist(e,z0) for z0 in(q['l'].coords[0],q['l'].coords[-1]))>q['w'] and sum(1 for p in L if min(math.dist(e,p['l'].coords[0]),math.dist(e,p['l'].coords[-1]))<1)==1 for p in L for e in(p['l'].coords[0],p['l'].coords[-1])): core=core.difference(q['l'].buffer(q['w']/2+.3))
        g=unary_union([h.buffer(.02) for k in ks for h in S['m'][k] if h.intersects(z)]).intersection(z.difference(oth).union(core)).difference(dn);P=pp(g,1.5)
        if not P: print('  nothing to pave',r['名字'],L[0]['c'],ks);n['NOTHING PAVED']+=1;continue
        dn=dn.union(unary_union(P).buffer(.01));S['own'].append((r['名字'],PV[r['名字']],P));n['m2 paved']+=round(sum(u.area for u in P))
    bt=STRtree([b['g'] for b in BL]);road=[g for v in S['m'].values() for g in v];rt=STRtree(road);st=[]
    for t in D.get('街上的造型',[]):
        if t.get('种类')=='过街':
            L=[e['点'] for e in t['两头']];b=BL[int(bt.nearest(LineString(L)))];b.setdefault('deco',[]).append(['l',L,t['名字'],t.get('最低',4)])
            for e in t['两头']:
                if e.get('接','杆子')=='杆子': b['deco'].append(['o',[list(e['点'])],'杆',t.get('高',5)]);st.append(Point(e['点']).buffer(.3))
        else:
            g=Polygon(t['边']).buffer(0);b=BL[int(t['房子'])] if str(t.get('房子') or '').isdigit() else BL[int(bt.nearest(g.centroid))];c=t.get('颜色') or next((v for k,v in CO.items() if k in t['名字']),'#c9a77a');b.setdefault('deco',[]).append(['p',t['边'],t['名字'],t.get('顶',3),c])
            if t.get('种类','站')=='站' and t.get('底',0)<.5:
                st.append(g.buffer(.4));o=sum(road[int(i)].intersection(g).area for i in rt.query(g,predicate='intersects'));h=sum(BL[int(i)]['g'].intersection(g).area for i in bt.query(g,predicate='intersects'))
                if o>.3: print('  stands on a road',t['名字'],[round(v,1) for v in g.centroid.coords[0]],round(o,1));n['ON A ROAD']+=1
                if h>.3: print('  stands in a house',t['名字'],[round(v,1) for v in g.centroid.coords[0]],round(h,1));n['IN A HOUSE']+=1
        n['street piece']+=1
    if st:
        su=STRtree(st)
        for i,p in enumerate(PT):                          # small things step aside
            h=su.query(Point(p[1],p[2]),'within')
            if not len(h) or p[0] in('dropk','tactile') or p[0][:3]=='zeb': continue
            c=st[int(h[0])].centroid;f=math.atan2(p[2]-c.y,p[1]-c.x);w=4.6 if p[0]=='sandpit' else .8;ok=None
            for d in range(1,60):
                for e in(0,.7,-.7,1.4,-1.4,2.2,-2.2):
                    q=Point(p[1]+math.cos(f+e)*d*.4,p[2]+math.sin(f+e)*d*.4)
                    if not len(su.query(q,'dwithin',distance=w)) and not len(rt.query(q,'dwithin',distance=.3)) and not len(bt.query(q,'dwithin',distance=.5)): ok=q;break
                if ok: break
            if ok: PT[i]=(p[0],ok.x,ok.y,*p[3:]);n['stepped aside '+p[0]]+=1
    print('dressed',D.get('地方'),dict(n));return n
