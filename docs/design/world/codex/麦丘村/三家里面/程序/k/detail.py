# 每件物品的图纸。大件一件一页：样子、三面、剖开、零件号、零件表、色号；小件四件一页。零件全部写进 零件表.csv，照着能重新做
import sys,csv,glob,json
from sel import *
from prev import setup
import kit2
from PIL import Image,ImageDraw,ImageFont
RZ=RN;RN=RID;OUT=f'/室内/k/give/图纸/物品细部_{RN}';os.makedirs(OUT,exist_ok=True);build();bpy.context.view_layer.update()
NK=[k for k,_ in PL]
for _,o in PL:bpy.data.objects.remove(o)
CN=dict(cotto='赤陶地砖',plaid='格子毛毯布',mirror='镜子（画出来的光）',oak='橡木',oaktop='浅橡木',darkoak='深橡木',pine='松木',blue='灰蓝漆木',cream='奶油漆木',sage='灰绿漆木',plaster='手抹石灰',flag='石板',soap='皂石',mortar='灰缝、泥土',field='田里捡的石头',linen='米白麻布',oat='燕麦色麻布',ticking='蓝条布',check='红格布',gingham='绿格布',mustard='芥末黄布',sack='麻袋布',enamel='奶白搪瓷',glaze='白釉',glazeblue='蓝釉',glazegreen='绿釉',terra='红陶',crock='褐釉陶',white='白漆',copper='铜',brass='黄铜',iron='铸铁',steel='镀锌铁',crust='面包皮、汤',crumb='面包心',leaf='绿叶',leaf2='灰绿叶',dry='干草',straw='稻草、藤',bean='豆子',rice='米',skin='果皮、蛋、花、纸',glass='玻璃',glow='炉火',flame='会动的火',bulb='灯泡')
lin1=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srg=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,None)**(1/2.4)-.055);hh=lambda v:'#%02x%02x%02x'%tuple(int(round(x*255)) for x in np.clip(srg(v),0,1))
def part(me,i):
    n=me.materials[i].name;k=n.replace('纱_','');c=np.empty(len(me.loops)*4,'f4');me.color_attributes['Col'].data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3]
    A=np.array([p.area for p in me.polygons]);mi=np.array([p.material_index for p in me.polygons]);ls=np.array([p.loop_start for p in me.polygons]);s=mi==i
    if not s.any():return None
    w=A[s];v=c[ls[s]];q=(v*w[:,None]).sum(0)/w.sum()
    if k in('glass','glow','bulb','flame'):b={'flame':'#ff963a','glass':'#f7fcfa','glow':'#ff9a3c','bulb':'#ffe0a8'}[k];return w.sum(),CN[k],b,b,b,.05 if k=='glass' else .5,'会发光' if k!='glass' else '透明 0.16'
    t=MT[k][0] if k in MT else k[2:];a=np.asarray(Image.open(f'tex/{t}.png').convert('RGB')).reshape(-1,3)[::37]/255.;y=a@[.3,.59,.11];qq=np.quantile(y,[.1,.9]);L=lin1(a);R_=MT[k][1] if k in MT else .9
    return w.sum(),CN.get(k,'画：'+k[2:])+('（透光）' if n!=k else ''),hh(L[y>=qq[1]].mean(0)*q),hh(L.mean(0)*q),hh(L[y<=qq[0]].mean(0)*q),R_,'金属' if k in MT and MT[k][2]>.5 else ''
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=.7
l=bpy.data.lights.new('s','SUN');l.energy=1.6;l.angle=.15;lo=bpy.data.objects.new('s',l);COL.objects.link(lo);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);COL.objects.link(co);S.camera=co;S.render.film_transparent=True;c.clip_start=.005
MK=bpy.data.materials.new('剖面');MK.use_nodes=True;_t=MK.node_tree;_t.nodes.clear();_g=_t.nodes.new('ShaderNodeNewGeometry');_e=_t.nodes.new('ShaderNodeEmission');_u=_t.nodes.new('ShaderNodeOutputMaterial');_t.links.new(_g.outputs['Backfacing'],_e.inputs[0]);_t.links.new(_e.outputs[0],_u.inputs[0])
def cutview(o,size,cen,px):      # 真的把前半边切掉，里面才照得到光；看到反面的地方就是切口，涂灰紫
    import bmesh
    old=o.data;me=old.copy();b=bmesh.new();b.from_mesh(me);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(float(cen[0])+1e-4,0,0),plane_no=(1,0,0),clear_outer=True);b.to_mesh(me);b.free();o.data=me
    a=view(o,(-1,0,0),(0,0,1),size,cen,px=px);VL=S.view_layers[0];VL.material_override=MK;m=view(o,(-1,0,0),(0,0,1),size,cen,px=px,spp=4);VL.material_override=None;o.data=old;bpy.data.meshes.remove(me)
    m=np.array(m);a=np.array(a);bgc=np.abs(m.astype(int)-(228,226,238)).max(2)<9;q=(m.min(2)>120)&~bgc;a[q]=(120,112,138);return Image.fromarray(a)
