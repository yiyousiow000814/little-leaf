"""python3 shot.py 出.jpg 每行几张 名=地点:s,u,h>s,u,h,视角[,晚上][,太阳方向] … 放进测试项目拍照，只载入一次"""
import sys,subprocess,shutil,glob
from core import *
G_='工作目录/高速/gd/';o,n=sys.argv[1],sys.argv[2];C_=[];PL=[]
for a in sys.argv[3:]:
    nm,r=a.split('=');p,r=r.split(':');A,B=r.split('>');A=[float(v) for v in A.split(',')];B=B.split(',');v=[float(q) for q in B[:4]]
    P=lambda s,u,h:[float(xy(s,u)[0]),float(cz(s))+h,float(xy(s,u)[1])]
    q=dict(n='线_'+nm,a=P(*A),b=P(*v[:3]),fov=v[3]);_,t,nr=fr(A[0]);q['az']=float(np.degrees(math.atan2(t[0],-t[1]))-130)
    for z in B[4:]:
        if z in('晚上','傍晚','早上'):q['look']=z
        else:q['az']=float(z)
    C_.append(q);PL+=[p] if p not in PL else []
TU=[k for k in cfg.T if k!='零件' and any(math.hypot(cs((cfg.T[k]['a']+cfg.T[k]['b'])/2)[0]-q['a'][0],cs((cfg.T[k]['a']+cfg.T[k]['b'])/2)[1]-q['a'][2])<1300 for q in C_)]
json.dump(dict(places=PL,cams=C_,tunnels=[[k]+json.load(open(f'工作目录/高速/out/{k}/尺寸和位置.json'))['原点'] for k in TU]),open(G_+'cam.json','w'),ensure_ascii=False)
D=G_+'高速全线/';os.makedirs(D+'段',exist_ok=True)
def cp(a,b):
    if not os.path.exists(b) or open(a,'rb').read()!=open(b,'rb').read():shutil.copyfile(a,b)
ks=set()
for q in C_:
    for k in range(int(L//400)+1):
        c=cs(min(L,k*400+200));
        if math.hypot(c[0]-q['a'][0],c[1]-q['a'][2])<1700:ks.add(k)
for f in glob.glob(D+'段/段_*.glb'):
    if int(f[-7:-4]) not in ks:[os.path.exists(x) and os.remove(x) for x in(f,f+'.import')]
for k in ks:
    for e in('.glb','.bin','_碰撞.bin'):
        f=HERE+f'全线/段_{k:03d}{e}';os.path.exists(f) and cp(f,D+f'段/段_{k:03d}{e}')
ix=json.load(open(HERE+'全线/索引.json'));[cp(f,D+'段/'+os.path.basename(f)) for f in glob.glob(HERE+'全线/远_*.bin')];json.dump(ix,open(D+'段/索引.json','w'),ensure_ascii=False)
for f in('零件.glb','零件.json','植物.glb','路牌2.png'):cp(HERE+f,D+f)
for k in TU:
    S_='工作目录/高速/out/'+k+'/';Z_=G_+'高速隧道/'+k+'/';os.makedirs(Z_+'模型',exist_ok=True)
    for f in glob.glob(S_+'*.glb'):
        if not f.endswith('环境.glb'):cp(f,Z_+'模型/'+os.path.basename(f))
    for f in('碰撞.bin','草.bin','植物.bin','灯.json','尺寸和位置.json','牌子.png'):cp(S_+f,Z_+f)
GO='/opt/gd/Godot_v4.6.3-stable_linux.x86_64';os.chdir(G_)
subprocess.run(rf'timeout 200 {GO} --headless --path . --import > /tmp/imp.log 2>&1; grep -E "Parse Error|SHADER ERROR|SCRIPT ERROR" -A2 /tmp/imp.log | head -12; touch /tmp/t0_l; if grep -q "Parse Error" /tmp/imp.log; then exit 1; fi; timeout ${{TO:-170}} xvfb-run -a -s "-screen 0 1600x900x24" {GO} --path . --resolution 1600x900 --rendering-driver opengl3 res://环境/线测试.tscn > /tmp/run.log 2>&1; grep -E "ERROR" -A3 /tmp/run.log | grep -v -i "alsa\|status < 0\|audio" | head -12',shell=True)
bad=[q['n'] for q in C_ if not os.path.exists(f"图_{q['n']}.png") or os.path.getmtime(f"图_{q['n']}.png")<os.path.getmtime('/tmp/t0_l')]
if bad:print('照片没有更新',bad)
else:subprocess.run(['python3',MK+'/sheet.py',o,n]+[f"图_{q['n']}.png" for q in C_])
