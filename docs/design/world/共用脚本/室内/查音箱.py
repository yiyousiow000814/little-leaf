# 全部有音箱、黑胶唱机的房间：碰不碰别的小物、家具、墙和门扫过的地方；音响柜上的小物有没有悬着或者插进音箱。python3 查音箱.py codex夹
import sys,re,collections;sys.dont_write_bytecode=True
from 房间 import *
SP=re.compile('台_(布面音箱|圆音箱|直筒音箱|圆饼音箱|带屏幕的音箱|条形音箱)|地_黑胶');CAB=re.compile('收音机柜|唱机柜')
RR,miss=找房间(SP,CAB);bad=[];C=collections.Counter()
for x in RR:
    x['ti']=-1;N=norm(x);T=x['r']['东西'];B=[(itembox(t),t[3]+libbox(t[0])[2],t[3]+libbox(t[0])[5]) if t[0][:2] in('台_','地_','椅_','大_','墙_') and libbox(t[0]) else None for t in T]
    def no(w,a,b=''): bad.append((x['pl'],x['no'],x['r']['层'],x['r']['名'],w,a,b));C[w]+=1
    for j,t in enumerate(T):
        if not SP.match(t[0]): continue
        q,a,b=B[j]
        for k,z in enumerate(B):
            if z and k!=j and T[k][0][:3] not in('大_墙','大_长') and min(b,z[2])-max(a,z[1])>.012 and q.buffer(-.004).intersection(z[0]).area>.0004 and not(SP.match(T[k][0]) and k<j): no('碰小物',t[0],T[k][0])
        if t[0][0]=='地':
            for nm,f,h,_,z in N['F']:
                if z<.8 and not NOF.search(nm) and q.buffer(-.01).intersection(f).area>.002: no('碰家具',t[0],nm)
            if q.difference(N['P'].buffer(.02)).area>.002: no('出墙',t[0])
            if any(k=='门' and quad(c[0],c[1],math.degrees(math.atan2(d[1],d[0])),-w,-.6,w,.6).intersection(q).area>.01 for k,c,d,w,*_ in N['op']): no('挡门',t[0])
    for nm,f,h,c,z in N['F']:
        if CAB.match(nm):
            for j,t in enumerate(T):
                if B[j] and t[0][:2]=='台_' and f.contains(Point(t[1],t[2])) and .45<t[3]<1.2 and abs(t[3]-.62)>.012: no('柜面上悬着',nm,(t[0],t[3]))
print('房间',len(RR),'对不上',len(miss),'不合格',len(bad),dict(C))
for b in bad[:12]: print(b)
