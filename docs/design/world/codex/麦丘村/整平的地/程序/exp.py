import sys,time,pickle,json,os;nm=sys.argv[1];t=time.time();g={};sys.argv=['x',nm];exec(compile(open('/tmp/lv/plan.py').read().split("if __name__=='__main__'")[0],'plan','exec'),g);t1=time.time()
import numpy as np,shapely as sh
sys.path.insert(0,'/tmp/lv');import walls_plan
w=walls_plan.make(g);t2=time.time()
OUT,BP,H,HP,HG,pav,ALL=[g[k] for k in('OUT','BP','H','HP','HG','pav','ALL')];r2=lambda a:[[round(float(x),2),round(float(y),2)] for x,y in a];mp=lambda a:[[round(float(x),2),round(float(-y),2)] for x,y in a]
ring=lambda q:dict(外圈=r2(sh.get_coordinates(q.exterior)[:-1]),**({'洞':[r2(sh.get_coordinates(i)[:-1]) for i in q.interiors]} if len(q.interiors) else {}))
r3=lambda a:[[round(float(x),3),round(float(-y),3)] for x,y in a]
wl=lambda G:[dict(外圈=r3(sh.get_coordinates(t.exterior)[:-1]),**({'洞':[r3(sh.get_coordinates(i)[:-1]) for i in t.interiors]} if len(t.interiors) else {})) for t in sh.get_parts(sh.set_precision(sh.make_valid(G),.002)) if t.geom_type=='Polygon' and t.area>.01]
LIP=[t for q in((g['APR'] if BP else sh.Point()),g['VRG']) if not q.is_empty for t in sh.get_parts(q.buffer(.002)) if t.geom_type=='Polygon']
_pt=g['_ptt']
def _pv(q):
    k=_pt.query(q,'intersects');return sh.union_all([_pt.geometries[j].intersection(q) for j in k]) if len(k) else sh.Polygon()
def _nl(t):
    B=sh.box(*t.buffer(.3).bounds);o=[_L0.geometries[k] for k in _L0.query(B)];x0,y0,x1,y1=B.bounds
    for q in LIP[_n0:]:
        b=q.bounds
        if b[0]<x1 and b[2]>x0 and b[1]<y1 and b[3]>y0:o.append(q)
    return o
_L0=sh.STRtree(LIP);_n0=len(LIP)
def hp(G):            # 不是一个平面的小块：连每个点的高度一起给
    o=[]
    for t in sh.get_parts(sh.simplify(G.buffer(-.02,join_style=2).buffer(.021,join_style=2),.012)):
        if t.geom_type!='Polygon' or t.area<.05:continue
        t_=t.buffer(-.02);t_=t if t_.is_empty else t_;c=sh.get_coordinates(sh.segmentize(t_.boundary,.5));x0,y0,x1,y1=t.bounds;X,Y=np.meshgrid(np.arange(x0+.3,x1,.6),np.arange(y0+.3,y1,.6));m=sh.contains_xy(t_,X,Y);c=np.r_[c,np.c_[X[m],Y[m]]];z=g['after'](c[:,0],c[:,1]);lp=[q for q in sh.get_parts(sh.difference(_pv(t.buffer(.25,join_style=2)),sh.union_all(_nl(t)),grid_size=.0005)) if q.geom_type=='Polygon' and q.area>.01] if not pav.is_empty else [];LIP.extend(q.buffer(.002) for q in lp);o.append(dict(ring(t),压在路下的边=[ring(sh.simplify(q,.01)) for q in lp],点高=[[round(float(v),2) for v in(*p,q)] for p,q in zip(c,z)]))
    return o
