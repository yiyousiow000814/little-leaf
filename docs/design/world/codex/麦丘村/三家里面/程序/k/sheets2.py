# 有标注的图纸：R2 厨房 平面、四面墙、三张放大。A3 横，房间图 1:25
import sys,json,csv
from sel import *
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
SH=('门套','门洞','门槛','墙_','地_','顶_','踢脚','护墙板','玻璃','瓷砖','靠墙木条','门框','窗_','窗台','烟罩','梁_','动_门');RW=[];cnt=0
CC={k:colors(me) for k,me in IT.items()}
for key,o in PL:
    V=np.array([list(o.matrix_world@Vector(b)) for b in o.bound_box]);lo,hi=V.min(0),V.max(0);d=np.array([v for v in o.bound_box]);sz=(d.max(0)-d.min(0))*np.array(o.scale);e=o.matrix_world.to_euler();sh=key.startswith(SH);cnt+=1;RW.append(dict(no=f'{RID}-{cnt:03d}',key=key,o=o,lo=lo,hi=hi,sz=sz,p=o.matrix_world.to_translation(),e=[math.degrees(x) for x in e],shell=sh,col=CC[key]))
with open(f'{OUT}/{RID}_{RN}_逐件清单.csv','w',newline='',encoding='utf-8-sig') as f:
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
    S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/室内/k/out/_o_'+RID+'.png';bpy.ops.render.render(write_still=True);im=Image.open('/室内/k/out/_o_'+RID+'.png').convert('RGBA');bgc=Image.new('RGBA',im.size,(255,255,255,255));bgc.alpha_composite(im)
    a_=np.array(bgc.convert('RGB'));a_[a_.max(2)<9]=(120,112,138);bgc=Image.fromarray(a_)       # 剪开的地方涂成灰紫
    return bgc,(lambda P:((Vector(P)-Vector(cen)).dot(x)*ppm+W/2,Hh/2-(Vector(P)-Vector(cen)).dot(y)*ppm))
