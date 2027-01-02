"""车和人走一遍的路线 → gd/路线.json，再用 走.gd 走。只印碰到的。TUN=名字 python3 walk.py"""
from cams import P
from lay import *
import subprocess
J=json.load(open(OUT+'尺寸和位置.json'));R=[]
def path(n,pts,w,h,door=0.):R.append(dict(n=n,w=w,h=h,door=door,p=pts))
def line(u,a,b,hk=0.,st=.25):
    o=[]
    for s in np.arange(min(a,b),max(a,b),st):q=P(s,u(s) if callable(u) else u,hk);_,_,t=at(float(s));o.append(q+[math.atan2(t[0],t[1])])
    return o
for k,n in((-1,'左洞'),(1,'右洞')):
    for u,m in((4.45,'里边车道 卡车'),(8.65,'外边车道 卡车'),(10.75,'路肩 小车')):path(n+m,line(k*u,-30,LEN+30),2.5 if '卡' in m else 1.9,4.3 if '卡' in m else 1.6)
    path(n+'走道 人',line(k*12.86,-7.5,LEN+7.5,HK),.5,1.75);path(n+'里边走道 人',line(k*1.42,-.9,LEN+.9,HK),.5,1.75)
for x in J['逃生门']:
    for d in(0.,1.):
        o=[]
        for u in np.arange(-4,4.01,.1):q=P(x,float(u),HK);_,nn,_=at(x);o.append(q+[math.atan2(nn[0],nn[1])])
        path(f'逃生门 {x:g} 米 '+('开着' if d else '关着，应该碰到'),o,.5,1.75,d)
for p in PO:          # 中间的活动护栏、防撞头要挡得住
    o=[]
    for u in np.arange(-3,3.01,.1):q=P(p.s-p.sg*17,float(u),0);o.append(q+[0.])
    path(p.nm+'活动护栏 小车横着开，应该碰到',o,1.6,1.5)
g=os.environ.get('GD','工作目录/高速/gd');json.dump(dict(r=R,doors=J['逃生门']),open(g+'/路线.json','w'),ensure_ascii=False)
o=subprocess.run(['timeout','100',os.environ.get('GODOT','/opt/gd/Godot_v4.6.3-stable_linux.x86_64'),'--headless','--path',g,'-s','res://环境/走.gd'],capture_output=True,text=True);L=[l for l in (o.stdout+o.stderr).split('\n') if l.startswith('走 ') or 'SCRIPT' in l];open(OUT+'走.txt','w').write('\n'.join(L))
ok=0
for l in L:
    hit='碰到 0 ' not in l;want='应该碰到' in l;gap='没有地面 0 ' not in l
    if hit!=want or gap or 'SCRIPT' in l:print('要看',l[:300])
    else:ok+=1
print(KEY,'走了',len(L),'条路，没问题',ok)
