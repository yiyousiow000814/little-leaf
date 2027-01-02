import math,random,sys,importlib,gx,qiao,anime
B=importlib.import_module('c_长桥镇')
for k in dir(B):
    if not k.startswith('__'):globals()[k]=getattr(B,k)
import chta
TITLE='停车塔';OUT='塔';V_=sys.argv[2] if len(sys.argv)>2 else ''
P=dict(B.P,org=(21400,7660),wood=.1);A=dict(B.DAY)
K_={'街上':dict(sun=(262,38)),'斜上':dict(sun=(238,40)),'里面':dict(sun=(266,30)),'门口':dict(sun=(266,40)),'街上夜':dict(B.BLUE,fogd=650)};A.update(K_.get(V_,{}))
FAR=420
CTR=(36.1,7.4);PXS={'街上':(1500,1900),'街上夜':(1500,1900)};PX=PXS.get(V_,(2000,1125))
_c=(36.,7.4);G=14.4
V={'街上':((13.2,14.6,1.8),(36.,6.3,G+12.3),25,(28,8),80),'街上夜':((13.2,14.6,1.8),(36.,6.3,G+12.3),25,(28,8),80),'斜上':((-4,38,24),(36,7,G+10.5),30,(20,20),90),'门口':((17.5,12.8,1.9),(33,6.6,G+2.9),27,(25,8),60),'里面':((27.6,8.3,1.7),(37,6.9,G+1.45),27,(33,7),40),'背面':((62,-16,20),(36,7.4,G+11),30,(45,0),90)}
def MATS(E):
    B.MATS(E);m=E['mat'];m('inn','#e9ddc8',var=.03);m('tabl','#8f939c',var=.03);m('plz','#c9c0b2','stone','#beb5a8',bw=1.0,rh=.5,mt=.02,mc='#a9a196',var=.04);m('sgn','#2f6f62',var=0);m('sgL','#fff1c8',em=.9,var=0);m('flp','#3b3f4c',var=0);m('gloD','#c48a4c',em=.9,var=0);m('yel','#eec25c',var=0)
B.MATS_=MATS
def PRE(E):MATS(E);__import__('oas').mats(E)
def HOUSE(E,q):
    if q['id']!=17288:return B.HOUSE(E,q)
    N=E['NIGHT'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.06);E['TF']=f
    def lamp(f):
        for u in(3.45,):qiao.lampd(E,f,u,chta.HD+.12,4.55,True)
        if N:gx.lam(E,f,(0,chta.HD-2.2,2.9),110);gx.lam(E,f,(-2.4,chta.HD+1.0,7.5),45)
    def arm(f,busy):
        f.box('gr',-3.95,chta.HD+.1,5.15,-3.65,chta.HD+.75,5.35);f.cyl('gr',(-3.8,chta.HD+.1,4.5),(-3.8,chta.HD+.6,5.15),.05,5);qiao.arm(E,f,-3.8,chta.HD+.6,5.3,not busy,2.5,-1,1.0,False)
    h=chta.HD;f.box('plz',-3.1,h,-1.2,3.1,h+6.0,.0)
    chta.tower(f,N,wz=9.4,door=.97,busy=False,arm=arm,lamp=lamp)
    E['QZ']=q['z']
ROOT='/mnt/project-files/story/'
def bring(path,p,dr,idx):                    # 把做好的模型原样搬进来：颜色贴图不变，只换成画图要的材料
    import bpy
    with bpy.data.libraries.load(path) as (A_,B_):B_.objects=list(A_.objects)
    new=[o for o in B_.objects if o]
    for o in new:bpy.context.scene.collection.objects.link(o)
    e=bpy.data.objects.new('root',None);bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None:o.parent=e
    e.location=(p[0],-p[1],p[2]);e.rotation_euler=(0,0,dr)
    for o in new:
        if o.type!='MESH':continue
        for sl in o.material_slots:
            m=sl.material
            if not m or m.get('ok'):continue
            m['ok']=1;t=m.node_tree;B_=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None);O=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');d=t.nodes.new('ShaderNodeBsdfDiffuse')
            m.pass_index=3 if 'glass' in m.name else idx
            if B_:
                i=B_.inputs['Base Color'];d.inputs[0].default_value=i.default_value
                if i.links:t.links.new(i.links[0].from_socket,d.inputs[0])
            vc=o.data.color_attributes
            if len(vc) and not(B_ and B_.inputs['Base Color'].links):a=t.nodes.new('ShaderNodeVertexColor');a.layer_name=vc[0].name;t.links.new(a.outputs[0],d.inputs[0])
            t.links.new(d.outputs[0],O.inputs[0])
    return new
def things(E):
    gx.maptrees(E,300)
    f=E['TF'];o=f(0,0,0);a=f(0,1,0);r=f(1,0,0);dv=(a[0]-o[0],a[1]-o[1]);ang=math.atan2(-dv[1],dv[0])
    if V_!='里面':
        y=chta.TAB[1]-.05;q=f(0,y,.066);bring('/tmp/t/qiao.blend',q,ang+math.pi,7)   # 车头朝塔
        q=f(3.05,chta.HD+2.0,-.06 if False else .0);bring('/tmp/t/zhima.blend',q,ang+math.pi/2+.35,6)
    p=f(2.35,chta.HD+.75,.02);E['person'](p[0],p[1],p[2],-2.,'th3',ear=1,skin='sk2') if False else 0
