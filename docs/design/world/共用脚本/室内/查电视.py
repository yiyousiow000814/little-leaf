# 查每一台电视：跟地上小物、墙面凸出、台面、家具有没有重叠，台面上有没有东西挡着屏幕，转过的椅子有没有压到小物。只印不合格的
# python3 查电视.py codex夹
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 房间 import *
B=R
LIB.clear()
for e in json.load(open(B+'共用/装修/东西/清单.json')):
    for k,v in e['文件'].items(): LIB[k]=v['盒']
def zb(t): b=libbox(t[0]);return t[3]+b[2],t[3]+b[5]
def hits(x,T=None,eps=.004):
    T=T or x['r']['东西'];out=[]
    for i in x['A']:
        v=T[i];q=itembox(v,-eps);a,b=zb(v)
        if '矮柜' in v[0]:          # 分成柜子和电视两块，不是一整个盒子
            s=.80 if '小' in v[0] else 1.3;w=.365 if '小' in v[0] else .56;P=[(quad(v[1],v[2],v[4],-s/2+eps,-.196,s/2-eps,.186),0,.42),(quad(v[1],v[2],v[4],-w,-.13,w,.10),.42,b)]
        else: P=[(q,a,b)]
        for j,t in enumerate(T):
            if j==i or not libbox(t[0]) or t[0][:2]=='灯_': continue
            c,d=zb(t);qq=itembox(t)
            for p,a_,b_ in P:
                if min(b_,d)-max(a_,c)>.006 and p.intersection(qq).area>1e-4: out.append((i,j,t[0]));break
        for n,f,h,_,z in norm(x)['F']:
            if NOF.search(n): continue
            for p,a_,b_ in P:
                if min(b_,z+h)-max(a_,z)>.01 and p.buffer(-.004).intersection(f).area>.0015: out.append((i,None,n));break
    return out
def cab_of(x,v):
    return next(((n,f,h) for n,f,h,d,z in norm(x)['F'] if z<.1 and abs(h-v[3])<.06 and f.contains(Point(v[1],v[2]))),None)
def local(v,p): a=math.radians(v[4]);dx,dy=p[0]-v[1],p[1]-v[2];return dx*math.cos(a)+dy*math.sin(a),-dx*math.sin(a)+dy*math.cos(a)
def infront(x,T):
    "台面上、挡在屏幕前面的"
    o=[]
    for i in x['A']:
        v=T[i]
        if v[0]!='台_现代电视': continue
        z=quad(v[1],v[2],v[4],-.54,-.60,.54,.0)
        c=cab_of(x,v)
        for j,t in enumerate(T):
            if j!=i and t[0][:2]=='台_' and abs(t[3]-v[3])<.05 and libbox(t[0]) and itembox(t).intersection(z).area>.0008 and (not c or c[1].buffer(.03).contains(Point(t[1],t[2]))) and libbox(t[0])[5]>.09: o.append((i,j,t[0]))
    return o
if __name__=='__main__':
    RR,miss=找房间(re.compile('.*电视'));n=0
    for x in RR:
        T=x['r']['东西'];e=['碰 '+h[2] for h in hits(x)]+['屏幕前有 '+h[2] for h in infront(x,T)];Fu=norm(x)['F']
        for z in x['r'].get('转椅子') or []:
            for nm,q,h,_,zz in Fu:
                if math.hypot(q.centroid.x-z['心'][0],q.centroid.y-z['心'][1])<.01: e+=['椅子压到 '+t[0] for t in T if t[0][:2]=='地_' and libbox(t[0]) and itembox(t).intersection(q.buffer(-.02)).area>.002]
        if e: n+=1;print(x['pl'],x['no'],x['r']['层'],x['r']['名'],e)
    print('有电视的房间',len(RR),'对不上',len(miss),'不合格',n)
