# 有标注的图纸：R2 厨房 平面、四面墙、三张放大。A3 横，房间图 1:25
import sys,json,csv
import os;os.environ["ROOM"]="R2"
from room import *
from prev import setup
from PIL import Image,ImageDraw,ImageFont
OUT='/室内/k/give/图纸';os.makedirs(OUT,exist_ok=True)
build();bpy.context.view_layer.update()
lin1=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srg=lambda a:np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
TM={}
def tmean(k):
    if k not in TM:
        t=MT[k][0] if k in MT else k[2:] if k.startswith('图_') else None;TM[k]=lin1(np.asarray(Image.open(f'tex/{t}.png').convert('RGB')).reshape(-1,3)/255).mean(0) if t else lin1(np.array(hx({'flame':'#ff963a','glass':'#f7fcfa','glow':'#ff9a3c','bulb':'#ffe0a8'}[k])))
    return TM[k]
def colors(me):
    n=len(me.loops);c=np.empty(n*4,'f4');me.color_attributes['Col'].data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];r=[];T={}
    for p in me.polygons:
        q=T.setdefault(p.material_index,[0,np.zeros(3)]);q[0]+=p.area;q[1]+=c[p.loop_start:p.loop_start+p.loop_total].mean(0)*p.area
    for i,(a,s) in sorted(T.items(),key=lambda z:-z[1][0]):
        k=me.materials[i].name;v=srg(np.clip(tmean(k.replace('纱_',''))*(s/max(a,1e-9)),0,1));r.append((k,'#%02x%02x%02x'%tuple(int(round(x*255)) for x in v)))
    return r
SH=('墙_','地_','顶_','踢脚','护墙板','玻璃','瓷砖','靠墙木条','门框','窗_','窗台','烟罩','梁_','动_门');RW=[];cnt=0
CC={k:colors(me) for k,me in IT.items()}
for key,o in PL:
    V=np.array([list(o.matrix_world@Vector(b)) for b in o.bound_box]);lo,hi=V.min(0),V.max(0);d=np.array([v for v in o.bound_box]);sz=(d.max(0)-d.min(0))*np.array(o.scale);e=o.matrix_world.to_euler();sh=key.startswith(SH);cnt+=1;RW.append(dict(no=f'R2-{cnt:03d}',key=key,o=o,lo=lo,hi=hi,sz=sz,p=o.matrix_world.to_translation(),e=[math.degrees(x) for x in e],shell=sh,col=CC[key]))
with open(f'{OUT}/R2_厨房_逐件清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['编号','东西','模型文件','宽mm','深mm','高mm','u mm','v mm','离地 mm','绕u 度','绕v 度','绕竖轴 度','会动','本色 sRGB（材质 色号，面积大的在前）','画在哪张图'])
    for r in RW:r['row']=w
def F(s,b=0):return ImageFont.truetype(FP,s)
import subprocess
FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1.0
l=bpy.data.lights.new('s','SUN');l.energy=1.3;l.angle=.3;lo_=bpy.data.objects.new('s',l);COL.objects.link(lo_)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);COL.objects.link(co);c.type='ORTHO';S.camera=co;S.render.film_transparent=True
def shot(name,cen,d,up,w,h,ppm,hide,depth):      # cen=剪开的面的中心，d=看的方向
    W,Hh=int(w*ppm),int(h*ppm);setup(W,Hh,14);d=Vector(d);co.location=Vector(cen)-d*1.;c.clip_start=1.;c.clip_end=1+depth;z=-d;y=Vector(up);x=y.cross(z);co.matrix_world=Matrix.Translation(co.location)@Matrix((x,y,z)).transposed().to_4x4();c.ortho_scale=max(w,h);lo_.rotation_euler=(d+x*.35-y*.45).to_track_quat('-Z','Y').to_euler()
    for r in RW:r['o'].hide_render=bool(hide(r))
    S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/室内/k/out/_o.png';bpy.ops.render.render(write_still=True);im=Image.open('/室内/k/out/_o.png').convert('RGBA');bgc=Image.new('RGBA',im.size,(255,255,255,255));bgc.alpha_composite(im)
    return bgc.convert('RGB'),(lambda P:((Vector(P)-Vector(cen)).dot(x)*ppm+W/2,Hh/2-(Vector(P)-Vector(cen)).dot(y)*ppm))