parts=lambda q,a=.05:[ring(t) for t in sh.get_parts(q) if t.geom_type=='Polygon' and t.area>a]
OWNH=[11084,11051,11082] if nm=='麦丘村' else [];OWN=sh.union_all([o['g'] for o in OUT if o['house'] in OWNH]+[HG[i] for i in OWNH]).buffer(.35) if OWNH else sh.Point()      # 这两家照自己已经点过头的平台，不动
if OWNH:
    OUT=[o for o in OUT if o['house'] not in OWNH];ow=sh.transform(OWN,lambda c:np.c_[c[:,0],-c[:,1]]);w['net'].w=[v for v in w['net'].w if not ow.contains(sh.Point((v['a']+v['b'])/2))];w['sol']=w['net'].solids();w['bad']=w['net'].check(w['sol']);g['REB']=[j for j in g['REB'] if BP[j][1].get('家') not in OWNH];ow2=ow.buffer(.6);w['gate']=[q for q in w['gate'] if not ow2.contains(sh.Point(q['c']))];w['hedge']=[q for q in w['hedge'] if not ow.contains(sh.Point((np.array(q[0])+np.array(q[1]))/2))];g['WAY']=[v for v in g['WAY'] if v['house'] not in OWNH];w['net'].p=[q for q in w['net'].p if not ow2.contains(sh.Point(q['c']))]
print('新开的小院门',len(g['XG']),'走不到路的',g['NOST'])
PS,BS=w['net'].rails();J=dict(地方=nm,说明='坐标是地图坐标，米；x 向东，y 向南。高度是海拔。平台的面：高 + (x-中心x)*斜向东 + (y-中心y)*斜向南。',
 平台=[dict(家=int(o['house']),名=o['note'],**ring(o['g']),中心=o['c'],高=o['z'],斜向东=o['sx'],斜向南=o['sy'],一楼=H[o['house']]) for o in OUT],
 车位改动=[{k:v for k,v in BP[j][1].items()} for j in sorted(set(g['REB']))],车位摆不下=[dict(家=int(h),门=m) for h,m in g['BAD']],
 门口的地=hp(g['APR']) if BP else [],人行道铺到墙脚=hp(sh.difference(g['VRG'],g['APR'],grid_size=.0005) if BP else g['VRG']),车位=[dict(外圈=r2(sh.get_coordinates(q.exterior)[:-1]),家=b.get('家'),高=round(float(b['高']),3),中心=[round(float(v),2) for v in b['中心']],斜向东=round(float(b['斜向东']),4),斜向南=round(float(b['斜向南']),4)) for q,b in BP if b.get('家') not in OWNH],
 空地=[dict(种类=q[0],**ring(q[1]),中心=[round(float(v),2) for v in q[3]],高=round(q[5],3),斜向东=round(float(q[4][0]),4),斜向南=round(float(q[4][1]),4)) for q in g['PL'] if len(q)>3],
 墙=[dict(轮廓=wl(o['net']),中线=[mp(sh.get_coordinates(l)) for l in o['lines']],顶=o['top'],脚=round(o['foot'],2),厚=o['T'],种类=sorted({v['kind'] for v in o['walls']})) for o in w['sol']],
 护栏柱子=[[*mp([p[0]])[0],round(p[1],2)] for p in PS],护栏横杆=[dict(两头=mp([a,b]),脚=round(z,2),高=h) for a,b,z,h in BS],树篱=[dict(两头=mp([a,b]),脚=round(z,2)) for a,b,z in w['hedge']],
 大门=[dict(种类=q['kind'],柱子=mp([q['a'],q['b']]),地高=round(q['z'],2),柱高=round(q['h'],2),朝街=mp([q['n']])[0]) for q in w['gate'] if 'a' in q],没有围墙可接改成开口的大门=[mp([q['c']])[0] for q in w['gate'] if 'bad' in q],
 台阶和小路=[dict(家=int(v['house']),起点=r2([v['p']])[0],朝院子=[round(float(x),3) for x in v['n']],级数=int(v['k']),车位高=round(v['bay'],2),院子高=round(v['yard'],2),类型=v['typ'],长=round(float(v['Lr']),2),平台长=round(float(v.get('ld',0)),2),小路=r2(v['path'])) for v in g['WAY']],
 停车场里的格子=g['INLOT'],小棚地面=[dict(号=int(a),原=b,新=c) for a,b,c in g['SH']],照自己平台的房子=OWNH,不整平的房子=[int(i) for i in g['FLOAT']])
