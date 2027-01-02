# 麦丘村房子的图纸：python3 gsheets.py 编号。A3 横，毫米；底图是模型正投影，尺寸和模型出自同一份数
import json,math,os,sys,csv
import numpy as np
HID=sys.argv[1];t_=open('/tmp/w/sheets.py').read()
X=f'/tmp/w/x{HID}/';OUT=f'/tmp/w/sheets{HID}';os.makedirs(OUT,exist_ok=True)
hh=[q for q in json.load(open('/tmp/mq/麦丘村.json')) if q['编号']==int(HID)][0]
i=t_.index('exec(open(');t_=t_[:i].replace("X='/tmp/w/x/';OUT=os.environ.get('OUT','/tmp/w/sheets');os.makedirs(OUT,exist_ok=True)",'').replace("DIM=json.load(open(X+'尺寸和位置.json'));","").replace('/tmp/w/ortho.json',f'/tmp/w/ortho{HID}.json').replace('/tmp/w/ort/',f'/tmp/w/ort{HID}/').replace('麦丘村 11082　住家（一个人和一只狗）',f"麦丘村 {HID}　{hh['名字'] or hh['用途']}（{hh['住的人']['谁']}）")
t_=t_.replace('第 1 版 2027-01-01','第 1 版 2027-01-02')
exec(t_)
D=json.load(open(X+'尺寸.json'));CO=json.load(open(X+'色号_从模型算出.json'));E=hh['外观'];RF=E['屋顶'];HW,DE=hh['宽']/2,hh['深'];EV,RD=RF['檐口'],RF['脊高'];EO,GO=RF['出檐'],RF['山墙出檐'];BL=[b['范围'] for b in hh['旁边的块']];BR=E.get('块屋顶',[])
FL=D['位置']['一楼地板海拔'];GY=round(D['院子海拔']-FL,3);px,pz=D['位置']['门面正中'];rx,rz=D['位置']['往右'];RY=math.degrees(math.atan2(-rz,rx))%360
U0=min([-HW]+[b[0] for b in BL]);U1=max([HW]+[b[2] for b in BL]);UC=(U0+U1)/2;STONE='石头' in E['层'][0]['料']
WIN=[(f'C{i+1}',q) for i,q in enumerate(D['窗'])];DOOR=[(q['号'],q) for q in D['门']]
fn={'S':'正面','N':'背面','W':'左面','E':'右面'}
CN={'door_step':'前门石板','back_step':'后门石板','rain_barrel':'接雨水的木桶'};NT={}
if os.path.exists(X+'东西说明.json'):
    for k,(a,b) in json.load(open(X+'东西说明.json')).items():CN[k]=a;NT[k]=b
BB=json.load(open(X+'bbox.json'));lo_=min(-.95,BB['house_body'][0][1]-.05);CY=(7.7+lo_)/2;ST=D.get('台阶',{}).get('front_steps')
for k_,(a_,b_,z_) in list(D['东西'].items()):
    if abs(a_)+abs(b_)+abs(z_)<1e-6:l_,h_=BB[k_];D['东西'][k_]=[round((l_[0]+h_[0])/2,2),round(-(l_[2]+h_[2])/2,2),round(l_[1],2)]
YB=(lo_+.1) if lo_<-1.2 else GY
CFG_SH='shutter(' in open(f'/tmp/w/cfg_{HID}.py').read()
# ---- A-00 总平面 ----
Z0=json.load(open(f'/tmp/w/site{HID}.json'));x0_,y0_,x1_,y1_=Z0['角'];SC0=next(q for q in(75,100,125,150,200,250,300) if max((x1_-x0_)*1000/q/255,(y1_-y0_)*1000/q/225)<=1)
s=S('A-00',f'总平面 1:{SC0}','从正上方拍成品：房子在这一包；院子、墙、树篱、大门在 A12；人行道在 A16。三样一起放。数字是海拔米。');s.head(14,283,'总平面')
v=V(s,16+(x1_-x0_)*500/SC0-(x0_+x1_)/2*1000/SC0,152-(y0_+y1_)/2*1000/SC0,SC0);SH['总平面']=dict(w=Z0['w'],h=Z0['h']);v.img('总平面',(x0_+x1_)/2,(y0_+y1_)/2)
for c_ in Z0['圈']:v.line(c_,lw=.9,ls='--',c=RED,z=7)
v.line([(-HW,0),(HW,0),(HW,DE),(-HW,DE),(-HW,0)],lw=1.2,z=7);v.tag(0,0,'原',c=RED,r=2.6,z=5.4)
Rw=[]
for i_,q in enumerate(Z0['地']):
    n_=f'G{i_+1}';a_,b_=q['中'];a_=min(max(a_,x0_+1),x1_-1);v.tag(a_,b_,n_,c='#2e7d46',r=3,z=5.6);Rw.append([n_,q['名'],f"{q['高']:.2f}",f"{q['高']-FL:+.2f}"])
