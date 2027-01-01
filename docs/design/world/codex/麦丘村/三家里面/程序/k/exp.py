# 交给游戏：每件东西一个 GLB（图共用），位置表，色号表，碰撞盒
import sys,json,csv,os,shutil
from sel import *
OUT='/室内/k/give/'+RID;shutil.rmtree(OUT,ignore_errors=True);[os.makedirs(f'{OUT}/{d}') for d in('模型','材质','程序')]
build();bpy.context.view_layer.update()
from PIL import Image
# 材质改成最简单的：一张颜色图 + 一张法线图 + 顶点色
used={m.name for me in IT.values() for m in me.materials}
CN=dict(cotto='赤陶地砖',plaid='蓝绿格子毛毯布',mirror='镜子（画出来的光）',oak='橡木',oaktop='浅橡木（台面、桌面）',darkoak='深橡木（梁、踢脚、手柄）',pine='松木',blue='灰蓝漆木',cream='奶油漆木',sage='鼠尾草绿漆木',plaster='手抹石灰墙',flag='石板地',soap='皂石窗台',mortar='灰缝',field='田里捡的石头',linen='米白麻布',oat='燕麦色麻布',ticking='蓝条布',check='红格布',gingham='绿格布',mustard='芥末黄布',sack='麻袋布',enamel='奶白搪瓷',glaze='白釉',glazeblue='蓝釉',glazegreen='绿釉',terra='红陶',crock='褐釉陶',white='白漆',copper='铜',brass='黄铜',iron='铸铁',steel='镀锌铁',crust='面包皮',crumb='面包心',leaf='绿叶',leaf2='灰绿叶',dry='干草',straw='稻草、藤',bean='豆子',rice='米',skin='水果、蛋、纸（颜色由顶点色给）')
rows=[]
for n in sorted(used):
    k=n.replace('纱_','')
    if k in MT:
        t,ro,me,sc,nk=MT[k];a=np.asarray(Image.open(f'tex/{t}.png').convert('RGB')).reshape(-1,3);y=a@[.299,.587,.114];q=np.quantile(y,[.08,.92]);h=lambda v:'#%02x%02x%02x'%tuple(int(round(x)) for x in v)
        rows.append([n,CN.get(k,k)+('（透光的纱）' if n!=k else ''),h(a.mean(0)),h(a[y<=q[0]].mean(0)),h(a[y>=q[1]].mean(0)),ro,me,sc,t+'.png',t+'_n.png' if nk else '',nk])
        for f in(t,t+'_n'):
            if os.path.exists(f'tex/{f}.png') and (f==t or nk):shutil.copy(f'tex/{f}.png',f'{OUT}/材质/')
    elif k.startswith('图_'):shutil.copy(f'tex/{k[2:]}.png',f'{OUT}/材质/');rows.append([n,'画：'+k[2:],'','','',.9,0,'',k[2:]+'.png','',0])
    elif k=='flame':rows.append([n,'会动的火，自己发光：外 #f0662c、中 #ff963a、里 #ffc94a、心 #ffe9a0','#ff963a','#f0662c','#ffe9a0',1,0,'','','',0])
    else:rows.append([n,{'glass':'玻璃，透明，淡绿','glow':'炉火，自己发光 #ff9a3c','bulb':'灯泡，自己发光 #ffe0a8'}[k],{'glass':'#f7fcfa','glow':'#ffb25a','bulb':'#ffb25a'}[k],'','',.05 if k=='glass' else .5,0,'','','',0])
