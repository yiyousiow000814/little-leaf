import sys,csv,io
from solve import *
import solve as S,all as A
nar,mid,tac,zb,out,left,zq,tw,sf=pickle.load(open('sol2.pkl','rb'));r16=pickle.load(open('r16.pkl','rb'));res=pickle.load(open('res.pkl','rb'));mv,turn=pickle.load(open('mv.pkl','rb'))
wrap=lambda a:(a+math.pi)%(2*math.pi)-math.pi
Rr=json.load(open(os.environ['LAMPS765'])   # game/terrain/places/world_lamps.json of PR 765
);R_=[r for r in Rr['new']+Rr['old'] if r[10] not in Rr['skip']]
from scipy.spatial import cKDTree
import numpy as np
t=cKDTree(np.array([[r[0],r[2]] for r in R_]))
def cid(p):
    d,i=t.query(p);return (int(R_[i][10]),round(float(d),2),R_[i]) if d<2.5 else ('','',None)
# 1 geojson
n=0
for g in sorted(glob.glob(R+'*/地图/小物件.geojson')):
    raw=open(g,encoding='utf-8').read();j=json.loads(raw);nl=raw.endswith('\n')
    d=lambda j:json.dumps(j,ensure_ascii=False,separators=(',',':'))+('\n' if nl else '')
    c=0
    same=d(j)==raw
    for f in j['features']:
        p=f['properties'];k=tuple(f['geometry']['coordinates'][:2])
        if p.get('style') and p['kind'] not in('signal','walksig') and not p.get('on_wall') and k in mv:
            f['geometry']['coordinates'][:2]=list(mv[k]);c+=1
            if p.get('face') is not None and turn[k]:p['face']=round(wrap(p['face']+turn[k]),3)
    if c:
        assert same,g
        open(g,'w',encoding='utf-8').write(d(j));n+=c
print('geojson lamps',n,'of',len(mv))
# 2 the two lists Codex reads
def edit(fn,xi,yi,fi=None,nx=None):
    raw=open(fn,encoding='utf-8-sig',newline='').read();eol='\r\n' if '\r\n' in raw else '\n';rows=list(csv.reader(io.StringIO(raw)));c=0
    for r in rows[1:]:
        if not r[xi]:continue
        k=(float(r[xi]),float(r[yi]))
        if k in mv and not(r[-3]=='是' if fi else r[6]):
            r[xi],r[yi]=map(str,mv[k]);c+=1
            if fi is not None and r[fi] and turn[k]:r[fi]=str(round(wrap(float(r[fi])+turn[k]),3))
    b=io.StringIO();csv.writer(b,lineterminator=eol).writerows(rows);open(fn,'w',encoding='utf-8-sig',newline='').write(b.getvalue());print(fn[-12:],c,len(rows)-1)
edit(R+'共用/路灯/新加的路灯.csv',3,4,8);edit(R+'共用/路灯/旧灯挪了哪些.csv',4,5)
# 3 the list of this round
why=lambda p:'、'.join(x for x,s in(('站在人行道中间',mid),('旁边剩的路太窄',nar),('压到或贴着盲道',tac),('挡在斑马线口',zb),('灯脚伸到路面上',sf),('站在路面上',r16)) if p in s)
A.KEYS[:]=[mv.get(p,p) for p in KEYS];A.LT=STRtree([Point(p) for p in A.KEYS])
rd=lambda v:'' if v is None else round(v,2)
W_=[];sh=[]
for p in sorted(mv,key=lambda q:(LM[q]['towns'][0],q)):
    if p in tw and tw[p]!=p and p!=tw[p]:own=tw[p]
    else:own=p
    m=res[p];q=mv[p];g=A.measure(Point(q),q) or {};b=out.get(own) or r16.get(own);i,dd,row=cid(p)
    W_.append(['、'.join(LM[p]['towns']),RD[m['road']]['n'] or '',LM[p]['style'],i,*p,*q,round(math.dist(p,q),2),b[4].replace('后面','靠人行道后面').replace('路边外面','路面外面').replace('路边','同一处靠路缘') if b[4]!='沿街' else f'沿街 {b[2]:g} 米',why(own),'是' if abs(turn[p])>.3 else '',rd(m.get('kerb')),rd(m.get('free')),rd(g.get('kerb')),rd(g.get('free'))])
with open(R+'共用/路灯/2027-01-02_再挪的路灯.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('地方 街 款式 765编号 旧x 旧y 新x 新y 挪多远 怎么挪 为什么 换了朝向 原来离路缘 原来旁边能走 新的离路缘 新的旁边能走'.split());w.writerows(W_)
# 4 lamps Codex itself stands somewhere else, where that spot blocks people
bad_=lambda m:bool(m and m.get('kind')=='人行道' and (m['free']<m['need']-.05 or m['kerb']>.75 and m['back']>.75 and m['width']<=6 and m['kerb']<2.6 or m['tac'] is not None and m['tac']<.28))
Q=[]
for p in LM:
    if not LM[p]['style'] or p in mv or p in zq or res[p]['kind']!='人行道':continue
    i,dd,row=cid(p)
    if dd and dd>.05:
        n_=A.measure(Point(row[0],row[2]),p)
        if bad_(n_) :Q.append(['、'.join(LM[p]['towns']),LM[p]['style'],i,round(row[0],2),round(row[2],2),*p,dd,round(n_['kerb'],2),round(n_['free'],2)])
with open(R+'共用/路灯/765里放偏的路灯.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('地方 款式 765编号 765现在x 765现在y 资料x 资料y 差多远 现在离路缘 现在旁边能走'.split());w.writerows(sorted(Q))
with open(R+'共用/路灯/站前街的路灯_等整条街重画.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('款式 765编号 x y 现在的问题 离路缘 旁边能走 人行道宽'.split())
    for p in sorted(zq):m=res[p];w.writerow([LM[p]['style'],cid(p)[0],*p,why(p),rd(m.get('kerb')),rd(m.get('free')),rd(m.get('width'))])
print('rows',len(W_),'codex off',len(Q),'zq',len(zq),[why(p) for p in zq if why(p)],'no id',sum(r[3]=='' for r in W_))
c=collections.Counter(w for r in W_ for w in r[10].split('、'));print(c,collections.Counter(r[9].split(' ')[0] for r in W_),collections.Counter(r[0].split('、')[0] for r in W_).most_common(12))
d=[r[8] for r in W_];print(np.median(d),max(d),sum(x<=1 for x in d),sum(x>5 for x in d))
print([r for r in W_ if '红岩' in r[0]])