for i_,q in enumerate(Z0['门']):
    n_=f'D{i_+1}';(a_,b_),(c_,d_)=q['柱'];v.line([(a_,b_),(c_,d_)],lw=2,c=BLUE,z=8);v.tag((a_+c_)/2,(b_+d_)/2,n_,c=BLUE,r=3,z=5.6);Rw.append([n_,f"{q['种']}，柱中到柱中 {math.hypot(a_-c_,b_-d_)*1000:.0f}",f"{q['地']:.2f}",f"{q['地']-FL:+.2f}"])
if ST:Rw.append(['S','门前石阶脚下的街面',f"{FL+ST['脚高']:.2f}",f"{ST['脚高']:+.2f}"])
x=292;s.head(x,283,'地面和大门');y=s.table(x,279,['号','是什么','海拔','比地板'],Rw+[['原','一楼地板，模型原点',f'{FL:.2f}','±0.00']],[11,54,19,19],5.6,6.8)
s.head(x,y-9,'放到世界里');s.t(x,y-14,f'position = ({px}, {FL}, {pz})\nrotation_y = {RY:.3f} 度　scale = 1\n房子 {2*HW*1000:.0f} × {DE*1000:.0f}（外皮）\n红虚线 = 整平的地的边',7,va='top')
nx,nz=-rz,-D['位置']['往屋里'][1]
s.head(x,y-44,'北');cx_,cy_=x+14,y-62;s.l([cx_,cx_+nx*11],[cy_,cy_+nz*11],c=RED,lw=1.6);s.t(cx_+nx*14,cy_+nz*14,'北',7.5,c=RED,ha='center',va='center')
# ---- A-01 平面 ----
FS=bool(ST and ST.get('正面'));SC1=100 if FS else 75 if DE>11 or min([b_ for a_,b_,z_ in D['东西'].values()]+[0])<-2.2 and not ST else 60
s=S('A-01',f'一楼平面 1:{SC1}','剖在地板以上 1.20 米。u 往右（从街上看），v 往屋里，原点在正面墙外皮正中、一楼地板。');s.head(14,283,'一楼平面')
v=V(s,160-UC*1000/SC1,96 if FS else 68,SC1)
def box_(a,b,c,d,fc,z=3,ec='none',lw=.7):v.poly([(a,b),(c,b),(c,d),(a,d)],fc=fc,ec=ec,lw=lw,zorder=z)
for a,b,c,d in [(-HW,0,HW,DE)]+[tuple(q) for q in BL]:box_(a,b,c,d,'#7d7a74',3,INK)
F=hh['里面'][0]
for r in F['房间']:box_(*r['范围'],'#f4efe2',4)
for a,b,c,d in F['隔墙']:box_(a,b,c,d,'#bdb8ab',5,INK,.5)
for q in F['内门']:
    c,w,at=q['中'],q['宽'],q['在'];t=.07 if abs(at)>.3 else .07
    T_=.07 if any(abs((b+d)/2-at)<.1 or abs((a+e)/2-at)<.1 for a,b,e,d in F['隔墙']) else .22
    (box_(c-w/2,at-T_,c+w/2,at+T_,'#f4efe2',6) if q['向']=='u' else box_(at-T_,c-w/2,at+T_,c+w/2,'#f4efe2',6));x,y=(c,at) if q['向']=='u' else (at,c);v.tag(x,y,'口' if q['种']=='通口' else '门',c=GR,r=2.7,z=5.4)
def skin(q): # 洞口所在墙的外皮
    b=BL[q['块']-1] if q.get('块') else (-HW,0,HW,DE);return {'S':b[1],'N':b[3],'W':b[0],'E':b[2]}[q['面']]
def W_(q):return q.get('洞宽') or q['宽']
for n,q in WIN+DOOR:
    f=q['面'];c=q['中'];w=W_(q);a0=skin(q);k=1 if f in'SW' else -1;a1=a0+k*.40;o=a0+k*.137;lo,hi=sorted((a0,a1))
    box_(*((c-w/2,lo,c+w/2,hi) if f in'SN' else (lo,c-w/2,hi,c+w/2)),'#f4efe2',6)
    L=lambda y,lw,cc=INK:v.line([(c-w/2,y),(c+w/2,y)] if f in'SN' else [(y,c-w/2),(y,c+w/2)],lw=lw,c=cc,z=8)
    if n[0]=='C':L(a0,.5);L(a1,.5);L(o-.022,.9,BLUE);L(o+.022,.9,BLUE)
    else:
        sg=1 if f=='S' else -1;y0=a0+sg*.16;hx=c-w/2*sg;ang=math.radians(90);pts=[(hx+sg*w*math.cos(t),y0+sg*w*math.sin(t)) for t in np.linspace(0,ang,24)];v.line(pts,lw=.5,ls='--',c=RED,z=8);v.line([(hx,y0),pts[-1]],lw=2,c=E['门颜色'],z=9)
    m=a0-k*.5;v.tag(*((c,m) if f in'SN' else (m,c)),n,c=BLUE if n[0]=='C' else RED,r=3.6,z=6.6)