with open(f'{OUT}/色号.csv','w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(['材质名','是什么','平均色 sRGB','暗处 sRGB','亮处 sRGB','粗糙','金属','一张图几米','颜色图','法线图','法线强度']);w.writerows(rows)
# 顶点色里的染色（番茄、苹果、瓷砖……）：每件用到的实际颜色
for m in bpy.data.materials:
    if m.name not in used:continue
    t=m.node_tree;b=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if m.name=='flame':t.nodes.clear();b=t.nodes.new('ShaderNodeBsdfPrincipled');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(b.outputs[0],o.inputs[0]);b.inputs['Base Color'].default_value=(1,.3,.04,1);continue
    if m.name=='glass':
        t.nodes.clear();b=t.nodes.new('ShaderNodeBsdfPrincipled');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(b.outputs[0],o.inputs[0]);b.inputs['Base Color'].default_value=(.93,.97,.95,1);b.inputs['Alpha'].default_value=.18;b.inputs['Roughness'].default_value=.05;continue
    o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');t.links.new(b.outputs[0],o.inputs[0]);i=t.nodes.get('图')
    if i:t.links.new(i.outputs[0],b.inputs['Base Color'])
    if m.name.startswith('纱_') or m.name in('leaf','leaf2','dry'):m.use_backface_culling=False
import ao;ao.bake(PL)
info={}
for key,me in IT.items():
    S2=bpy.data.scenes.new('x');o=bpy.data.objects.new(key,me);S2.collection.objects.link(o);bpy.context.window.scene=S2;o.select_set(True);S2.view_layers[0].objects.active=o
    me.color_attributes.active_color=me.color_attributes['Col'];me.color_attributes.render_color_index=0
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/模型/{key}.gltf',export_format='GLTF_SEPARATE',export_keep_originals=False,export_texture_dir='../材质',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_animations=False,export_tangents=False)
    V=np.array([v.co for v in me.vertices]);lo,hi=V.min(0),V.max(0);c=np.array([tuple(d.color[:3]) for d in me.color_attributes['Col'].data]);info[key]=dict(三角形=sum(len(p.vertices)-2 for p in me.polygons),宽深高=[round(float(x),3) for x in hi-lo],盒子={'从':[round(float(x),3) for x in lo],'到':[round(float(x),3) for x in hi]},材质=[m.name for m in me.materials]);bpy.context.window.scene=S;bpy.data.scenes.remove(S2)
# 位置：房子坐标 u v z（跟 麦丘.json 一样），另给 glTF/Godot 的 4x4
SM=('杯','盘','碗','罐','蛋','苹果','番茄','洋葱','木勺','面包','切菜板','锅','钩','长柄勺','平底锅','肥皂','洗碗刷','火柴盒','书','眼镜','座钟','烛台','木雕狗','炉火','拖鞋','瓶','牙刷杯','毛巾叠','卷纸','闹钟','床头灯','枕头','骨头','绳结','走道毯','床边毯','狗毯','狗窝垫','坐榻垫','编织大地毯','门垫','南瓜','马灯','壁灯','圆镜','木毛巾架','毛线篮','门套','门洞','门槛','地垫','收音机','迷迭香','木窗帘杆','床垫','蕨','盐罐','勺子筒','食谱','茶壶','网球','狗碗','花瓶','罗勒','迷迭香','细香葱','沥碗架','动_','玻璃','顶_','梁_','踢脚','护墙板','瓷砖','靠','窗','画框','挂','开关','草帽','小地毯','爪印','坐垫','铜水壶','搁板','烟罩','木桶柴')
Cv=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));pl=[]
for key,o in PL:
    mw=o.matrix_world;L=mw.to_translation();e=mw.to_euler();s=mw.to_scale();g=Cv@mw@Cv.inverted();hit=not key.startswith(SM+globals().get('NOHIT',())) and key not in('烟管',)
    pl.append(dict(东西=key,位置=[round(x,4) for x in L],转=[round(math.degrees(x),2) for x in e],大小=[round(x,3) for x in s],会动=key.startswith('动_'),挡人=hit,矩阵=[round(g[r][c],5) for c in range(4) for r in range(4)]))
from shell import sides
BXS=[['地',X0,globals().get('FX1',X1),-.10,0,Y0,Y1]]       # 名, u0,u1, 高0,高1, v0,v1
for s_,n_ in zip('SNWE',('前墙','后墙','左墙','右墙')):
    ax,a,p,q,sg=sides(RID)[s_];th=.40 if abs(a-SIDE[s_][0])<.45 else .06;lo_,hi_=sorted((a,a-sg*th))
    def bx(nm,u0,u1,z0,z1,l=lo_,h=hi_):
        if u1-u0>.005 and z1-z0>.005:BXS.append([nm,u0,u1,z0,z1,l,h] if ax=='y' else [nm,l,h,z0,z1,u0,u1])
    cur=p
    for k,u0,u1,z0,z1 in sorted(holes(RID,s_),key=lambda h:h[1]):
        bx(n_,cur,u0,0,H);cur=u1;bx(n_+k+'上',u0,u1,z1,H)
        if z0>0:bx(n_+k+'下',u0,u1,0,z0);bx('窗'+k,u0,u1,z0,z1,*sorted((SIDE[s_][0]+(1 if s_ in'SW' else -1)*.11,SIDE[s_][0]+(1 if s_ in'SW' else -1)*.175)))
    bx(n_,cur,q,0,H)
BXS+=globals().get('MORE',[])
E_=[.30 if any(WIN[k][0]==f for k in KW) else 0 for f in'WSEN']
md_=float(np.median(np.load(f'/室内/k/vol_{RID}.npz')['v'][...,:3]));ref_=round(.058*(md_/.0287)**.78*dict(R1=.62,R2=.75,R3=.7,R4=.7,R5=.6,R6=.5,K1=.7).get(RID,.7),4);mw=max(KW,key=lambda k:WIN[k][3]) if KW else None
json.dump(dict(亮度=ref_,主窗=list(wat(mw,0,.25,WIN[mw][4]/2)) if mw else [-1.76,4.02,1.3],镜头={k:[*a,*b,f] for k,(a,b,f) in CAM.items()},编号_房间=RID,墙盒=BXS,斜盒=globals().get('TILT',[]),净高=H,范围=[X0,Y0,X1,Y1],光盒=[X0-E_[0],Y0-E_[1],X1+E_[2],Y1+E_[3]],灯=LAMPS,说明='位置 = 房子里的 u、v、离一楼地板的高，跟 房子/麦丘.json 同一套；转 = 绕 u、v、高 的角度；矩阵 = glTF 和 Godot 用的 4x4（一列一列排），x=u、y=高、z=-v',编号=int(globals().get('HID',11082)),房间=RN,东西=pl,每件=info),open(f'{OUT}/位置.json','w'),ensure_ascii=False,indent=0)
for f in('kit2.py','things.py','things1.py','things2.py','shell.py','sel.py','room.py','room1.py','room3.py','room4.py','room5.py','room6.py','things3.py','roomK1.py','tex.py','imgs.py','exp.py','ren.py','paint.py','prev.py','exr.py','back.py'):shutil.copy(f,f'{OUT}/程序/')
print('件',len(pl),'种',len(info),'三角形（去重）',sum(i['三角形'] for i in info.values()),'摆好',sum(info[k]['三角形'] for k,_ in PL))