Z=g['GZ'];F=f'/tmp/lv/data/{nm}';os.makedirs(F,exist_ok=True);ok=np.isfinite(Z);lo=float(np.floor(Z[ok].min()))-1 if ok.any() else 0;im=np.where(ok,np.clip(np.round((np.where(ok,Z,lo)-lo)*100)+1,1,65535),0).astype('uint16')

if OWNH:
    X,Y=np.meshgrid(g['GX'],g['GY']);im[sh.contains_xy(OWN,X,Y)]=0
from PIL import Image;Image.fromarray(im).save(F+'/外面的地_半米一格.png');J['外面的地']=dict(文件='外面的地_半米一格.png',左上角=[float(g['GX'][0]),float(g['GY'][0])],一格=.5,怎么读='高度 = 最低 + (像素 - 1) / 100；像素 0 的地方不改',最低=lo)

# —— 外面的地做成一张接得准的面：贴着围墙、车位、人行道的边剪开，2 米一格，靠边 1 米一格，没有裂缝
def land():
    tl=g['tiles'];Zg=g['GZ'];BL=[q for G in(ALL,g['bayu'] if BP else None,g['APR'] if BP else None,g['VRG'],pav,OWN if OWNH else None) if G is not None and not G.is_empty for q in tl(G)]
    if not BL or not np.isfinite(Zg).any():return None
    U0=sh.union_all(BL);BL+=[q for q in sh.get_parts(sh.difference(sh.make_valid(U0.buffer(.07,join_style=2).buffer(-.07,join_style=2)),sh.make_valid(U0),grid_size=.00005)) if q.geom_type=='Polygon' and q.area>1e-5 and not q.buffer(-.0005).is_empty]      # 石板和石板中间的细缝里不长草
    bt=sh.STRtree(BL);x0=math.floor(g['GX'][0]/2)*2;y0=math.floor(g['GY'][0]/2)*2;nx=int((g['GX'][-1]-x0)//2);ny=int((g['GY'][-1]-y0)//2);I,J_=np.meshgrid(np.arange(nx),np.arange(ny));cx=x0+2*I+1;cy=y0+2*J_+1
    ix=((cx-g['GX'][0])/g['CE']).round().astype(int).clip(0,len(g['GX'])-1);iy=((cy-g['GY'][0])/g['CE']).round().astype(int).clip(0,len(g['GY'])-1);z=Zg[iy,ix];nat=g['N'](cx.ravel(),cy.ravel()).reshape(cx.shape);import scipy.ndimage as nd
    act=np.isfinite(z)&(np.abs(np.where(np.isfinite(z),z,0)-nat)>.04);act=nd.binary_dilation(act,iterations=2)&np.isfinite(z);act[:, :2]=act[:,-2:]=False;act[:2]=act[-2:]=False
    B_=sh.box(x0+2*I.ravel(),y0+2*J_.ravel(),x0+2*I.ravel()+2,y0+2*J_.ravel()+2);a,b=bt.query(B_,'intersects');hit=np.zeros(B_.shape,bool);hit[a]=True;cov=np.zeros(B_.shape,bool);ca,cb=bt.query(B_,'covered_by');cov[ca]=True;hit=hit.reshape(cx.shape)&act;cov=cov.reshape(cx.shape)
    fine=nd.binary_dilation(hit,np.ones((3,3)))&act;coarse=act&~fine;V=[];F=[];n=0
    def quad(ax,ay,s):
        nonlocal n
        k=len(ax);p=np.stack([np.c_[ax,ay],np.c_[ax+s,ay],np.c_[ax+s,ay+s],np.c_[ax,ay+s]],1).reshape(-1,2);V.append(p);o=n+4*np.arange(k)[:,None];F.append(np.concatenate([o+[0,2,1],o+[0,3,2]]));n+=4*k
    fj=np.pad(fine,1);nb=np.stack([fj[:-2,1:-1],fj[1:-1,2:],fj[2:,1:-1],fj[1:-1,:-2]])&coarse;e_=nb.any(0);m=coarse&~e_;quad(x0+2.*I[m],y0+2.*J_[m],2.)
    for j,i in zip(*np.where(e_)):      # 粗格靠着细格：边上加一个中点
        X0,Y0=x0+2*i,y0+2*j;c=[(X0,Y0),(X0+2,Y0),(X0+2,Y0+2),(X0,Y0+2)];md=[(X0+1,Y0),(X0+2,Y0+1),(X0+1,Y0+2),(X0,Y0+1)];r=[]
        for k in range(4):r+=[c[k]]+([md[k]] if nb[k,j,i] else [])
        r=np.array([(X0+1,Y0+1)]+r,float);V.append(r);q=len(r)-1;F.append(np.array([[n,n+1+(k+1)%q,n+1+k] for k in range(q)]));n+=len(r)
    j,i=np.where(fine);ax=(x0+2.*i[:,None]+[0,1,1,0]).ravel();ay=(y0+2.*j[:,None]+[0,0,1,1]).ravel();c=sh.box(ax,ay,ax+1,ay+1);a,b=bt.query(c,'intersects');h=np.zeros(len(c),bool);h[a]=True;quad(ax[~h],ay[~h],1.);O=np.argsort(a,kind='stable');a=a[O];b=b[O];st=np.searchsorted(a,np.arange(len(c)+1));h[bt.query(c,'covered_by')[0]]=False      # 整格都盖住的不用剪
    for k in np.where(h)[0]:
        try:r=sh.difference(c[k],sh.union_all(bt.geometries[b[st[k]:st[k+1]]],grid_size=.0005),grid_size=.0005)
        except Exception:r=sh.difference(c[k],sh.union_all(bt.geometries[b[st[k]:st[k+1]]],grid_size=.001),grid_size=.001)
        for q in sh.get_parts(r):
            if q.geom_type!='Polygon' or q.area<.004:continue
            t=sh.get_coordinates(sh.constrained_delaunay_triangles(q)).reshape(-1,4,2)[:,:3];s=(t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0]);t[s>0]=t[s>0][:,::-1];V.append(t.reshape(-1,2));F.append(n+np.arange(len(t)*3).reshape(-1,3));n+=len(t)*3
    V=np.concatenate(V);F=np.concatenate(F);U_,ix=np.unique(np.round(V,3),axis=0,return_inverse=True);F=ix.reshape(-1)[F];W=sh.union_all([sh.box(x0+2*i,y0+2*a_,x0+2*i+2,y0+2*b_+2) for i in range(nx) for a_,b_ in runs(act[:,i])]) if act.any() else sh.Polygon()
    return U_,g['after'](U_[:,0],U_[:,1],True),F,W