for r in F['房间']:
    a,b,c,d=r['范围'];x,y=v.p((a+c)/2,(b+d)/2);s.t(x,y,f"{r['名']}\n{(c-a)*1000:.0f} × {(d-b)*1000:.0f}",7 if r['名']!='过道' else 6.4,ha='center',va='center')
for q in E['烟囱']:
    a,b,w,d=q['u'],q['v'],q['宽'],q['深'];box_(a-w/2,b-d/2,a+w/2,b+d/2,'none',8,RED,.9);x,y=v.p(a,b);s.t(x,y,'烟囱',5.6,c=RED,ha='center',va='center')
if ST and ST.get('正面'): # 台阶正对着街往下走
    a_,b_=ST['平台'];o_=-ST['伸出'];box_(a_,ST['脚在'],b_,-.02,'#e9dfc6',2,INK,.6);n_=ST['级数']-1
    for i_ in range(n_+1):y_=o_-i_*ST['每级深'];v.line([(a_,y_),(b_,y_)],lw=.4,c=INK,z=3)
    m_=(a_+b_)/2;v.line([(m_,ST['脚在']+.1),(m_,o_+.3)],lw=.6,c=RED,z=4);x_,y_=v.p(b_+.12,ST['脚在']+.25);s.t(x_,y_,f"上 {ST['级数']} 级",5.6,c=RED)
elif ST:
    a_,b_=ST['平台'];o_=-ST['伸出'];box_(ST['脚在'],o_,b_,-.02,'#e9dfc6',2,INK,.6);n_=ST['级数']-1
    for i_ in range(n_+1):x_=a_-i_*ST['每级深'];v.line([(x_,o_),(x_,-.02)],lw=.4,c=INK,z=3)
    v.line([(ST['脚在']+.1,o_/2),(a_+.3,o_/2)],lw=.6,c=RED,z=4);x_,y_=v.p(ST['脚在']+.15,o_/2);s.t(x_,y_+1,f"上 {ST['级数']} 级",5.6,c=RED)
IT=list(D['东西']);IN={k:f'Y{i+1}' for i,k in enumerate(IT)}
b0=v.p(0,0)[1]-(abs(ST['脚在'])*1000/SC1+3 if ST and ST.get('正面') else 7 if ST else 0)
def ops(f,sk):return sorted(e for n,q in WIN+DOOR if q['面']==f and abs(skin(q)-sk)<.01 for e in(q['中']-W_(q)/2,q['中']+W_(q)/2))
v.chain([-HW]+ops('S',0)+[HW],b0-21);v.dim((U0,0),(U1,0),b0-29) if BL else v.dim((-HW,0),(HW,0),b0-29)
v.chain([-HW]+ops('N',DE)+[HW],v.p(0,DE)[1]+17,oth=DE)
v.chain([0]+ops('W',-HW)+[DE],v.p(U0,0)[0]-17,'v',-HW);v.chain([0]+ops('E',HW)+[DE],v.p(U1,0)[0]+17,'v',HW);v.dim((-HW,0),(-HW,DE),v.p(U0,0)[0]-25,'v')
for (a,b,c,d) in BL:
    v.chain([a]+ops('S',b)+[c],b0-21,oth=b);v.chain([a]+ops('N',d)+[c],v.p(0,DE)[1]+17,oth=d);o=a if a<-HW else c;v.chain([0,b,d],v.p(o,0)[0]+(-9 if o<0 else 9),'v',o)