def view(o,d,up,size,cen,persp=False,cut=False,px=470,spp=0):
    if cut:return cutview(o,size,cen,px)
    d=Vector(d).normalized();z=-d;x=Vector(up).cross(z).normalized();y=z.cross(x);c.type='PERSP' if persp else 'ORTHO';c.angle=rad(24);dist=size/(2*math.tan(rad(12)))*1.05 if persp else size*2+1;c.ortho_scale=size;c.clip_end=dist*4+5
    p=Vector(cen)-d*dist;co.matrix_world=Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4();lo.rotation_euler=(d+x*.55-y*.6).to_track_quat('-Z','Y').to_euler();c.clip_start=dist if cut else .005;setup(px,px,8);S.render.threads=int(os.environ.get('TH','4'));S.render.use_persistent_data=True;S.cycles.use_denoising=os.environ.get('DN')=='1';S.cycles.samples=spp or int(os.environ.get('SP','20'));S.cycles.max_bounces=2
    S.render.image_settings.media_type='IMAGE';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/室内/k/out/_d_'+RN+'.png';bpy.ops.render.render(write_still=True);im=Image.open('/室内/k/out/_d_'+RN+'.png').convert('RGBA');b=Image.new('RGBA',im.size,(228,226,238,255));b.alpha_composite(im);b=b.convert('RGB')
    return b

import re;nm=lambda k:re.sub(r'_[^_]*换.*$','',k).replace('动_','');HID=globals().get('HID','11082');FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc';F=lambda s:ImageFont.truetype(FP,s);INK='#3a3550';RED='#b5402f';GR='#6a6480'
SK=('门套','门洞','门槛','梁','窗_白框','玻璃_窗','墙_','地_','顶_','踢脚','护墙板','玻璃','瓷砖','靠墙木条','门框','窗台','烟罩','梁_');cnt={};no={}
for i,k in enumerate(NK):cnt[k]=cnt.get(k,0)+1;no.setdefault(k,[]).append(f'{RN}-{i+1:03d}')
KS=[k for k in IT if k in cnt and not k.startswith(SK)];DF='/室内/k/kinds.json';DK=json.load(open(DF)) if os.path.exists(DF) else {};KS=[k for k in KS if DK.get(k,RN)==RN];
mm=lambda v:str(int(round(v*1000)));mt=lambda m:CN.get(m.replace('纱_',''),'画：'+m[2:])+('（透光）' if m.startswith('纱_') else '')
def groups(k):      # 一样大小一样材料的件合成一行
    G={}
    for p in kit2.PARTS.get(k,[]):G.setdefault((p['m']+'|'+pcol(p),tuple(sorted(round(x*1000) for x in p['size']))),[]).append(p)
    return sorted(G.items(),key=lambda z:-z[0][1][0]*z[0][1][1]*z[0][1][2]-z[0][1][2]*.01)
def ext(k):
    V=np.empty(len(IT[k].vertices)*3,'f4');IT[k].vertices.foreach_get('co',V);V=V.reshape(-1,3);return V.min(0),V.max(0)
BIG=[];SM=[];EX={k:ext(k) for k in KS}
for k in KS:
    a,b=ext(k);(BIG if float(np.linalg.norm(b-a))>.55 and len(kit2.PARTS.get(k,[]))>=5 else SM).append(k)
if len(sys.argv)>1:n=int(sys.argv[1]);BIG=BIG[:n];SM=SM[:n]
print('大件',len(BIG),'小件',len(SM),flush=True);rows=[];prow=[];PP=4;tot=len(BIG)+(len(SM)+PP-1)//PP;pg=0
def page(t):
    global pg;pg+=1;im=Image.new('RGB',(3307,2339),'#fffdf7');d=ImageDraw.Draw(im);d.rectangle([40,40,3267,2299],outline=INK,width=4);d.text((80,58),f'{HID} · {RN} {RZ} · {t}　{pg}/{tot}',font=F(44),fill=INK);d.text((3230,70),'尺寸：毫米。色号：材质自己的颜色 sRGB，不含光',font=F(28),fill=GR,anchor='ra');return im,d