def runs(v):
    d=np.diff(np.r_[0,v.astype(int),0]);return list(zip(np.where(d==1)[0],np.where(d==-1)[0]-1))
import math

# 门前台阶：一楼比门前的院子高过 30 厘米的，每级约 14 厘米，踏面 30 厘米，门口先一块 1 米的平台；直着放不下就沿着墙走
def dsteps():
    o=[];t_=sh.STRtree([q['g'] for q in OUT]) if OUT else None
    if t_ is None:return o
    for i in g['main']:
        d=g['HP'][i].get('door')
        if not d or i not in H or i in OWNH or i in (11059,11060):continue        # 11059、11060 的石阶做在房子里
        d=np.array(d,float);inn=np.array(g['front'](i)[0]);ou=-inn;sd=np.array([-ou[1],ou[0]]);k_=[int(k) for k in t_.query(sh.Point(d+ou*1.2),'dwithin',.3) if OUT[k]['house']==i]
        st_=not k_ and bool(g['onpav'](np.array([sh.Point(d+ou*.9)]))[0])      # 门直接开在人行道上
        if not k_ and not st_:
            b_=[BP[k][1] for k in g['bayt'].query(sh.Point(d+ou*.9),'intersects')] if g['bayt'] else []
            if b_:
                zb_=float(g['bayz'](b_[0],*(d+ou*.9)))
                if H[i]-zb_>.18:INS_.append(dict(家=int(i),在='车位',门=[round(float(v),2) for v in d],朝外=[round(float(v),3) for v in ou],一楼=round(float(H[i]),2),院子高=round(zb_,2),级数=max(1,int(math.ceil((H[i]-zb_-.02)/.165)))))
            continue
        zy=float(g['zat'](OUT[k_[0]],*(d+ou*1.2))) if k_ else float(min(g['SUR']([v[0]],[v[1]])[0] for v in(d+ou*.9,d+ou*.6+sd*2.6,d+ou*.6-sd*2.6)));dz=H[i]-zy
        if dz<.30 or (st_ and dz>3.2):continue
        rc=lambda a,b,w:sh.LineString([a,b]).buffer(w/2,cap_style='flat');best=None;Dn=sh.Point(d).buffer(14)
        if not st_:
            own=sh.union_all([v['g'].intersection(Dn) for v in OUT if v['house']==i and abs(float(g['zat'](v,*(d+ou*1.2)))-zy)<.06]).buffer(.05)
            bad=sh.union_all([q.intersection(Dn) for q,_ in BP if q.distance(Dn)<1]+([g['npv'](sh.Point(d)).intersection(Dn),pav.intersection(Dn)] if not pav.is_empty else [])+[HG[h].intersection(Dn) for h in HG if HG[h].distance(sh.Point(d))<8 and h!=i]+[q for q in SOL_ if q.distance(sh.Point(d))<8]+[sh.LineString(q['柱子']).buffer(.3) for q in J['大门'] if sh.LineString(q['柱子']).distance(sh.Point(d))<9]);okp=own if pav.is_empty else own.union(pav.intersection(Dn).buffer(.02))
            for n in sorted({max(2,int(math.ceil((dz-.02)/.145))),max(2,int(math.ceil((dz-.005)/.17)))},reverse=True):
                ln=.30*(n-1)
                for wy,dr,a0,pl,w_ in [('直',ou,d+ou*1.,rc(d+ou*.02,d+ou*1.,1.5),1.5)]+[('沿墙',sd*s,d+ou*.6+sd*s*.75,rc(d+ou*.05,d+ou*1.15,1.5),1.1) for s in(1,-1)]:
                    e_=a0+dr*ln;F_=sh.union_all([pl,rc(a0,e_,w_)]).difference(HG[i].buffer(.03));ft=rc(e_,e_+dr*.8,1.)
                    if F_.difference(own).area<.04 and F_.intersection(bad).area<.02 and ft.intersection(okp).area>.92*ft.area and not ft.intersects(HG[i].buffer(-.02)) and F_.area>0:best=(wy,dr,a0);break
                if best:break
        else:n=max(2,int(math.ceil((dz-.02)/.145)))
        q_=dict(家=int(i),在='人行道' if st_ else '院子',门=[round(float(v),2) for v in d],朝外=[round(float(v),3) for v in ou],一楼=round(float(H[i]),2),院子高=round(zy,2),级数=n)
        if best:o.append(dict(q_,走法=best[0],朝下走=[round(float(v),3) for v in best[1]],第一级=[round(float(v),2) for v in best[2]]))
        else:INS_.append(q_)
    return o