x=328;s.head(x,283,'放到世界里');s.t(x,278,f'position = ({px}, {FL}, {pz})\nrotation_y = {RY:.2f} 度　scale = 1\n世界 x = {px} {rx:+.4f} u {rz and -rz or 0:+.4f} v\n世界 z = {pz} {rz:+.4f} u {rx:+.4f} v\n模型里 X = u，Y = 高，Z = -v\n门前地面海拔 {D["院子海拔"]:.2f}（地板 {GY:+.2f}）',7,va='top')
iw=hh['位置'].get('往屋里');s.t(x,278,'',7)
y=245;s.head(x,y,'说明');s.t(x,y-5,f'外墙厚 400，隔墙厚 120，屋里净高 2980。\n外门往屋里开 90 度，合页在从外面看的左边、钉在屋里那一面。\n「门」是里面的门，宽 950；「口」没有门扇。\n阁楼不进人。室内的家具另有室内图。',7,va='top')
s.head(x,212,'屋外的件');s.table(x,208,['号','是什么','u','v','高'],[[IN[k],CN.get(k,k),f'{a:.2f}',f'{b:.2f}',f'{z:+.2f}'] for k,(a,b,z) in D['东西'].items()],[9,31,13,13,13],5,6.2)
for k,(a,b,z) in D['东西'].items():v.tag(a+(.62 if k.endswith('step') else 0),b-(.1 if b<0 else -.1),IN[k],c='#2e7d46',r=2.9,z=5.6)
# ---- 立面 ----
ZT=EV-EO*((RD-EV)/HW if '山墙' in RF['脊'] else (RD-EV)/(DE/2))*1.+.06;ZR=RD+.06
LX={'S':lambda c:c,'N':lambda c:-c,'W':lambda c:-c,'E':lambda c:c}
import slicer;DC={k:slicer.side_colours(f'{X}{k}.glb') for k in CO if k.startswith('door_M')}
cm_=lambda k,m:CO.get(k,{}).get(m,{}).get('平均');dk_='door_M1' if 'door_M1' in CO else 'door_M1_down'
MT=[[n_,c_] for n_,c_ in [['墙、窗边灰泥',cm_('house_body','mq_plaster')],['墙上的石头' if STONE else '石脚',cm_('house_body','mq_stone')],['石缝',cm_('house_body','mq_joint')],['瓦',cm_('house_roof','mq_tile')],['木窗框',cm_('house_body','mq_paint')],['前门外面',DC[dk_][0]],['前门里面',DC[dk_][1]]]+([['窗板',cm_('house_body','mq_wood')]] if any(q.get('窗板') for _,q in WIN) or CFG_SH else [])+[['水槽、落水管',cm_('house_roof','mq_metal')],['封檐板、椽头',cm_('house_roof','mq_wood')]] if c_]
cen={'S':UC,'N':-UC,'W':-DE/2,'E':DE/2};ext={'S':(U0,U1),'N':(-U1,-U0),'W':(-DE,0),'E':(0,DE)}
for no,f,nm,im in(('A-02','S','正面（街上看）1:50','立面_南'),('A-03','N','背面 1:50','立面_北'),('A-04','W','左面 1:50','立面_左'),('A-05','E','右面 1:50','立面_右')):
    s=S(no,nm,'底图从模型正面直接拍，有光。表里是没有光的材质色，所以比图上白。门口的小东西见 Y 图。');v=V(s,168-cen[f]*20,92,50);v.img(im,cen[f],CY);s.head(14,283,nm);a,b=ext[f];lx=LX[f]
    if not(ST and f=='S'):s.l([v.p(a-.7,0)[0],v.p(b+.7,0)[0]],[v.p(0,GY)[1]]*2,lw=1.6,z=7)
    else:
        q_=[ST['脚高']]*2 if ST.get('正面') else [-1.307-.0274*t_ for t_ in(a-.7,b+.7)];s.l([v.p(a-.7,0)[0],v.p(b+.7,0)[0]],[v.p(0,t_)[1] for t_ in q_],lw=1.6,z=7);v.note(1.07,-.7,62,-24,f"门前石阶 {ST['级数']} 级，每级高 {ST['每级高']*1000:.0f}，深 {ST['每级深']*1000:.0f}\n平台 {(ST['平台'][1]-ST['平台'][0])*1000:.0f} × {ST['伸出']*1000:.0f}，街面 {FL+ST['脚高']:.2f}")
    op=[(n,q) for n,q in WIN+DOOR if q['面']==f];y0=v.p(0,YB)[1];ed=sorted(lx(q['中'])+k*W_(q)/2 for n,q in op for k in(-1,1))
    al=sorted(set([a,b]+[e for e in ed]+([-HW,HW] if f in'SN' else [])));v.chain([e for i,e in enumerate(al) if i==0 or e-al[i-1]>.03],y0-12,oth=GY);v.dim((a,GY),(b,GY),y0-20)
    xl=v.p(a,0)[0]-14;v.chain([GY,0,EV,RD] if GY<-.02 else [0,EV,RD],xl,'v',a-.25)
    for n,q in op:
        w=W_(q);c=lx(q['中']);isw=n[0]=='C';bt=q.get('底',0) if isw else 0;h_=q.get('洞高') or q['高'];o=.62 if (isw and q.get('窗板')) else .14
        v.dim((c+w/2,bt),(c+w/2,bt+h_),v.p(c+w/2+o,0)[0]+2,'v');v.tag(c,bt+h_+.45,n,c=BLUE if isw else RED,r=3.6,z=6.6)
        if isw:v.dim((c+w/2,0),(c+w/2,bt),v.p(c+w/2+o,0)[0]+2,'v')
    ch=E['烟囱'][0]['顶'];xr=v.p(b+.5,0)[0]+6
    for h_,tx in((GY,f'地 {GY:+.2f}'),(0,f'地板 ±0.000（{FL:.2f}）'),(EV,f'檐口 {EV:+.2f}'),(RD,f'屋脊 {RD:+.2f}'),(ch,f'烟囱顶 {ch:+.2f}')):
        if h_==GY and abs(GY)<.02:continue
        v.lev(xr,h_ if h_!=0 or abs(GY)>.25 else .06,tx)
    for g in E['山墙窗']:
        if f=='S':v.note(g['中'],g['底']+g['高']/2,50,16,f"{g.get('形','方')}窗 {g['宽']*1000:.0f}，底 {g['底']*1000:.0f}")
    if f=='S':
        if E.get('门罩'):g=E['门罩'];c=DOOR[0][1]['中'];v.note(c-g['宽']/2+.1,g['高']+.35,-8,34,f"门罩 宽 {g['宽']*1000:.0f}，伸出 {g['伸出']*1000:.0f}，\n墙上高 {g['高']*1000:.0f}，{g['说明']}",ha='right')
        L=E['门灯'] if E.get('门灯') else None
        if L:v.note(L['中'],L['高'],12,26,f"门灯 高 {L['高']*1000:.0f}")
    s.table(340,262,['部位','材质色号'],MT,[30,32],5.4,6.8)
