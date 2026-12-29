# 住家（spec.json 的数字）变成 lao 的房子，只为画外面
import json,math
import lao
from lao import B,r2
def mats(s):return s['外观']['墙料'].split()[-1]
def home(s,PL,**o):
    import types
    P=[s['编号']];b=B.__new__(B);b.ids=P;b.id=b.tg=P[0];b.name=b.key=str(P[0]);b.use=b.who=b.line='';b.place=PL;b.traces=[];b.win=(1,1,1,'cross');b.inw='#efe6d2'
    X=s['外观'];b.o=dict(trim='#e2dccb',frame=o.get('frame','#f2ecdc'),door=X['门颜色'],shut=None,eave='v:#7a6a58',plain=1);b.H=(3,);L=s['位置'];ca,sa=L['往右'];b.fr=types.SimpleNamespace(x=L['门面正中'][0],y=L['门面正中'][1],a=math.atan2(sa,ca),W=s['宽'],D=s['深'])
    def loc(x,y):
        dx,dy=x-b.fr.x,y-b.fr.y;return dx*ca+dy*sa,dx*sa-dy*ca
    b.fr.loc=loc;b.z0=L['一楼地板海拔'];b.parts={};b.masses=[];b.fl=[];b.ex=[];b.err=[];b.cams=[];b.doors=[];lao.ALL[b.key]=b
    W,D=s['宽'],s['深'];m=mats(s);R=X['屋顶'];rm='t:'+R['料'].split()[-1];ov=R['出檐'];wall='s:'+m if o.get('stone') else m
    b.mass([-W/2,0,W/2,D],R['檐口'],[wall],('gable',R['升高'],rm,'u' if '平行' in R['脊'] else 'v',ov),band=0,plinth=0)
    for q in X.get('块屋顶',[]):
        r=q['范围'];b.mass(r,q['檐口'],[wall],('gable',q['升高'],rm,q['脊'],ov*.8),band=0,plinth=0)
    f=b.floor(2.95,'wood','beam');I=[-W/2+.4,.4,W/2-.4,D-.4];b.rm('屋','living',I,nowin=1,nofill=1)
    for q in X.get('块屋顶',[]):
        r=q['范围'];k=[r[0]+.4,r[1]+.4,r[2]-.4,r[3]-.4]
        if k[2]-k[0]>.6 and k[3]-k[1]>.6:
            k=[max(k[0],I[2]+.1) if r[0]>0 else k[0],k[1] if abs(r[0])>W/2-.6 or 1 else k[1],min(k[2],I[0]-.1) if r[2]<0 else k[2],k[3]];
            if k[2]-k[0]>.5:b.rm('块%d'%len(f['rooms']),'living',k,nowin=1,nofill=1)
    from shapely.geometry import box
    G=[box(*q['r']) for q in b.masses]
    def at(F,c,blk):
        n=lao.ROT[F];best=[]
        for i,q in enumerate(b.masses):
            r=q['r'];lo,hi=(r[0],r[2]) if F in'SN' else (r[1],r[3])
            if lo<=c<=hi and (i>0)==bool(blk):best.append({'S':r[1],'N':r[3],'W':r[0],'E':r[2]}[F])
        return (max(best) if F in'NE' else min(best)) if best else None
    for w in X['窗']:
        a=at(w['面'],w['中'],w.get('块'))
        if a is None:continue
        b.w(w['面'],w['中'],w['底'],w['宽'],w['高'],'sash',at=a)
        if w.get('窗板'):
            n=lao.ROT[w['面']];hw=w['宽']/2
            for e in(-1,1):
                c=w['中']+e*(hw+hw/2+.16);q=(lambda u0,u1,t0,t1:[u0,min(a+n[1]*t0,a+n[1]*t1),u1,max(a+n[1]*t0,a+n[1]*t1)] if w['面'] in'SN' else [min(a+n[0]*t0,a+n[0]*t1),u0,max(a+n[0]*t0,a+n[0]*t1),u1])
                b.ex.append(dict(k='box',r=q(c-hw/2,c+hw/2,.0,.06),z=w['底'],h=w['高'],m='v:'+w['窗板']))
                for z in(.2,w['高']-.3):b.ex.append(dict(k='box',r=q(c-hw/2+.03,c+hw/2-.03,.06,.085),z=w['底']+z,h=.08,m='v:'+w['窗板']))
    pr=X.get('玻璃门廊')
    for d in X['门']:
        a={'S':0,'N':D,'W':-W/2,'E':W/2}[d['面']] if not d.get('块') else at(d['面'],d['中'],1);n=lao.ROT[d['面']];u,v=(d['中'],a-n[1]*.2) if d['面'] in'SN' else (a-n[0]*.2,d['中']);b.d(u,v,d['宽'],d['高'],kind='plain',shut=1)
    c=X['烟囱'] or []
    for q in c:
        cm='s:'+m if o.get('stone') else m;b.ex+=[dict(k='box',r=[q['u']-q['宽']/2,q['v']-q['深']/2,q['u']+q['宽']/2,q['v']+q['深']/2],z=R['檐口'],h=q['顶']-R['檐口'],m=cm),dict(k='box',r=[q['u']-q['宽']/2-.07,q['v']-q['深']/2-.07,q['u']+q['宽']/2+.07,q['v']+q['深']/2+.07],z=q['顶'],h=.1,m='#cfc8b6'),dict(k='cyl',u=q['u'],v=q['v'],z=q['顶']+.1,r=.13,h=.4,m='#c0785a',r2=.1)]
    for q in b.masses:          # 墙脚和屋脊
        r=q['r'];b.ex.append(dict(k='box',r=[r[0]-.05,r[1]-.05,r[2]+.05,r[3]+.05],z=-1.2,h=1.2,m='s:#a9a49a'))
        for F,(a0,a1) in(('S',(r[0],r[2])),('N',(r[0],r[2])),('W',(r[1],r[3])),('E',(r[1],r[3]))):
            A={'S':r[1],'N':r[3],'W':r[0],'E':r[2]}[F];cut=sorted((d['p'][0 if F in'SN' else 1]-d['w']/2-.18,d['p'][0 if F in'SN' else 1]+d['w']/2+.18) for d in f['doors'] if abs(d['p'][1 if F in'SN' else 0]-A)<.35);t=a0
            for x,y in cut+[(a1,a1)]:
                if x-t>.05:b.ex.append(dict(k='box',r=[t,A-.05,x,A] if F=='S' else [t,A,x,A+.05] if F=='N' else [A-.05,t,A,x] if F=='W' else [A,t,A+.05,x],z=-.3,h=.65,m='s:#a9a49a'))
                t=max(t,y)
        o_=ov*.7 if q is b.masses[0] else ov*.55;mid=((r[0]+r[2])/2,(r[1]+r[3])/2);zt=q['z1']+q['roof']['h'];rc=R.get('脊色','#efe9dc')
        b.ex.append(dict(k='box',r=[r[0]-o_,mid[1]-.14,r[2]+o_,mid[1]+.14] if q['roof']['ax']=='u' else [mid[0]-.14,r[1]-o_,mid[0]+.14,r[3]+o_],z=zt-.05,h=.16,m=rc))
    nt=X.get('屋顶的渔网')
    if nt:
        for q in b.masses[:1+int(nt.get('重一点',0)) or 1]:b.ex.append(dict(k='net',r=q['r'],ax=q['roof']['ax'],z=q['z1'],rise=q['roof']['h'],ov=ov,oe=ov*.7,c=nt['颜色'],st=nt['网眼'],t=nt['线粗'],gap=nt['浮球']['每隔'],dia=nt['浮球']['直径'],ball=nt['浮球']['颜色']))
    if pr:b.ex.append(dict(k='porch',r=pr['范围'],h=pr['高'],low=pr['矮墙'],side=pr['门']['面'],c=pr['框'],m=m,rm=rm))
    cp=X.get('门檐')
    if cp:b.ex+=[dict(k='box',r=[cp['中']-cp['宽']/2,-cp['伸出'],cp['中']+cp['宽']/2,0],z=cp['高']+.05,h=.08,m='s:#8f939a')]+[dict(k='rod',a=[cp['中']+e*(cp['宽']/2-.15),0,cp['高']-.35],b=[cp['中']+e*(cp['宽']/2-.15),-cp['伸出']+.1,cp['高']+.05],r=.025) for e in(-1,1)]
    lp=X.get('门灯')
    if lp:b.ex+=[dict(k='cyl',u=lp['中'],v=-.18,z=lp['高'],r=.09,h=.24,m='pap'),dict(k='cyl',u=lp['中'],v=-.18,z=lp['高']+.24,r=.12,h=.08,m='m:#4a5254',r2=.03),dict(k='rod',a=[lp['中'],0,lp['高']+.3],b=[lp['中'],-.18,lp['高']+.3],r=.015)]
    for q in X.get('门口的东西',[]):
        u,w=q['从'],q['宽'];n=q['东西']
        if '船桨' in n:b.ex+=[dict(k='rod',a=[u+.1+i*.22,-.45,0],b=[u+.18+i*.22,-.06,2.1+i*.12],r=.022,m='v:#b58d5e') for i in range(4)]+[dict(k='box',r=[u+.02+i*.22,-.5,u+.18+i*.22,-.44],z=0,h=.45,m='v:#4f8a8a') for i in(0,1)]
        elif '浮球' in n:b.ex+=[dict(k='box',r=[u,-.55,u+w,-.08],z=0,h=.4,m='v:#a5835c')]+[dict(k='ball',u=u+.13+.2*(i%3),v=-.42+.22*(i//3),z=.45,r=.11,m='#9fd6c8' if i%2 else '#8fc0da') for i in range(6)]
        elif '竹匾' in n:b.ex+=[dict(k='box',r=[u+a,-.6,u+a+.35,-.15],z=0,h=.45,m='v:#a5835c') for a in(.05,w-.4)]+[dict(k='cyl',u=u+w/2,v=-.42,z=.46,r=.5,h=.05,m='v:#d2b074')]+[dict(k='rod',a=[u+w/2-.3+.15*i,-.7,.53],b=[u+w/2-.3+.15*i,-.5,.53],r=.02,m='#b9c3c4') for i in range(5)]
        elif '海石竹' in n:b.ex+=[dict(k='cyl',u=u+.2,v=-.25,z=0,r=.15,h=.28,m='#c0785a',r2=.19),dict(k='flowers',u=u+.2,v=-.25,z=.3,r=.2,c='#d98aa0',n=22)]
    st=s['位置'].get('门前路')
    if st:
        L_,n,h,dd=st['长'],st['级数'],st['每级高'],st['每级深'];de=X['门'][0]['中'];y=-(L_-n*dd);w=st['宽']/2
        if pr:
            # 从门廊侧门出来，绕到前面
            sg=1 if pr['门']['面']=='E' else -1;X0=pr['范围'][2] if sg>0 else pr['范围'][0];de=X0+sg*.75;b.ex.append(dict(k='box',r=[min(X0,X0+sg*1.4),y,max(X0,X0+sg*1.4),0],z=-1,h=1,m='s:#a9a49a'))
            b.ex.append(dict(k='box',r=[pr['范围'][0]-.1,pr['范围'][1]-.1,pr['范围'][2]+.1,0],z=-1.2,h=1.2,m='s:#a9a49a'))
        else:b.ex.append(dict(k='box',r=[de-w,y,de+w,0],z=-1,h=1,m='s:#a9a49a'))
        for i in range(n):b.ex.append(dict(k='box',r=[de-w,y-(i+1)*dd,de+w,y-i*dd],z=-(i+1)*h-1,h=1,m='s:#a9a49a'))
    elif pr:b.ex.append(dict(k='box',r=[pr['范围'][0]-.1,pr['范围'][1]-.1,pr['范围'][2]+.1,0],z=-1.2,h=1.2,m='s:#a9a49a'))
    return b
def dump(b):b.finish();return b.dump()