INS_=[];SOL_=[q for q in (sh.transform(o['net'],lambda c:np.c_[c[:,0],-c[:,1]]) for o in w['sol']) if not q.is_empty]
J['门前台阶']=dsteps();J['台阶收进屋里']=INS_;print('门前台阶 门外',len(J['门前台阶']),'收进屋里',len(INS_))
_rf=[]
for i,h in HG.items():
    c=np.concatenate([sh.get_coordinates(sh.segmentize(q.buffer(.25,join_style=2).exterior,1.)) for q in sh.get_parts(h) if q.geom_type=='Polygon']);z=g['after'](c[:,0],c[:,1])
    if i in H:_rf.append(dict(家=int(i),一楼=round(float(H[i]),2),四周最低=round(float(z.min()),2),四周最高=round(float(z.max()),2)))
_kb=[];_pq=sh.STRtree([*g['_ptt'].geometries]+[t for t in g['tiles'](g['VRG']) if t.geom_type=='Polygon']);_hu=sh.STRtree(list(HG.values()))
for o in OUT:
    _kk=_pq.query(o['g'],'dwithin',.15)
    if not len(_kk):continue
    bd=sh.simplify(o['g'],.03).boundary.intersection(sh.union_all([_pq.geometries[j].buffer(.13) for j in _kk]));hh=[_hu.geometries[j] for j in _hu.query(bd,'dwithin',.2)]
    if hh:bd=bd.difference(sh.union_all(hh).buffer(.12))
    for l in sh.get_parts(sh.line_merge(bd) if bd.geom_type!='LineString' else bd):
        if l.geom_type!='LineString' or l.length<.5:continue
        c=sh.get_coordinates(sh.simplify(l,.03))
        for p_,q_ in zip(c,c[1:]):
            if np.hypot(*(q_-p_))<.15:continue
            m_=(p_+q_)/2;_kb.append([int(o['house']),*[round(float(v),2) for v in (*p_,*q_)],round(float(g['zat'](o,*m_)),2),round(float(g['SUR']([m_[0]],[m_[1]])[0]),2)])