# ---- A-06 屋顶 ----
s=S('A-06','屋顶平面 1:75','从模型正上方拍。正面在下面。');v=V(s,120-UC*13.33,80,75);v.img('屋顶平面',UC,DE/2);s.head(14,283,'屋顶平面')
v.dim((-HW-EO,-GO),(HW+EO,-GO),v.p(0,-GO)[1]-8);v.dim((-HW-EO,-GO),(-HW-EO,DE+GO),v.p(U0-EO,0)[0]-8,'v')
k=(RD-EV)/HW;R_=[['主屋顶',RF['形']+'，'+RF['脊']],['檐口、屋脊',f'{EV*1000:.0f}、{RD*1000:.0f}（离地板）'],['坡度',f'{math.degrees(math.atan(k)):.1f} 度'],['两边出檐',f'{EO*1000:.0f}'],['山墙出檐',f'{GO*1000:.0f}' if RF['形']=='两面坡' else '四面都是 420']]
if RF.get('屋脊两头缩进'):R_.append(['屋脊两头缩进',f"{RF['屋脊两头缩进']*1000:.0f}"])
for i,b in enumerate(BR):R_.append([f'旁边的块 {i+1}',f"{(b['范围'][2]-b['范围'][0])*1000:.0f} × {(b['范围'][3]-b['范围'][1])*1000:.0f}，檐口 {b['檐口']*1000:.0f}，屋脊高出 {b['升高']*1000:.0f}"])
if BR:R_.append(['两个屋顶相接','天沟里铺铅皮，瓦沿着沟斜切'])
R_+=[['瓦',RF['瓦']+'，宽 190，露出 205，一行一行错半片'],['脊瓦','半圆，露出约 340，半径约 100'],['封檐板','厚 28，高 200，上面一条灰泥压住瓦边'],['水槽、落水管','半圆 112 宽；直径 84']]
q=E['烟囱'][0];R_.append(['烟囱',f"{q['宽']*1000:.0f} × {q['深']*1000:.0f}，中心 u {q['u']} v {q['v']}，顶 {q['顶']*1000:.0f}，陶管 {q['陶管']} 根"])
s.head(225,283,'屋顶的数');s.table(225,279,['项目','数'],R_,[36,136],6.4,7)
for nm,cx,ca,cb,tx in(('细_檐角',268,HW-.3,3.05,'檐角（正面右边）1:20'),('细_脊头',362,(0 if RF['形']=='两面坡' else HW-RF.get('屋脊两头缩进',0)+.1),RD-.35,'屋脊头 1:20')):q=V(s,cx-ca*50,92-cb*50,20);q.img(nm,ca,cb);s.t(cx,48,tx,7.2,ha='center')
# ---- A-08 剖面 ----
import slicer
GF='山墙' in RF['脊'];sd=[q for _,q in WIN if q['面'] in 'WE' and not q.get('块')]
at=(sd[0]['中'] if sd else DE/2) if GF else DOOR[0][1]['中'];L0,L1=(-HW,HW) if GF else (0,DE)
s=S('A-08','剖面 1:50','外轮廓是把成品模型切开得到的真线；填色的墙、隔墙、楼板照设计数字画。家具另见室内图。');s.head(14,283,'剖面',f"{'从街上往里看，切在 v' if GF else '从右边看，切在 u'} = {at:.2f} 米，{'穿过旁边的窗' if GF and sd else '穿过前门' if not GF else '屋子正中'}")
v=V(s,160-(L0+L1)/2*20,92,50);op=[]
for n,q in WIN+DOOR:
    if q['面'] in('WE' if GF else 'SN') and not q.get('块') and abs(q['中']-at)<W_(q)/2:op.append((n,q))
for side,(a_,b_) in enumerate(((L0,L0+.4),(L1-.4,L1))):
    f=('WE' if GF else 'SN')[side];y_=YB
    for n,q in sorted([z for z in op if z[1]['面']==f],key=lambda z:z[1].get('底',0)):
        bt=q.get('底',0) if n[0]=='C' else 0;h_=q.get('洞高') or q['高'];v.poly([(a_,y_),(b_,y_),(b_,bt),(a_,bt)],fc='#c9c1ae',ec=INK,lw=.5,zorder=3);y_=bt+h_;xx=v.p(b_ if side==0 else a_,0)[0]+(5 if side==0 else -3);v.dim((b_ if side==0 else a_,bt),(b_ if side==0 else a_,y_),xx,'v');v.tag((a_+b_)/2,bt+h_/2,n,c=BLUE if n[0]=='C' else RED,r=3.2,z=5.8)
    v.poly([(a_,y_),(b_,y_),(b_,EV),(a_,EV)],fc='#c9c1ae',ec=INK,lw=.5,zorder=3)