PW,PH=3307,2339;INK='#3a3550';RED='#b5402f'
def page(title,sub,im,pj,items,dims,scale_txt,fn,ppm,axis,circ=None):
    pg=Image.new('RGB',(PW,PH),'#fffdf7');d=ImageDraw.Draw(pg);d.rectangle([40,40,PW-40,PH-40],outline=INK,width=4);d.text((80,62),title,font=F(56),fill=INK);d.text((80,138),sub,font=F(30),fill='#6a6480')
    ox,oy=330,(PH-im.size[1])//2+60
    if im.size[1]>1900:oy=250
    pg.paste(im,(ox,oy));d.rectangle([ox,oy,ox+im.size[0],oy+im.size[1]],outline=INK,width=3)
    Pp=lambda P:(lambda q:(q[0]+ox,q[1]+oy))(pj(P));J=[]
    for r in items:x,y=Pp((r['lo']+r['hi'])/2);J.append([x,y,r])
    J.sort(key=lambda q:q[0]);h=len(J)//2;Lf,Rt=sorted(J[:h],key=lambda q:q[1]),sorted(J[h:],key=lambda q:q[1])
    for side,G in((0,Lf),(1,Rt)):
        n=len(G);
        if not n:continue
        st=min(74,(im.size[1]+60)/n);ys=[q[1] for q in G]
        for _ in range(400):
            for i in range(n-1):
                if ys[i+1]-ys[i]<st:m=(ys[i]+ys[i+1])/2;ys[i],ys[i+1]=m-st/2,m+st/2
            ys[0]=max(ys[0],oy-20);ys[-1]=min(ys[-1],oy+im.size[1]+20)
        for q,y in zip(G,ys):
            lx=ox-95 if side==0 else ox+im.size[0]+95;t=q[2]['no'][3:];d.line([(lx+(48 if side==0 else -48),y),(lx+(75 if side==0 else -75),y),(q[0],q[1])],fill=RED,width=2);d.ellipse([q[0]-6,q[1]-6,q[0]+6,q[1]+6],fill=RED,outline='white',width=2);d.rounded_rectangle([lx-48,y-25,lx+48,y+25],12,fill='white',outline=RED,width=3);d.text((lx,y),t,font=F(32),fill=RED,anchor='mm')
    def dim(a,b,off,txt):
        (x0,y0),(x1,y1)=Pp(a),Pp(b)
        if abs(x1-x0)>abs(y1-y0):
            x0,x1=sorted((x0,x1));y=oy+im.size[1]+off if off>0 else oy+off
            d.line([(x0,y),(x1,y)],fill=INK,width=2)
            for x in(x0,x1):d.line([(x-9,y+9),(x+9,y-9)],fill=INK,width=3);d.line([(x,y-22),(x,y+22)],fill=INK,width=1)
            d.text(((x0+x1)/2,y-5),txt,font=F(28),fill=INK,anchor='mb')
        else:
            y0,y1=sorted((y0,y1));x=ox-off-150;d.line([(x,y0),(x,y1)],fill=INK,width=2)
            for y in(y0,y1):d.line([(x-9,y+9),(x+9,y-9)],fill=INK,width=3);d.line([(x-22,y),(x+22,y)],fill=INK,width=1)
            g=Image.new('RGBA',(300,44),(0,0,0,0));ImageDraw.Draw(g).text((150,40),txt,font=F(28),fill=INK,anchor='mb');g=g.rotate(90,expand=True);pg.paste(g,(int(x-46),int((y0+y1)/2-150)),g)
    for q in dims:dim(*q)
    if circ:
        (u_,v_,R_)=circ;P_=[Pp((u_+R_*cos(a),v_+R_*sin(a),0)) for a in np.linspace(0,2*pi,73)]
        for a in range(0,72,2):d.line([P_[a],P_[a+1]],fill='#2f8f5b',width=5)
        d.text(Pp((u_,v_,0)),'1500',font=F(30),fill='#2f8f5b',anchor='mm')
    d.text((ox,PH-100),axis+'　尺寸单位：毫米　'+scale_txt,font=F(28),fill='#6a6480');y=oy+im.size[1]+(200 if im.size[1]<1500 else 40)
    # 表
    tx=ox+im.size[0]+230;n=len(items);rh=min(56,(PH-330)//(n+1));fs=min(25,int(rh*.52));X=[0,80,400,620,900,1080];k=(PW-90-tx)/1330;X=[int(v*k) for v in X];fs=int(fs*min(1,k*1.05))
    for x,t in zip(X,('编号','东西 / 模型','宽×深×高','位置 u, v, 离地','转 竖轴(u,v)','主要色号 sRGB')):d.text((tx+x,200),t,font=F(fs),fill=INK)
    d.line([(tx,200+rh*.72),(PW-80,200+rh*.72)],fill=INK,width=2)
    for i,r in enumerate(items):
        y=200+rh*(i+1);e=r['e'];ax='' if abs(e[0])<.5 and abs(e[1])<.5 else f' ({e[0]:.0f},{e[1]:.0f})'
        for x,t in zip(X,(r['no'][3:],r['key'][:17],'×'.join(str(int(round(v*1000))) for v in r['sz']),', '.join(str(int(round(v*1000))) for v in r['p']),f'{round(e[2])%360}°{ax}')):d.text((tx+x,y),t,font=F(fs),fill=RED if x==0 else INK)
        for j,(m,cx) in enumerate(r['col'][:2]):x=tx+X[5]+j*int(125*k);d.rectangle([x,y+4,x+20,y+4+fs*.9],fill=cx,outline='#888888');d.text((x+24,y+2),cx,font=F(max(12,int(fs*.72))),fill=INK)
    pg.save(f'{OUT}/{fn}.png');
    for r in items:r.setdefault('on',[]).append(fn)
mm=lambda a:str(int(round(a*1000)))
SEL=sys.argv[1].split(',') if len(sys.argv)>1 else None
def go(n):return SEL is None or n in SEL
NS=[r for r in RW if not r['shell']]
inb=lambda r,a,b:all(r['lo'][i]>=a[i]-1e-3 and r['hi'][i]<=b[i]+1e-3 for i in range(3))
Cx,Cy=(X0+X1)/2,(Y0+Y1)/2;ppm=315*1.0
big=lambda r:r['p'].z<.06
CIRC=(3.52,2.79,.75)
for r in NS:
    if r['lo'][2]<1.2 and r['key'] not in('小地毯',) and not r['key'].startswith('动_'):
        q=np.clip(np.array(CIRC[:2]),r['lo'][:2],r['hi'][:2]);dd=np.hypot(*(q-np.array(CIRC[:2])))
        if dd<.75:print('圆里有',r['no'],r['key'],round(dd,2))
if go('平面'):
    im,pj=shot('p',(Cx,Cy,1.36),(0,0,-1),(0,1,0),3.7,3.86,ppm,lambda r:r['key'].startswith(('顶_','梁_','动_搪','动_蒜','动_洋葱','动_香','烟管')),3)
    dims=[((X0,Y0,0),(X1,Y0,0),110,mm(X1-X0)),((WX0,Y0,0),(WX1,Y0,0),60,'C2 '+mm(WX1-WX0)),((X0,Y0,0),(WX0,Y0,0),60,mm(WX0-X0)),((WX1,Y0,0),(X1,Y0,0),60,mm(X1-WX1)),((X0,Y0,0),(X0,Y1,0),100,mm(Y1-Y0)),((X0,D0,0),(X0,D1,0),40,'M4 '+mm(D1-D0)),((X0,Y0,0),(X0,D0,0),40,mm(D0-Y0))]
    page('11082 · R2 厨房 · 平面图','从上往下看，剪在离地 1.36 米。下面是前墙（街），左边是客厅。门 M4 的门轴在 v 2759 那边，往厨房开。绿线是轮椅转身要的 1500 圆',im,pj,[r for r in NS if big(r)],dims,'比例 1:25','R2_1_平面',ppm,'u 往右，v 往上',CIRC)
W4=dict(前=((Cx,1.13,H/2),(0,-1,0),3.4,lambda r:r['key'].startswith(('灶台','锅','铜水壶','烟管','小地毯','动_毛巾_check','狗碗','爪印','饭桌','桌巾','长凳','椅子','面包','花瓶','烟罩','靠枕','坐垫','罐_麦_0.15','罐_豆_0.17','杯_绿')) and r['hi'][1]>1.02,lambda r:r['hi'][1]<=1.14 and not(r['hi'][0]>4.28 and r['hi'][2]>1.3 and r['lo'][1]>.85),'从屋里看前墙（街那边）。u 往左变大'),
 右=((3.70,Cy,H/2),(1,0,0),3.56,lambda r:r['key'].startswith(('小地毯',)),lambda r:r['lo'][0]>=4.0 and r['lo'][1]>.9 ,'从屋里看右墙（烟囱那边）。v 往左变大'),
 后=((Cx,3.0,H/2),(0,1,0),3.4,lambda r:r['lo'][0]>4.2 and not r['shell'] and r['hi'][1]<3.9 and not r['key'].startswith(('藤篮_0.36','洋葱')),lambda r:r['lo'][1]>=3.0 and not(r['lo'][0]>4.3 and r['key'] and r['hi'][1]<3.9 and not r['key'].startswith(('藤篮','洋葱'))),'从屋里看后墙。u 往右变大。碗柜站在右边，这里没有画'),
 左=((2.78,Cy,H/2),(-1,0,0),3.56,lambda r:r['key'].startswith(('椅子',)),lambda r:r['hi'][0]<=2.80 and r['hi'][1]<3.8 and r['lo'][1]>1.0,'从屋里看左墙（客厅那边）。v 往右变大'))
DT=dict(前=[((X0,Y0,0),(X1,Y0,0),110,mm(X1-X0)),((WX0,Y0,0),(WX1,Y0,0),60,'C2 '+mm(WX1-WX0)),((X0,Y0,0),(X0,Y0,H),100,mm(H)),((X0,Y0,0),(X0,Y0,WZ0),40,mm(WZ0)),((X0,Y0,WZ0),(X0,Y0,WZ1),40,'C2 '+mm(WZ1-WZ0))],右=[((X1,Y0,0),(X1,Y1,0),110,mm(Y1-Y0)),((X1,.99,0),(X1,1.77,0),60,'灶台 780'),((X1,Y0,0),(X1,Y0,H),100,mm(H)),((X1,Y0,0),(X1,Y0,.868),40,'868'),((X1,Y0,.868),(X1,Y0,1.72),40,'852')],后=[((X0,Y1,0),(X1,Y1,0),110,mm(X1-X0)),((X0,Y1,0),(X0,Y1,H),100,mm(H)),((X0,Y1,0),(X0,Y1,1.5),40,'搁板 1500')],左=[((X0,Y0,0),(X0,Y1,0),110,mm(Y1-Y0)),((X0,D0,0),(X0,D1,0),60,'M4 '+mm(D1-D0)),((X0,Y0,0),(X0,Y0,H),100,mm(H)),((X0,Y0,0),(X0,Y0,1.022),40,'护墙板 1022'),((X0,Y0,1.022),(X0,Y0,DH),40,'到门顶 '+mm(DH-1.022))])
UNIT=lambda r:r['key'] in('水槽柜','灶台','碗柜','饭桌')
def small(r):      # 放在台面、架子、桌上的，归放大图
    x,y,z=(r['lo']+r['hi'])/2
    return (y<1.0 and .88<r['lo'][2]<.945 and x>2.5) or (x>4.3 and 2.55<y<3.85 and r['lo'][2]>.85) or (1.9<x<2.75 and 1.05<y<2.55 and r['lo'][2]>.55 and r['hi'][2]<1.5) or (x>4.3 and .95<y<1.8 and .84<r['lo'][2]<1.0)
for i,(n,(cen,dd,w,hide,pick,sub)) in enumerate(W4.items()):
    if not go(n):continue
    im,pj=shot(n,cen,dd,(0,0,1),w,H,ppm,lambda r:hide(r) or r['key'].startswith('顶_') or (r['key'].startswith('墙_') and n+'墙' not in r['key']),4);page(f'11082 · R2 厨房 · {n}墙',sub,im,pj,[r for r in NS if pick(r) and not small(r)],DT[n],'比例 1:25',f'R2_{i+2}_{n}墙',ppm,'高从一楼地板量')
Z=dict(台面=((3.78,.72,1.45),(0,0,-1),(0,1,0),2.42,1.05,lambda r:r['lo'][2]>1.2 or r['key'].startswith(('动_窗帘','墙_右','墙_后','墙_左')),lambda r:small(r) and r['lo'][1]<1.0 and r['lo'][0]>2.5 and not r['lo'][0]>4.6 or r['key'] in('罗勒','细香葱','迷迭香','水龙头') and r['lo'][1]<.9 or (small(r) and r['lo'][0]>4.3 and r['hi'][1]<1.85),'水槽、台面、灶台，从上往下看'),
 饭桌=((2.33,1.80,1.4),(0,0,-1),(0,1,0),1.0,1.6,lambda r:r['lo'][2]>1.3 or r['key'].startswith('梁_'),lambda r:small(r) and r['hi'][0]<2.8 and r['lo'][1]>1.0,'饭桌，从上往下看。前墙在下面'),
 碗柜=((4.30,3.20,1.05),(1,0,0),(0,0,1),1.4,2.15,lambda r:r['key'].startswith(('顶_','墙_厨房左','墙_厨房前','墙_厨房后')),lambda r:small(r) and r['lo'][1]>2.5 and r['lo'][0]>4.3,'碗柜，从正面看。v 往左变大'))
for i,(n,(cen,dd,up,w,h,hide,pick,sub)) in enumerate(Z.items()):
    if not go(n):continue
    q=min(1500/w,1900/h);im,pj=shot(n,cen,dd,up,w,h,q,hide,3);page(f'11082 · R2 厨房 · 放大：{n}',sub,im,pj,[r for r in NS if pick(r)],[],f'比例约 1:{7874/q:.0f}',f'R2_{i+6}_放大_{n}',q,'')
if SEL is None:
    with open(f'{OUT}/R2_厨房_逐件清单.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['编号','东西','模型文件','宽mm','深mm','高mm','u mm','v mm','离地 mm','绕u 度','绕v 度','绕竖轴 度','大小倍数','会动','本色 sRGB（材质 色号，面积大的在前）','画在哪张图'])
        for r in RW:w.writerow([r['no'],r['key'].split('_')[1] if r['key'].startswith('动_') else r['key'].split('_')[0],f"模型/{r['key']}.gltf",*[int(round(v*1000)) for v in r['sz']],*[round(v*1000) for v in r['p']],*[round(v,1) for v in r['e']],'×'.join(f'{v:.2f}' for v in r['o'].scale),'是' if r['key'].startswith('动_') else '','；'.join(f'{a} {b}' for a,b in r['col']),'墙地顶' if r['shell'] else '、'.join(r.get('on',['!!']))])
    print('没有画到的：',[r['no']+r['key'] for r in NS if 'on' not in r])