def dims(d,x,y,px,w,h,full,tw,th):
    p=px*w/(full*1.25);x0=x+px/2-p/2;yy=y+px-14
    d.line([(x0,yy),(x0+p,yy)],fill=INK,width=2)
    for u in(x0,x0+p):d.line([(u-7,yy+7),(u+7,yy-7)],fill=INK,width=3)
    d.text((x+px/2,yy-(4 if p>130 else 14)),tw+' '+mm(w),font=F(24),fill=INK,anchor='mb')
    p=px*h/(full*1.25);xx=x+14;y0=y+px/2-p/2;d.line([(xx,y0),(xx,y0+p)],fill=INK,width=2)
    for u in(y0,y0+p):d.line([(xx-7,u+7),(xx+7,u-7)],fill=INK,width=3)
    im_=Image.new('L',(200,34),0);ImageDraw.Draw(im_).text((100,17),th+' '+mm(h),font=F(24),fill=255,anchor='mm');im_=im_.rotate(90,expand=True);d.bitmap((int(xx+4),int(y+px/2-100)),im_,fill=INK)
def head(d,k,x,y):
    d.text((x,y),nm(k)+('（会动）' if k.startswith('动_') else ''),font=F(34 if len(nm(k))<16 else 26),fill=RED);tri=sum(len(p.vertices)-2 for p in IT[k].polygons);d.text((x+560,y+8),f'{cnt[k]} 件：{"、".join(no[k][:4])}{"…" if len(no[k])>4 else ""}　零件 {len(kit2.PARTS.get(k,[]))}　三角形 {tri}',font=F(23),fill=GR)