v.poly([(L0+.4,-.2),(L1-.4,-.2),(L1-.4,0),(L0+.4,0)],fc='#d8c6a2',ec=INK,lw=.5,zorder=3);v.poly([(L0+.4,2.98),(L1-.4,2.98),(L1-.4,EV),(L0+.4,EV)],fc='#d8c6a2',ec=INK,lw=.5,zorder=3)
cu=[L0,L0+.4];BX_=[]
for i_,(a,b,c,d) in enumerate(BL):
    if not ((b<=at<=d) if GF else (a<=at<=c)):continue
    p0,p1=(a,c) if GF else (b,d);ev=BR[i_]['檐口'] if i_<len(BR) else EV;o0,o1=(p0,p0+.4) if p0<L0 else (p1-.4,p1);i0,i1=(p0+.4,L0) if p0<L0 else (L1,p1-.4);BX_+=[p0,p1];bw=[q for n,q in WIN if q.get('块')==i_+1 and abs(q['中']-at)<W_(q)/2 and q['面']==(('W' if p0<L0 else 'E') if GF else ('S' if p0<L0 else 'N'))]
    for y0_,y1_ in ([(YB,bw[0]['底']),(bw[0]['底']+bw[0]['高'],ev)] if bw else [(YB,ev)]):v.poly([(o0,y0_),(o1,y0_),(o1,y1_),(o0,y1_)],fc='#c9c1ae',ec=INK,lw=.5,zorder=3)
    for y0_,y1_ in((-.2,0),(2.98,ev)):
        if y1_>y0_:v.poly([(i0,y0_),(i1,y0_),(i1,y1_),(i0,y1_)],fc='#d8c6a2',ec=INK,lw=.5,zorder=3)
for a,b,c,d in F['隔墙']:
    lo_w,hi_w,p0,p1=(b,d,a,c) if GF else (a,c,b,d)
    if lo_w<=at<=hi_w and p1-p0<.3:
        dr=[q for q in F['内门'] if q['向']==('v' if GF else 'u') and abs(q['在']-(p0+p1)/2)<.12 and abs(q['中']-at)<q['宽']/2];v.poly([(p0,2.1 if dr else 0),(p1,2.1 if dr else 0),(p1,2.98),(p0,2.98)],fc='#bdb8ab',ec=INK,lw=.5,zorder=3);cu+=[p0,p1]
cu=sorted(cu+[L1-.4,L1]+[e_ for a_ in range(0,len(BX_),2) for e_ in((BX_[a_],BX_[a_]+.4) if BX_[a_]<L0 else (BX_[a_+1]-.4,BX_[a_+1]))]);M_=['house_body','house_roof']+[k for k in('front_steps','door_step','back_step') if k in BB];bbx=json.load(open(X+'放哪里.json'))
for k in M_:
    off=next((p for _,(n_,p,_r) in bbx.items() if n_==k),[0,0,0]);col='#8a4b3c' if k=='house_roof' else INK
    for (a,ya),(b,yb) in slicer.cut(f'{X}{k}.glb',2 if GF else 0,-at if GF else at,off):
        a,b=(a,b) if GF else (-a,-b);v.line([(a,ya),(b,yb)],lw=.45,c=col,z=6)
