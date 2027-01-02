"""出入口.json（匝道、停车湾、隔音墙的形状）和 匝道坡度.json（每条匝道够不够长）"""
import sys,re,subprocess;sys.path.insert(0,'工作目录/高速/line')
o=sys.argv[1]
from core import *
import exit as X
J=json.load(open(HERE+'网页_高速.json'));r=lambda a,n=2:np.round(np.asarray(a,float),n).tolist();Q=[]
for q in X.RAMPS:Q.append(dict(号=q.i,出口=q.n,离开高速=bool(q.lv),跨过高速=bool(q.over),**{'点说明':'x, y, 路面高, 半宽, 沿匝道米'},点=r(np.c_[q.P,q.z,q.h,q.L]),最陡=round(float(q.gr.max())*100,1)))
t=subprocess.run(['python3',W+'ramps2.py'],capture_output=True,text=True,cwd=W).stdout;t=re.sub(r'np\.float64\(([^)]*)\)',r'\1',t);G=[]
for l in t.splitlines():
    if '[(' in l:
        n,b=l.split(' ',1);e=eval(b,{'__builtins__':{}},{'inf':1e9,'nan':None})
        for i,k,dz,L_,g,m in e:G.append(dict(出口=n,号=i,是='出口' if k=='出' else '入口',高速比旧路高=dz,可以用来下坡的长=L_,要多陡=f'{g}%',还差多长=m,够=bool(g<=8)))
json.dump(dict(说明='地图坐标。做好的三个出口：每条匝道每 3 米一点。别的出口只有平面形状，太短，没有做',匝道=Q,停车湾=[dict(沿线=a,边='左' if b<0 else '右') for a,b in json.load(open(HERE+'全线/清单.json'))['停车湾']] if len(json.load(open(HERE+'全线/清单.json'))['停车湾'][0])==2 else json.load(open(HERE+'全线/清单.json'))['停车湾'],隔音墙=J['wall'],没做的匝道平面=[dict(号=i,出口=v['n'],点=v['p']) for i,v in enumerate(J['r']) if v['n'] not in {q.n for q in X.RAMPS}]),open(o+'/出入口.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(G,open(o+'/匝道坡度.json','w'),ensure_ascii=False,indent=0)
by={}
for g in G:by.setdefault(g['出口'],[]).append(g)
for n,v in by.items():print(n,'够',sum(x['够'] for x in v),'/',len(v),'最高差',max(x['高速比旧路高'] for x in v),'最多还差',max(x['还差多长'] for x in v))

import roads
RL=[]
for k,i,a,b,h,t_,s_ in UNDER:
    if k=='铁路' and 0<h-float(depth(np.linspace(a,b,9)).max())<5.6:RL.append(dict(铁路=i,沿线=[round(a),round(b)],高差=round(h,1),净高=round(h-float(depth(np.linspace(a,b,9)).max()),1)))
json.dump(dict(说明='道路号是 城外/全图/道路高度.json 里「道路」的次序，从 0 数起；新高度每点 x、y、路面高，只换从到那一段。老地面跟着路挖',放低=roads.CHG,改不了=roads.SKIP,铁路净高不够=RL,桥加长=[dict(过的是=f'{k}{i}',桥头沿线=s,加长=m) for k,i,s,m in LONGER]),open(o+'/旧路要改的高度.json','w'),ensure_ascii=False,separators=(',',':'));print('放低',len(roads.CHG),'改不了',roads.SKIP,RL)