def colours(d,k,tx,y,hh_,s):
    for x_,t in zip((0,330,520,710,900,1010),('材料（部位）','最浅','主要','最深','粗糙','其他')):d.text((tx+x_,y),t,font=F(23),fill=INK)
    P_=sorted([z for z in(part(IT[k],i) for i in range(len(IT[k].materials))) if z],key=lambda z:-z[0]);rh=min(46,hh_//max(1,len(P_)))
    for i,z in enumerate(P_):
        q=y+38+i*rh;d.text((tx,q),z[1],font=F(24),fill=INK)
        for x_,h in zip((330,520,710),z[2:5]):d.rectangle([tx+x_,q+2,tx+x_+30,q+28],fill=h,outline='#888888');d.text((tx+x_+38,q),h,font=F(23),fill=INK)
        d.text((tx+900,q),f'{z[5]:.2f}',font=F(23),fill=INK);d.text((tx+1010,q),z[6],font=F(23),fill=INK);rows.append([k,f'模型/{k}.gltf',*z[1:5],z[5],z[6],mm(s[0]),mm(s[1]),mm(s[2]),cnt[k],' '.join(no[k])])
    return y+38+len(P_)*rh
_TM={}
def pcol(p):      # 这个零件自己的主要颜色：手画的图 × 染色
    k=p['m'].replace('纱_','')
    if k in('glass','glow','bulb','flame'):return {'flame':'#ff963a','glass':'#f7fcfa','glow':'#ff9a3c','bulb':'#ffe0a8'}[k]
    if k not in _TM:_TM[k]=lin1(np.asarray(Image.open(f"tex/{MT[k][0] if k in MT else k[2:]}.png").convert('RGB')).reshape(-1,3)[::37]/255.).mean(0)
    return hh(_TM[k]*lin1(np.array(p['t'])))      # 染色写的是 sRGB，先变成线性再乘
def rel(k,p):
    a,b=EX[k];return f"{(p['c'][0]-(a[0]+b[0])/2)*1000:.0f}",f"{(b[1]-p['c'][1])*1000:.0f}",f"{(p['c'][2]-a[2])*1000:.0f}"
def keep(k):
    for i,((m,_),L) in enumerate(groups(k)):
        for p in L:prow.append([k,i+1,mt(p['m']),pcol(p),*(mm(v) for v in p['size']),'斜放，三个数是厚、宽、长' if p['tilt'] else '宽、深、高',*rel(k,p),' '.join(f'{v:.3f}' for v in p['axis']) if p['axis'] else '',f'{p["bevel"]*1000:.1f}'])
def spread(Q,g,lo,hi):      # 号码别叠在一起
    Q=[list(q) for q in Q]
    for _ in range(200):
        mv=False
        for i in range(len(Q)):
            for j in range(i):
                dx,dy=Q[i][0]-Q[j][0],Q[i][1]-Q[j][1];r=math.hypot(dx,dy)
                if r<g:
                    if r<.01:dx,dy,r=.7,.7,1
                    t=(g-r)/2+.5;Q[i][0]+=dx/r*t;Q[i][1]+=dy/r*t;Q[j][0]-=dx/r*t;Q[j][1]-=dy/r*t;mv=True
        for q in Q:q[0]=min(hi[0],max(lo[0],q[0]));q[1]=min(hi[1],max(lo[1],q[1]))
        if not mv:break
    return Q
if os.environ.get('CUT')=='1':      # 只重画「从正中间剖开」那一格
    for i,k in enumerate(BIG):
        if len(sys.argv)>2 and str(i+1) not in sys.argv[2:]:continue
        o=bpy.data.objects.new('看',IT[k]);COL.objects.link(o);a,b=ext(k);s=b-a;f_=f'{OUT}/细部_{i+1:02d}.png';im=Image.open(f_).convert('RGB');d=ImageDraw.Draw(im);fy=max(s[1],s[2]);im.paste(view(o,(-1,0,0),(0,0,1),fy*1.25,(a+b)/2,cut=True,px=780),(68,1010));d.text((838,1018),'从正中间剖开，往左看',font=F(28),fill='#8a84a0',anchor='ra');dims(d,68,1010,780,s[1],s[2],fy,'深','高');bpy.data.objects.remove(o);im.save(f_)
    print('好');raise SystemExit
ONLY=os.environ.get('ONLY','').split(',') if 'ONLY' in os.environ else None      # 只重画这几件在的那页，表全部重写
for k in BIG:
    if ONLY is not None and not any(k.startswith(q) for q in ONLY if q):pg+=1;keep(k);continue
    im,d=page('家具一件一页');o=bpy.data.objects.new('看',IT[k]);COL.objects.link(o);a,b=ext(k);s=b-a;cen=(a+b)/2;big=float(np.linalg.norm(s));head(d,k,80,140);X=780;y1=200;G=groups(k)
    fx,fy,fz=max(s[0],s[2]),max(s[1],s[2]),max(s[0],s[1])
    V=[(view(o,(-.62,.80,-.42),(0,0,1),big*1.02,cen,True,px=X),'样子'),(view(o,(0,1,0),(0,0,1),fx*1.25,cen,px=X),'正面'),(view(o,(-1,0,0),(0,0,1),fy*1.25,cen,px=X),'右侧'),(view(o,(0,0,-1),(0,1,0),fz*1.25,cen,px=X),'上面（下边是正面）')]
    for q,(v,t) in enumerate(V):x=68+q*798;im.paste(v,(x,y1));d.text((x+X-10,y1+8),t,font=F(28),fill='#8a84a0',anchor='ra')
    dims(d,68+798,y1,X,s[0],s[2],fx,'宽','高');dims(d,68+1596,y1,X,s[1],s[2],fy,'深','高');dims(d,68+2394,y1,X,s[0],s[1],fz,'宽','深')
    y2=1010;im.paste(view(o,(-1,0,0),(0,0,1),fy*1.25,cen,cut=True,px=X),(68,y2));d.text((838,y2+8),'从正中间剖开，往左看',font=F(28),fill='#8a84a0',anchor='ra');dims(d,68,y2,X,s[1],s[2],fy,'深','高')
    v=Image.blend(V[1][0],Image.new('RGB',(X,X),'#fffdf7'),.55);im.paste(v,(866,y2));d.text((1636,y2+8),'零件号',font=F(28),fill='#8a84a0',anchor='ra');sc=X/(fx*1.25);SH=G[:24];A=[]
    for (_,L) in SH:p=min(L,key=lambda p:p['lo'][1]+.02*p['c'][2]);A.append((866+X/2+(p['c'][0]-cen[0])*sc,y2+X/2-(p['c'][2]-cen[2])*sc))
    for i,((x,y),(u,w)) in enumerate(zip(A,spread(A,50,(900,y2+60),(1610,y2+X-30)))):
        d.line([(x,y),(u,w)],fill=RED,width=2);d.ellipse([x-4,y-4,x+4,y+4],fill=RED);d.ellipse([u-20,w-20,u+20,w+20],fill='#fffdf7',outline=RED,width=3);d.text((u,w),str(i+1),font=F(24),fill=RED,anchor='mm')
    ye=colours(d,k,68,y2+X+24,2270-(y2+X+70),s)
    tx=1680;d.text((tx,y2),'零件表　宽 × 深 × 高（斜放的写 厚 × 宽 × 长）　位置：离左右正中、离背面、离底',font=F(24),fill=INK);rh=min(44,1215//(len(SH)+1))
    for x_,t in zip((0,60,300,460,800,890,1340),('号','材料','颜色','大小','几个','第一个的中心：左右 / 离背 / 离底','圆角')):d.text((tx+x_,y2+42),t,font=F(23),fill=GR)
    for i,((m,_),L) in enumerate(SH):
        p=L[0];y=y2+82+i*rh;c_=rel(k,p);d.rectangle([tx+300,y+2,tx+330,y+28],fill=pcol(p),outline='#888888')
        for x_,t in zip((0,60,338,460,800,890,1340),(str(i+1),mt(p['m'])[:10],pcol(p),' × '.join(mm(v) for v in p['size'])+('  斜' if p['tilt'] else ''),str(len(L)),' / '.join(c_),f'{p["bevel"]*1000:.1f}' if p['bevel'] else '-')):d.text((tx+x_,y),t,font=F(23),fill=INK)
    if len(G)>24:d.text((tx,y2+86+24*rh),f'还有 {len(G)-24} 种小零件，在 {RN}_零件表.csv 里。每个零件的位置也都在那里。',font=F(23),fill=GR)
    else:d.text((tx,y2+86+len(SH)*rh),f'每一个零件的位置在 {RN}_零件表.csv 里。',font=F(23),fill=GR)
    keep(k);bpy.data.objects.remove(o);im.save(f'{OUT}/细部_{pg:02d}.png');print(pg,k,flush=True)
for g in range(0,len(SM),PP):
    if ONLY is not None and not any(k.startswith(q) for k in SM[g:g+PP] for q in ONLY if q):
        pg+=1
        for k in SM[g:g+PP]:keep(k)
        continue
    im,d=page('小件')
    for j,k in enumerate(SM[g:g+PP]):
        o=bpy.data.objects.new('看',IT[k]);COL.objects.link(o);a,b=ext(k);s=b-a;cen=(a+b)/2;y0=140+j*535;big=float(np.linalg.norm(s));d.line([(60,y0),(3247,y0)],fill='#c9c3d6',width=2);F_=(0,max(s[0],s[2]),max(s[1],s[2]),max(s[0],s[1]))
        vs=[view(o,(-.62,.80,-.42),(0,0,1),big*1.02,cen,True),view(o,(0,1,0),(0,0,1),F_[1]*1.25,cen),view(o,(-1,0,0),(0,0,1),F_[2]*1.25,cen),view(o,(0,0,-1),(0,1,0),F_[3]*1.25,cen)]
        for q,(v,t) in enumerate(zip(vs,('样子','正面','右侧','上面'))):x=70+q*480;im.paste(v,(x,y0+55));d.text((x+460,y0+60),t,font=F(24),fill='#8a84a0',anchor='ra')
        dims(d,550,y0+55,470,s[0],s[2],F_[1],'宽','高');dims(d,1030,y0+55,470,s[1],s[2],F_[2],'深','高');dims(d,1510,y0+55,470,s[0],s[1],F_[3],'宽','深')
        head(d,k,2010,y0+12);colours(d,k,2010,y0+62,425,s);keep(k);bpy.data.objects.remove(o)
    im.save(f'{OUT}/细部_{pg:02d}.png');print(pg,flush=True)
for k in IT:      # 门窗、门套、窗台、梁这些不另画一页，零件也写进表
    if k in cnt and k.startswith(SK) and DK.get(k,RN)==RN:keep(k) if k in EX or not EX.update({k:ext(k)}) else 0
def wr(f,h,R):
    with open(f,'w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(h);w.writerows(R)
if ONLY is not None:      # 没有重画的那些，照旧表
    old=list(csv.reader(open(f'/室内/k/give/图纸/{RN}_{RZ}_每件物品的色号.csv',encoding='utf-8-sig')))[1:];new={};[new.setdefault(q[0],[]).append(q) for q in rows];seen=set();R_=[]
    for q in old:
        if q[0] not in new:R_.append(q)
        elif q[0] not in seen:seen.add(q[0]);R_+=new[q[0]]
    rows=R_
wr(f'/室内/k/give/图纸/{RN}_{RZ}_每件物品的色号.csv',['物品','模型文件','材料（部位）','最浅','主要','最深','粗糙','其他','宽mm','深mm','高mm','几件','编号'],rows)
wr(f'/室内/k/give/图纸/{RN}_零件表.csv',['物品','零件号','材料','主要颜色 sRGB','大小1','大小2','大小3','大小的意思','中心离左右正中mm（右正左负）','中心离背面mm','中心离底mm','斜放时长边的方向','圆角mm'],prow)
print('好')