J['贴路的边']=_kb;J['房脚']=_rf;J['不做的车位']=g['NOCAR']
_L=land()
if _L:np.savez_compressed(F+'/外面的地面.npz',V=_L[0],Z=_L[1],F=_L[2]);J['外面的地']['范围']=[ring(q) for q in sh.get_parts(sh.simplify(_L[3],0)) if q.area>1]
json.dump({str(i):[r2(sh.get_coordinates(q.exterior)[:-1]) for q in sh.get_parts(h) if q.geom_type=='Polygon'] for i,h in HG.items()},open(F+'/房子轮廓.json','w'))
json.dump(J,open(F+'/整平.json','w'),ensure_ascii=False,separators=(',',':'))
# 从外面看高过 3.5 米的墙：给线脚和扶壁的位置
if len(w['net'].w):
    hw=[];a_=np.array([v['a'] for v in w['net'].w]);b_=np.array([v['b'] for v in w['net'].w]);d=b_-a_;L_=np.hypot(*d.T);n=np.c_[d[:,1],-d[:,0]]/np.maximum(L_,1e-6)[:,None];mm=(a_+b_)/2;zz=[g['after']((mm+n*s*.4)[:,0],-(mm+n*s*.4)[:,1]) for s in(1,-1)]
    for k,v in enumerate(w['net'].w):
        s=1 if zz[0][k]<zz[1][k] else -1;lo,hi=float(min(zz[0][k],zz[1][k])),float(max(zz[0][k],zz[1][k]))
        if v['top']-lo>3.5 and L_[k]>.3:hw.append(dict(两头=mp([a_[k],b_[k]]),朝外=mp([n[k]*s])[0],墙脚=round(lo,2),里面的地=round(min(hi,v['top']),2),顶=v['top']))
    J['高墙']=hw;json.dump(J,open(F+'/整平.json','w'),ensure_ascii=False,separators=(',',':'))
J_drop=g.get('不砌的围墙米',0);print('不砌的围墙米',J_drop,'斜坡口',g.get('斜坡口'),'旧斜坡还给院子',len(g['OLDR']),'停车场连成一片（几格,最多改多少米,在哪里）',g['LOT'],'院门做不成',g['NOGW'],'车位走不到前门',[int(v['house']) for v in g['WAY'] if v.get('通') is False],'停车场里的格子',len(g['INLOT']))
# —— 检查
C={};sl=np.array([np.hypot(o['sx'],o['sy']) for o in OUT]);C['院子斜过2%']=[int(o['house']) for o,s in zip(OUT,sl) if s>.021 and o['lv']!=1];C['前院斜过5%']=[int(o['house']) for o,s in zip(OUT,sl) if s>.0505]
T=sh.STRtree([o['g'] for o in OUT]);a,b=T.query(T.geometries,'intersects') if len(OUT) else ([],[]);C['平台叠在一起']=[[int(OUT[i]['house']),int(OUT[j]['house']),round(OUT[i]['g'].intersection(OUT[j]['g']).area,1)] for i,j in zip(a,b) if i<j and OUT[i]['g'].intersection(OUT[j]['g']).area>.5 and abs(OUT[i]['z']-OUT[j]['z'])>.06]
C['院子比一楼高']=[[int(o['house']),round(o['z']-H[o['house']],2)] for o in OUT if o['lv']==0 and o['z']>H[o['house']]]
if len(w['net'].w):
    m=np.array([(v['a']+v['b'])/2 for v in w['net'].w]);d=np.array([v['b']-v['a'] for v in w['net'].w]);n=np.c_[d[:,1],-d[:,0]]/np.hypot(*d.T)[:,None];z1=g['after']((m+n*.35)[:,0],-(m+n*.35)[:,1]);z2=g['after']((m-n*.35)[:,0],-(m-n*.35)[:,1]);tp=np.array([v['top'] for v in w['net'].w]);ft=np.array([v['foot'] for v in w['net'].w]);lw=np.minimum(z1,z2)
    C['墙脚悬空']=[[*mp([m[i]])[0],round(float(ft[i]-lw[i]),2)] for i in np.where(ft>lw+.02)[0]];C['墙从外面看高过3.5米']=[[*mp([m[i]])[0],round(float(tp[i]-lw[i]),1)] for i in np.where(tp-lw>3.5)[0]];C['墙被土埋住']=[[*mp([m[i]])[0],round(float(np.maximum(z1,z2)[i]-tp[i]),2)] for i in np.where(np.maximum(z1,z2)>tp+.05)[0]]
