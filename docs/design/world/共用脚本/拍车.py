# 一辆车的一组图：python3 拍车.py godot程序 Godot工程夹 车的文件夹 颜色 输出夹 [近|中|远] [新|旧|夜] [宽x高]
# 车的文件夹里要有 车.json、装车.gd、三个 glb 和 材质/（PR 里 codex/共用/车/ 的样子）；工程夹里要有着色器引用的 town/ 两个文件，车的文件夹要在工程夹里面（可以是链接）
# 拍：前 后 开 内 座 台 左 窗 后排；中远只拍外面和开门。没有显示器也行，要装 xvfb。印出拍好几张和报错
import json,sys,os,subprocess,tempfile
gd,pj,d,c,o=sys.argv[1:6];lv=sys.argv[6] if len(sys.argv)>6 else '近';li=sys.argv[7] if len(sys.argv)>7 else '新';sz=sys.argv[8] if len(sys.argv)>8 else '1280x800'
d=os.path.abspath(d);o=os.path.abspath(o);os.makedirs(o,exist_ok=True);nm=os.path.basename(d)
J=json.load(open(f'{d}/车.json'));P=J['点'];e=P['驾驶时眼睛_175'];L=abs(J['轮']['前轴'])+.85
f=lambda x,y,z:[round(x,3),round(y,3),round(z,3)]
S=[dict(n='前',eye=f(3.4,1.5,-L*2.35),to=f(0,.62,-.15),fov=46),dict(n='后',eye=f(-3.3,1.6,L*2.35),to=f(0,.66,.1),fov=46,steer=25),
dict(n='开',eye=f(4.6,1.6,.1),to=f(0,.72,-.02),fov=62,右=60),dict(n='内',eye=f(2.15,1.45,.75),to=f(.12,.78,-.22),fov=56,右=60),
dict(n='座',eye=e,to=f(e[0]-.12,e[1]-.32,e[2]-.95),fov=92),dict(n='台',eye=f(e[0]-.03,e[1],e[2]+.05),to=f(0,.60,-.30),fov=52),
dict(n='左',eye=f(-5,1.0,0),to=f(0,.7,0),fov=56,左=60,窗=1.),dict(n='窗',eye=f(2.6,1.4,-1.2),to=f(.5,.85,.1),fov=46,窗=1.),dict(n='后排',eye=f(0.05,1.2,-.35),to=f(0,.55,1.1),fov=92)]
if lv!='近':S=S[:4]+S[6:7]
V=dict(dir=d,pal=c,out=o,lv=lv,light='旧' if li=='旧' else '新',shots=S)
if li!='旧':V.update(sun_ref=[.15,.149,.067],sun_to=[1.2,1.05,.85])
if li=='夜':
    V['night']=1
    for s in S:s.update(lamp=1.)
for s in S:s['n']=f'{nm}_{lv}_{li}_{s["n"]}'
t=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False);json.dump(V,t,ensure_ascii=False);t.close()
r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1920x1200x24',gd,'--path',pj,'--audio-driver','Dummy','--rendering-method','gl_compatibility','--resolution',sz,'--script',os.path.join(os.path.dirname(os.path.abspath(__file__)),'拍车.gd'),'--',t.name],capture_output=True,text=True,timeout=170);os.unlink(t.name)
for l in (r.stdout+r.stderr).split('\n'):
    if ('error' in l.lower() or '拍好' in l) and 'audio' not in l.lower():print(l[:200])