v.chain(cu,v.p(0,YB)[1]-9,oth=YB);v.dim((L0,YB),(L1,YB),v.p(0,YB)[1]-17);xr=v.p(max([L1]+BX_)+EO+.4,0)[0]+4
for h_,tx in((0,f'一楼地板 ±0.000（{FL:.2f}）'),(2.98,'天花 +2.98'),(EV+.14,f'檐口 {EV:+.2f}'),(RD,f'屋脊 {RD:+.2f}')):v.lev(xr,h_,tx)
if abs(GY)>.02:v.lev(xr,GY-(.1 if GY>-.25 else 0),f'院子 {GY:+.2f}')
rs=[((a+c)/2 if GF else (b+d)/2,r['名']) for r in F['房间'] for a,b,c,d in [r['范围']] if ((b<=at<=d) if GF else (a<=at<=c))]
for c_,n_ in rs:x_,y_=v.p(c_,1.35);s.t(x_,y_,n_,7.5,ha='center')
x_,y_=v.p((L0+L1)/2,EV+.5);s.t(x_,y_,'阁楼（不进人）',7,c=GR,ha='center')
# ---- A-07 门窗表 ----
s=S('A-07','门窗表和细部','宽、高是墙洞净尺寸。中：前后墙量 u，左右墙量 v。');s.head(14,283,'窗')
def panes(q):return ('小窗，一格十字' if q['宽']<.7 else q['式'] or ('并排两扇，中间一根石柱' if q.get('并') else '两扇对开，十字格'))
y=s.table(14,279,['号','墙','中','宽','高','窗台高','样子','窗板','房间'],[[n,fn[q['面']]+('（旁块）' if q.get('块') else ''),f"{q['中']:.2f}",round(q['宽']*1000),round(q['高']*1000),round(q['底']*1000),panes(q),q.get('窗板') and f"一对 {q['窗板']}" or ('百叶，见 A-02' if q['面']=='S' and CFG_SH else '没有'),q.get('间') or '店面'] for n,q in WIN],[11,26,15,15,15,17,48,30,32],5.8,6.8)
s.head(14,y-8,'外门');y=s.table(14,y-12,['号','墙','中','洞宽','洞高','门扇高','开法'],[[n,fn[q['面']],f"{q['中']:.2f}",round(q['洞宽']*1000),2500,2180,('上下两截，各自能开；平时上截开、下截关，下截高 1050' if q['两截'] else '整扇，往里开 90 度')+'；上面一条亮窗'] for n,q in DOOR],[11,26,15,15,15,17,110],5.8,6.8)
s.t(14,y-7,'窗板 = 两扇，合起来正好盖住窗洞，高 = 窗洞高 + 12；现在开着贴墙，不会盖到玻璃，也不会高过窗。\n窗框离墙外皮 100，玻璃离外皮 134；石头窗边只做到离外皮 168，再往里归室内模型。\n门扇原点在合页那边的地上，绕竖轴转；最高的人物 1960，走得过 2180 的门。',7,va='top')
wn_,w=[q for q in WIN if q[1]['面']=='S'][0];d=DOOR[0][1];cb=w['底']+w['高']/2;z_=20 if w['宽']<1.9 else 25 if w['宽']<2.4 else 35
q=V(s,80-w['中']*1000/z_,80-cb*1000/z_,z_);q.img('细_窗',w['中'],cb);q.dim((w['中']-w['宽']/2,w['底']),(w['中']+w['宽']/2,w['底']),80-(w['高']/2+.24)*1000/z_);s.t(80,27,f'{wn_}　1:{z_:g}',7,ha='center',bg='white')
q=V(s,222-d['中']*40,110-1.5*40,25);q.img('细_门',d['中'],1.5);s.t(222,34,'M1　1:25',7,ha='center',bg='white');q.dim((d['中']+.55,0),(d['中']+.55,2.5),q.p(d['中']+1.3,0)[0],'v')
for i,kk in enumerate([k for k in BB if k.startswith('door_M1')]):
    lo,hi=BB[kk]
    for j,dd in enumerate('EW' if kk.endswith('up') else 'SN'):q=V(s,305+j*54,(76 if kk.endswith('down') or kk=='door_M1' else 130),25);q.img(f'物_{kk}_{dd}',0,0);s.t(305+j*54,28.5,['外面','里面'][j],6.6,ha='center')
# ---- Y 物件 ----
CE=[q for q in ['door_lamp'] if q in BB]+IT
for pg in range(0,len(CE),6):
    s=S(f'Y-0{pg//6+1}','屋外物件','每件一个 glb，原点在落地的中心。位置见 A-01。单位毫米。')
    for i,k in enumerate(CE[pg:pg+6]):
        x0=12+(i%3)*133;y0=154 if i<3 else 27;lo,hi=BB[k];sz=[b-a for a,b in zip(lo,hi)];vs='SE' if k=='door_lamp' else 'ET' if k=='shop_sign' else 'ST' if max(sz[0],sz[2])<2.6*sz[1] else 'ST'
        s.a.add_patch(RC((x0,y0),129,125,fc='none',ec='#cfcabc',lw=.5));s.t(x0+3,y0+118,f"{IN.get(k,'Y0')} {CN.get(k,'门灯')}",9,w='bold')
        dd=[(sz[0],sz[1]) if vs[0]=='S' else (sz[2],sz[1]),(sz[0],sz[2]) if vs[1]=='T' else (sz[2],sz[1])];need=max((sum(q[0] for q in dd)*1.08+.0)*1000/98,max(q[1] for q in dd)*1.08*1000/78);sc=next(q for q in(2.5,5,6,8,10,12.5,15,20,25,30,40,50,75,100) if q>=need);s.t(x0+126,y0+118,f'1:{sc:g}',7,c=GR,ha='right');cx=x0+6
        for vd,(dw,dh) in zip(vs,dd):
            q=SH[f'物_{k}_{vd}'];w1,h1=q['w']*1000/sc,q['h']*1000/sc;v=V(s,cx+w1/2,y0+30+h1/2,sc);v.img(f'物_{k}_{vd}',0,0);v.dim((-dw/2,-dh/2),(dw/2,-dh/2),y0+26,z=6);v.dim((dw/2,-dh/2),(dw/2,dh/2),cx+w1+3,'v',z=6);cx+=w1+12
        cc=CO.get(k,{});tx='　'.join(f"{'水' if k=='rain_barrel' and m=='mq_stone' else MN.get(m,m)} {c['平均']}" for m,c in cc.items() if m!='mq_glass') if (MN:={'mq_wood':'木','mq_metal':'铁','mq_stone':'石','mq_paint':'漆','mq_plaster':'泥','mq_plain':'素','mq_cloth':'布','mq_leaf':'叶','mq_tile':'瓦'}) else ''
        s.t(x0+3,y0+19,tx,6.4,c=INK,va='top');s.t(x0+3,y0+13,NT.get(k,''),6.4,va='top');s.t(x0+126,y0+3,k+'.glb',6.2,c=RED,ha='right')
