import sys,csv,shutil
from solve import *
DO='--write' in sys.argv
nar,mid,tac,zb,out,left,zq,tw,sf=pickle.load(open('sol2.pkl','rb'));r16=pickle.load(open('r16.pkl','rb'));res=pickle.load(open('res.pkl','rb'))
mv={p:tuple(b[:2]) for p,b in out.items()};mv.update({p:tuple(b[:2]) for p,b in r16.items()})
for p,q in tw.items():
    if q in mv:mv[p]=mv[q]
def nrm(Q,j):
    f=frame(Point(Q),j);return None if f is None else math.atan2(f[1][1],f[1][0])
wrap=lambda a:(a+math.pi)%(2*math.pi)-math.pi
# what face means
st=collections.Counter()
for p,v in LM.items():
    m=res[p]
    if v['style'] and v['face'] is not None and m.get('road') is not None and m.get('kind')=='人行道':
        a=nrm(p,m['road'])
        if a is None:continue
        c=[('atan2(y,x)',a+math.pi),('atan2(x,y)',math.pi/2-(a+math.pi)),('-',-(a+math.pi))]
        for n,x in c:st[n,abs(wrap(x-v['face']))<.15]+=1
print(st)
turn={}
for p,q in mv.items():
    j=res[p]['road'];a,b=nrm(p,j),nrm(q,j)
    turn[p]=0 if a is None or b is None else wrap(b-a)
print('turned >0.3',sum(abs(t)>.3 for t in turn.values()),[ (p,round(t,2)) for p,t in turn.items() if abs(t)>.3][:12])
pickle.dump((mv,turn),open('mv.pkl','wb'))
