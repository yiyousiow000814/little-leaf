# 每辆车的成品夹减面、补法线：python3 减面全部.py 进（车的总夹） 出 [车名…]；只印一行一份。先在这个夹里 npm install meshoptimizer（node 20 以上）
import os,sys,shutil,subprocess,glob,json
I,O=sys.argv[1:3];N=sys.argv[3:] or sorted(os.listdir(I));H=os.path.dirname(os.path.abspath(__file__));os.makedirs(O,exist_ok=True);P=[]
def go(a,b,t,k=2.5):P.append(subprocess.Popen(['node',H+'/减面.mjs',a,b,str(t),str(k)],cwd=H))
def wait(n):
    while len([p for p in P if p.poll() is None])>=n:P[0].wait() if P[0].poll() is None else P.pop(0)
for n in N:
    s,d=f'{I}/{n}',f'{O}/{n}'
    if os.path.isdir(d):shutil.rmtree(d)
    shutil.copytree(s,d);hd=glob.glob(s+'/车头_*')
    for l,t,h in(('近',0,0),('中',34800 if hd else 40000,5000),('远',6400 if hd else 9700,3300)):
        wait(3);go(f'{s}/车_{l}.glb',f'{d}/车_{l}.glb',t)
        for f in hd:
            if f.endswith(f'_{l}.glb'):wait(3);go(f,f'{d}/{os.path.basename(f)}',h)
wait(1)