# ---- C-01 色号 ----
NM={'house_body':'房子','house_roof':'屋顶','door_M1':'前门','door_M1_down':'前门下截','door_M1_up':'前门上截','door_M2':'后门','door_lamp':'门灯','window_rooms':'窗后的假房间',**CN}
MM={'mq_plaster':'灰泥','mq_joint':'石缝','mq_stone':'田里捡的石头','mq_metal':'铁件、铅皮、水槽','mq_wood':'木','mq_paint':'白漆木窗框','mq_tile':'红陶瓦','mq_plain':'素色','mq_cloth':'布','mq_leaf':'叶子、麦秆'}
RO=dict(mq_plaster=.92,mq_stone=.88,mq_metal=.50,mq_wood=.72,mq_paint=.65,mq_tile=.80,mq_plain=.92,mq_cloth=.90,mq_leaf=.60);CR=[]
for k,ms in CO.items():
    for m,c in ms.items():
        if m=='mq_glass':continue
        if k in DC and m in('mq_wood','mq_paint','mq_boards'):
            if not any(r_[0]==NM.get(k,k) and r_[1]=='门板外面' for r_ in CR):CR+=[[NM.get(k,k),'门板'+n_,'—',c_,'—',.72,'不发光'] for n_,c_ in zip(('外面','里面'),DC[k])]
            continue
        lamp=k=='door_lamp' and m=='mq_paint';CR.append([NM.get(k,k),'灯泡' if lamp else '门窗边灰泥' if (k,m)==('house_body','mq_plaster') and STONE else '灰泥压边' if (k,m)==('house_roof','mq_plaster') else '合页、把手' if k.startswith('door_M') and m=='mq_metal' else '漆' if m=='mq_paint' and k!='house_body' else '水' if (k,m)==('rain_barrel','mq_stone') else MM.get(m,m),c['最浅'],c['平均'],c['最深'],.30 if lamp else RO.get(m,.8),'夜里发光' if lamp else '不发光'])
CR.append(['玻璃','玻璃','#d4ebf7','#a9c8dc','#87b8e6',.05,'不发光，透明'])
s=S('C-01','色号和核对数目','色号是材质自己的颜色（sRGB），没有光、没有影子，不是从图上吸的。灰泥本色偏白，暖色太阳照上去才是奶油色，不要自己调黄。');s.head(14,283,'色号');hd=['部位','材料','最浅','主要','最深','粗糙度','发光']
s.table(14,279,hd,CR,[34,32,20,20,20,14,22],min(5.5,245/(len(CR)+1)),6.2)
with open(OUT+'/色号.csv','w',newline='',encoding='utf-8-sig') as f:w_=csv.writer(f);w_.writerow(hd);w_.writerows(CR)
fc={f:sum(1 for _,q in WIN if q['面']==f) for f in'SWEN'}
CN_=[['外墙上的窗',len(WIN),'　'.join(f'{fn[f]} {n}' for f,n in fc.items() if n)],['窗板',sum(2 for _,q in WIN if q.get('窗板')),'扇'],['外门',len(DOOR),'　'.join(f"{n} {fn[q['面']]}{'（上下两截）' if q['两截'] else ''}" for n,q in DOOR)],['山墙'+(E['山墙窗'][0].get('形','方') if E['山墙窗'] else '圆')+'窗',len(E['山墙窗']),''],['烟囱',len(E['烟囱']),''],['旁边的块',len(BL),''],['门灯',1,''],['门罩',1 if E.get('门罩') else 0,'']]+[[CN.get(k,k),1,k+'.glb'] for k in IT]
s.head(196,283,'核对数目');y=s.table(196,279,['东西','几个','说明'],[[a,str(b),c] for a,b,c in CN_ if b],[44,12,56],5.6,6.8)
s.t(196,y-6,'导入以后照这张数一遍，少一样就停下来说，不要自己补画。\n光和不要改的地方，看这一包的 说明.md。',7,va='top');y-=20
INF=json.load(open(X+'info0.json'));y=y if y-4-6*len(PL)>24 else 283;XF=196 if y!=283 else 312;s.head(XF,y,'文件和三角面');s.table(XF,y-4,['文件','三角面','位置 X Y Z','转'],[[k+'.glb',str(INF[n]['三角']),' '.join(f'{e:.2f}' for e in p),f'{r:.0f}'] for k,(n,p,r) in PL.items()],[54,24,54,14] if XF==196 else [32,15,38,9],5.2,6.4)
pages.sort(key=lambda s_:('AYC'.index(s_.no[0]),s_.no))
with PdfPages(f'{OUT}/{HID}_图纸.pdf') as pdf:
    for s in pages:s.f.savefig(f'{OUT}/{s.no}_{s.ti.split("（")[0].split(" 1:")[0]}.png',dpi=200);pdf.savefig(s.f,dpi=150);plt.close(s.f)
print([s.no+' '+s.ti for s in pages])