C['门前台阶放不下']=[q['家'] for q in J['门前台阶'] if q['走法']=='放不下'];C['墙没接好']=w['bad'];C['没有围墙可接改成开口的大门']=J['没有围墙可接改成开口的大门'];C['大门两边不一样高']=[]
for q in w['gate']:
    if 'a' in q:
        z=g['after']([q['a'][0],q['b'][0]],[-q['a'][1],-q['b'][1]])
dz=np.maximum(np.abs(np.diff(Z,axis=0))[:,:-1],np.abs(np.diff(Z,axis=1))[:-1]);dz=np.where(np.isfinite(dz),dz,0);j,i=np.where(dz>.4)
if len(j):
    x_,y_=g['GX'][i],g['GY'][j];n0=g['N'](x_,y_);nz_=np.maximum(np.abs(g['N'](x_+.5,y_)-n0),np.abs(g['N'](x_,y_+.5)-n0));k_=(dz[j,i]>nz_*1.15+.1)&(nz_<.3);j,i=j[k_],i[k_]
P=sh.points(g['GX'][i],g['GY'][j]);far=~sh.dwithin(ALL,P,1.)&(g['_dp'](P)>.8) if len(P) else np.zeros(0,bool);C['外面的地太陡(斜过80%)的格子']=int(far.sum());C['太陡在哪里']=[[round(float(v),1) for v in sh.get_coordinates(p)[0]] for p in P[far][::max(1,int(far.sum())//12)]]
wy={v['house'] for v in g['WAY']};C['有车位却没有路到门口']=[int(i) for i in g['main'] if i not in wy and any(o['house']==i and o['lv']==0 and any(o['g'].distance(BP[k][0])<.5 for k in g['bayt'].query(o['g'],'dwithin',.5)) for o in OUT)] if g['bayt'] else []
_L=C['有车位却没有路到门口'];C['有车位却没有路到门口']=[];C['车位跟院子一样平不用另外铺路']=[];C['房子没有门的数据']=[]
for _i in _L:
    if not g['HP'][_i].get('door'):C['房子没有门的数据'].append(_i);continue
    O_=[o for o in OUT if o['house']==_i];dz_=min((abs(float(g['bayz'](BP[k][1],*np.array(BP[k][0].centroid.coords[0])))-float(g['zat'](o,o['g'].centroid.x,o['g'].centroid.y))) for o in O_ for k in g['bayt'].query(o['g'],'dwithin',.5)),default=9);C['车位跟院子一样平不用另外铺路' if dz_<.2 else '有车位却没有路到门口'].append(_i)
json.dump(C,open(F+'/检查.json','w'),ensure_ascii=False,indent=0)
print('结果',nm,'计划',round(t1-t),'墙',round(t2-t1),'总',round(time.time()-t),'平台',len(OUT),'墙段',len(w['net'].w),'|',{k:(v if isinstance(v,int) else len(v)) for k,v in C.items() if k!='太陡在哪里'})
