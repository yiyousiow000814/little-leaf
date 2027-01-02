# 家具上的现代小灯跟 装修 里的小物碰不碰。python3 查小灯.py codex夹 [出.pkl]；灯的位置在 共用/家具/现代小灯.json
import sys,re,collections;sys.dont_write_bytecode=True
from 房间 import *
# 每款灯从下到上几截：(半径, 从, 到)
PF={'布罩':[(.053,0,.02),(.010,.02,.14),(.088,.138,.27)],'玻璃球':[(.055,0,.05),(.073,.05,.185)],'可调台灯':[(.055,0,.02),(.03,.02,.31)],'蘑菇':[(.053,0,.06),(.03,.06,.13),(.084,.13,.218)],'褶纸':[(.051,0,.05),(.073,.052,.212)],'彩玻璃':[(.061,0,.212)],'藤罩':[(.054,0,.1),(.087,.13,.252)],'随身灯':[(.046,0,.03),(.01,.03,.155),(.068,.155,.225)]}
LAMP=json.load(open(R+'共用/家具/现代小灯.json'))['灯']
def lamps(x,N):
    fl=x['rr'].get('家具');fl=fl if fl is not None else [f for f in x['L'].get('家具',[]) if f.get('房间')==x['rr']['名']];out=[]
    for f,(n,q,h,d,z) in zip(fl,N['F']):
        if f.get('型号') not in LAMP: continue
        if any(f.get('范围') and k.get('拿掉',{}).get('范围')==f['范围'] for k in x['r'].get('换椅子') or [] if isinstance(k.get('拿掉'),dict)): continue
        c=q.centroid;a=math.atan2(d[1],d[0])+math.pi/2;cs,sn=math.cos(a),math.sin(a)
        for l in LAMP[f['型号']]: u,v=l['x'],-l['z'];out.append((f['型号'],l['款'],c.x+u*cs-v*sn,c.y+u*sn+v*cs,z+l['高'],q))
    return out
def hits(x,Ls,T,only=None):
    out=[]
    for m,st,u,v,y,q in Ls:
        for j,t in enumerate(T):
            if only is not None and j!=only or t[0][:2] not in('台_','墙_','大_','挂_') or not libbox(t[0]) or abs(t[1]-u)>1.8 or abs(t[2]-v)>1.8 or t[0][:3]=='大_墙': continue
            b=libbox(t[0]);g=itembox(t)
            if any(min(t[3]+b[5],y+b1)-max(t[3]+b[2],y+a1)>.008 and g.distance(Point(u,v))<r-.003 for r,a1,b1 in PF[st]): out.append((j,t,m,st,(u,v,y),q))
    return out
if __name__=='__main__':
    RR,miss=找房间(re.compile('^$x'),re.compile('^('+'|'.join(map(re.escape,LAMP))+')$'));bad=[];n=0
    for x in RR:
        x['ti']=-1;N=norm(x);Ls=lamps(x,N);n+=len(Ls);H=hits(x,Ls,x['r']['东西'])
        if H: bad.append((x,Ls,H))
    C=collections.Counter(h[1][0] for b in bad for h in b[2]);print('房间',len(RR),'灯',n,'不合格',len(bad),C.most_common(12));print([(x['pl'],x['no'],H[0][1][0],H[0][2]) for x,_,H in bad[:4]])
    if len(sys.argv)>2: pickle.dump(bad,open(sys.argv[2],'wb'))