import re
SWG={'11082':dict(M1=(-.47,.17,0,100,1.1),M2=(2.60,8.635,180,280,.9),M4=(1.505,2.759,90,2,.9),M5=(4.101,5.355,180,92,.902),M6=(.931,5.355,180,92,.902),M7=(-1.919,5.355,180,92,.902)),
'11084':dict(M1=(-.59,.08,0,100,1.1),M2=(-4.65,8.62,180,280,.9),M4=(4.625,4.651,270,182,.902),M5=(5.701,5.655,180,92,.902)),
'11051':dict(M1=(-.53,.08,0,100,1.1),M2=(-6.52,6.02,270,370,.9),M5=(2.725,4.551,270,182,.902),M6=(2.171,6.245,180,92,.902),M7=(.431,6.245,180,92,.902),M8=(-4.491,6.245,0,88,.902))}[str(globals().get('HID',11082))]   # 门轴 u v，关着、全开的角度，门宽
KD=[h[0] for s in 'SNWE' for h in holes(RID,s) if h[0] in SWG] if RID!='K1' else []      # 这间碰得到的门
nm=lambda k:re.sub(r'_[^_]*换.*$','',k).replace('动_','')      # 图上写短名字；完整的模型名在逐件清单里
PW,PH=3307,2339;INK='#3a3550';RED='#b5402f'
def page(title,sub,im,pj,items,dims,scale_txt,fn,ppm,axis,circ=None):
    pg=Image.new('RGB',(PW,PH),'#fffdf7');d=ImageDraw.Draw(pg);d.rectangle([40,40,PW-40,PH-40],outline=INK,width=4);d.text((80,62),title,font=F(56),fill=INK);d.text((80,138),sub,font=F(30),fill='#6a6480')
    ox,oy=330,(PH-im.size[1])//2+60
    if im.size[1]>1900:oy=250
    WD=im.size[0]>1500
    if WD:oy=380;ox=max(330,(PW-im.size[0])//2)
    pg.paste(im,(ox,oy));d.rectangle([ox,oy,ox+im.size[0],oy+im.size[1]],outline=INK,width=3)
    Pp=lambda P:(lambda q:(q[0]+ox,q[1]+oy))(pj(P));J=[]
    for r in items:x,y=Pp((r['lo']+r['hi'])/2);J.append([x,y,r])
    J.sort(key=lambda q:q[0]);h=len(J)//2;Lf,Rt=sorted(J[:h],key=lambda q:q[1]),sorted(J[h:],key=lambda q:q[1])
    if fn.endswith('平面'):
        for k_,(hx_,hy_,a0,a1,L_) in SWG.items():
            if k_ not in KD:continue
            P_=[Pp((hx_+L_*cos(rad(a)),hy_+L_*sin(rad(a)),0)) for a in np.linspace(a0,a1,31)]
            for a in range(0,30,2):d.line([P_[a],P_[a+1]],fill='#3c6fb0',width=4)
            d.line([Pp((hx_,hy_,0)),P_[-1]],fill='#3c6fb0',width=5);d.text((P_[15][0],P_[15][1]),k_,font=F(28),fill='#3c6fb0',anchor='mm',stroke_width=4,stroke_fill='white');
    if WD:
        J.sort(key=lambda q:q[1])
        for up,G in((1,J[:len(J)//2]),(0,J[len(J)//2:])):
            G=sorted(G,key=lambda q:q[0]);n=len(G)
            if not n:continue
            st=min(112,3080/n);xs=[q[0] for q in G]
            for _ in range(600):
                for i in range(n-1):
                    if xs[i+1]-xs[i]<st:m=(xs[i]+xs[i+1])/2;xs[i],xs[i+1]=m-st/2,m+st/2
                xs[0]=max(xs[0],120);xs[-1]=min(xs[-1],PW-120)
            for q,x in zip(G,xs):
                y=oy-75 if up else oy+im.size[1]+205;e=1 if up else -1;d.line([(x,y+25*e),(x,y+45*e),(q[0],q[1])],fill=RED,width=2);d.ellipse([q[0]-6,q[1]-6,q[0]+6,q[1]+6],fill=RED,outline='white',width=2);d.rounded_rectangle([x-46,y-25,x+46,y+25],12,fill='white',outline=RED,width=3);d.text((x,y),q[2]['no'][3:],font=F(32),fill=RED,anchor='mm')
    for side,G in(() if WD else((0,Lf),(1,Rt))):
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
    tt=(axis+'　尺寸单位：毫米　'+scale_txt).strip('　');LN=[''];
    for w_ in tt.replace('；','；\n').replace('　','　\n').split('\n'):
        if F(26).getlength(LN[-1]+w_)>PW-ox-120:LN.append('')
        LN[-1]+=w_
    for i_,t_ in enumerate(LN):d.text((ox,PH-66-38*(len(LN)-i_)),t_,font=F(26),fill='#6a6480')
    # 表
    def table(items,tx,ty,wid,bot):
        n=len(items);rh=min(56,(bot-ty)//(n+1));fs=min(25,int(rh*.52));X=[0,80,400,620,900,1080];k=wid/1330;X=[int(v*k) for v in X];fs=int(fs*min(1,k*1.05))
        for x,t in zip(X,('编号','东西 / 模型','宽×深×高','位置 u, v, 离地','转 竖轴(u,v)','主要色号 sRGB')):d.text((tx+x,ty),t,font=F(fs),fill=INK)
        d.line([(tx,ty+rh*.72),(tx+wid+10,ty+rh*.72)],fill=INK,width=2)
        for i,r in enumerate(items):
            y=ty+rh*(i+1);e=r['e'];ax='' if abs(e[0])<.5 and abs(e[1])<.5 else f' ({e[0]:.0f},{e[1]:.0f})'
            for x,t in zip(X,(r['no'][3:],nm(r['key'])[:17],'×'.join(str(int(round(v*1000))) for v in r['sz']),', '.join(str(int(round(v*1000))) for v in r['p']),f'{round(e[2])%360}°{ax}')):d.text((tx+x,y),t,font=F(fs),fill=RED if x==0 else INK)
            for j,(m,cx) in enumerate(r['col'][:2]):x=tx+X[5]+j*int(125*k);d.rectangle([x,y+4,x+20*min(1,k*1.05),y+4+fs*.9],fill=cx,outline='#888888');d.text((x+24*min(1,k*1.05),y+2),cx,font=F(max(12,int(fs*.72))),fill=INK)
    if not WD:table(items,ox+im.size[0]+230,200,PW-90-(ox+im.size[0]+230),PH-130)
    elif items:
        nc=2 if len(items)<=24 else 3;q=-(-len(items)//nc);w=(PW-200-60*(nc-1))//nc
        for c_ in range(nc):
            if items[c_*q:c_*q+q]:table(items[c_*q:c_*q+q],100+c_*(w+60),oy+im.size[1]+290,w,PH-190)
    pg.save(f'{OUT}/{fn}.png');
    for r in items:r.setdefault('on',[]).append(fn)

mm=lambda a:str(int(round(a*1000)))
from shell import sides
NS=[r for r in RW if not r['shell']];Cx,Cy=(X0+X1)/2,(Y0+Y1)/2;BX,BY=X1-X0,Y1-Y0;T1=f'{globals().get("HID",11082)} · {RID} {RN} · '
sc=lambda w:(315,'比例 1:25') if w<=4.0 else (197,'比例 1:40') if w<=6.6 else (157.5,'比例 1:50')
dist=lambda r:{'前':r['lo'][1]-Y0,'后':Y1-r['hi'][1],'左':r['lo'][0]-X0,'右':X1-r['hi'][0]}
CUTD=dict(前=min(1.45,BY*.62),后=min(1.45,BY*.62),左=min(1.45,BX*.40),右=min(1.45,BX*.40))
def own(r):
    d=dist(r);n=min(d,key=d.get);far={'前':r['hi'][1]-Y0,'后':Y1-r['lo'][1],'左':r['hi'][0]-X0,'右':X1-r['lo'][0]}
    c=[k for k in d if far[k]<=CUTD[k]]
    return min(c,key=lambda k:d[k]) if c and d[min(c,key=lambda k:d[k])]<.75 else None
hang=lambda r:r['lo'][2]>1.9 and r['key'].startswith(('动_搪','动_布罩','动_蒜','动_洋葱','动_香','梁'))
for r in NS:r['own']=own(r)
# 轮椅转身的地方：在地图上找放得下 1500 圆的点，离东西最远的那个
ob=[r for r in NS if r['lo'][2]<1.0 and r['hi'][2]>.05 and not r['key'].startswith(('走道毯','门垫','床边毯'))];best=(0,0,0)
for u in np.arange(X0+.3,X1-.3,.05):
    for v in np.arange(Y0+.3,Y1-.3,.05):
        q=min([u-X0,X1-u,v-Y0,Y1-v]+[float(np.hypot(max(r['lo'][0]-u,0,u-r['hi'][0]),max(r['lo'][1]-v,0,v-r['hi'][1]))) for r in ob])
        if q>best[2]:best=(u,v,q)
CIRC=(best[0],best[1],.75) if best[2]>=.75 else None;print('最大的空圆 直径',round(best[2]*2,2),'在',round(best[0],2),round(best[1],2))
def hdims(s,lvl=0):       # 一面墙上的门窗尺寸
    ax,a,p,q,sg=sides(RID)[s];f=(lambda u:(u,a,0)) if ax=='y' else (lambda u:(a,u,0));D=[(f(p),f(q),110 if s in'SW' else 110,mm(q-p))];cur=p
    for k,u0,u1,z0,z1 in sorted(holes(RID,s),key=lambda h:h[1]):D+=[(f(cur),f(u0),60,mm(u0-cur)),(f(u0),f(u1),60,k+' '+mm(u1-u0))];cur=u1
    return D+([(f(cur),f(q),60,mm(q-cur))] if cur!=p else [])
ppm,sct=sc(max(BX,0));im,pj=shot('p',(Cx,Cy,1.36),(0,0,-1),(0,1,0),BX+.30,BY+.30,ppm,lambda r:r['key'].startswith(('顶_','梁_','动_搪','动_布罩','动_蒜','动_洋葱','动_香','梁')),3)
PN=[r for r in NS if r['p'].z<.06 or r['own'] is None and not hang(r)]
ND_={k:('S' if k in() else k) for k in()}
dims=hdims('S')+[(a,b,(100 if t==mm(Y1-Y0) else 40),t) for a,b,o,t in hdims('W')]
extra='；'.join(f"{k} 在{dict(S='前',N='后',W='左',E='右')[s]}墙，{'u' if s in 'SN' else 'v'} {mm(u0)} 到 {mm(u1)}，宽 {mm(u1-u0)}，底 {mm(z0)}，顶 {mm(z1)}" for s in'SNWE' for k,u0,u1,z0,z1 in holes(RID,s))
page(T1+'平面图','从上往下看，剪在离地 1.36 米，下面是街那边。'+('蓝线是门开的方向。' if KD else '')+('门 M3 是两扇，往屋外开。' if RID=='K1' else '')+('绿线是轮椅转身要的 1500 圆。' if CIRC else ''),im,pj,PN,dims,sct+'　'+extra,f'{RID}_1_平面',ppm,'',CIRC)
Wd=dict(前=((Cx,Y0+CUTD['前'],H/2),(0,-1,0),BX,'S','从屋里看前墙。u 往左变大'),右=((X1-CUTD['右'],Cy,H/2),(1,0,0),BY,'E','从屋里看右墙。v 往左变大'),后=((Cx,Y1-CUTD['后'],H/2),(0,1,0),BX,'N','从屋里看后墙。u 往右变大'),左=((X0+CUTD['左'],Cy,H/2),(-1,0,0),BY,'W','从屋里看左墙。v 往右变大'))
for i,(n,(cen,dd,w,s,sub)) in enumerate(Wd.items()):
    ax,a,p,q,sg=sides(RID)[s];f=(lambda z,u=p:(u,a,z)) if ax=='y' else (lambda z,u=p:(a,u,z));d=hdims(s)
    if s in'SE':f=(lambda z,u=q:(u,a,z)) if ax=='y' else (lambda z,u=q:(a,u,z))
    d+=[(f(0),f(H),100,mm(H))];C=[h for h in holes(RID,s)]
    if C:k,u0,u1,z0,z1=C[0];d+=([(f(0),f(z0),40,mm(z0))] if z0>.01 else [])+[(f(z0),f(z1),40,k+' '+mm(z1-z0))]
    ppm,sct=sc(w);lim=dict(前=lambda r:r['lo'][1]<Y0+CUTD['前'],后=lambda r:r['hi'][1]>Y1-CUTD['后'],左=lambda r:r['lo'][0]<X0+CUTD['左'],右=lambda r:r['hi'][0]>X1-CUTD['右'])[n]
    far={'前':lambda r:r['hi'][1]-Y0,'后':lambda r:Y1-r['lo'][1],'左':lambda r:r['hi'][0]-X0,'右':lambda r:X1-r['lo'][0]}[n]
    im,pj=shot(n,cen,dd,(0,0,1),w,H,ppm,lambda r:r['key'].startswith('顶_') or (r['key'].startswith('墙_') and not r['key'].endswith(n)) or (not r['shell'] and (not lim(r) or far(r)>CUTD[n]+.02)) or hang(r),max(BX,BY));page(T1+n+'墙',sub+'。剪在离墙 '+mm(CUTD[n]),im,pj,[r for r in NS if r['own']==n and r['p'].z>=.06 and not hang(r) or r['own']==n and r['p'].z<.06 and r['sz'][2]>.35],d,sct,f'{RID}_{i+2}_{n}墙',ppm,'高从一楼地板量')
HG=[r for r in NS if hang(r)]
if HG:
    ppm,sct=sc(BX);lo_z=H-.05;im,pj=shot('t',(Cx,Cy,.02),(0,0,1),(0,1,0),BX+.1,BY+.1,ppm,lambda r:not(hang(r) or r['key'].startswith(('顶_','梁'))),H+.2);page(T1+'顶上挂的','躺在地上往上看：左右是反的。梁和灯、挂着的东西',im,pj,HG,[],sct,f'{RID}_6_顶',ppm,'')
with open(f'{OUT}/{RID}_{RN}_逐件清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['编号','东西','模型文件','宽mm','深mm','高mm','u mm','v mm','离地 mm','绕u 度','绕v 度','绕竖轴 度','大小倍数','会动','本色 sRGB（材质 色号，面积大的在前）','画在哪张图'])
    for r in RW:w.writerow([r['no'],r['key'].split('_')[1] if r['key'].startswith('动_') else r['key'].split('_')[0],f"模型/{r['key']}.gltf",*[int(round(v*1000)) for v in r['sz']],*[round(v*1000) for v in r['p']],*[round(v,1) for v in r['e']],'×'.join(f'{v:.2f}' for v in r['o'].scale),'是' if r['key'].startswith('动_') else '','；'.join(f'{a} {b}' for a,b in r['col']),'墙地顶' if r['shell'] else '、'.join(r.get('on',['!!']))])
print('没有画到的：',[r['no']+r['key'] for r in NS if 'on' not in r])
