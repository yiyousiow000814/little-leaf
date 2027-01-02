# 绿洲车站第一步：算出形状，存成 oasout/M.pkl。python3 oasgeo.py
import sys,os,io,json,math,pickle,numpy as np;sys.path.insert(0,'/tmp/t');LO_='/tmp/t/oasout'
for q in('m','动'):os.makedirs(f'{LO_}/{q}',exist_ok=True)
os.system('cd /tmp/t && python3 mkoas.py')
exec(compile(open('/tmp/t/oasst.py').read(),'oasst','exec'))
OUTD=LO_;_s=open('仓库/docs/design/world/codex/沙漠绿洲/绿洲车站/程序/oasglb.py').read()
_s=_s[:_s.index('json.dump(dict(说明=')];_s=_s.replace('#e6d0a4','#e3d4b4').replace('#e3cb9e','#e1d0ae').replace('#ecd9b0','#ead9b8');exec(compile(_s,'oasglb','exec'))          # 院子和广场的地面
print({k:sum(len(v) for v in x.v)//3 for k,x in M.items() if x.v})
# 栏杆的影子：只投扶手、下横条和柱子
_rs=mesh('railsh')
for path,h in RLOG:
    for a,b in zip(path,path[1:]):
        a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a)
        if L<.05:continue
        for e,w in((h-.03,.07),(.12,.04)):_rs.beam(a+[0,e,0],b+[0,e,0],w,w,WHITE,0.,0.)
        k=max(1,round(np.linalg.norm((b-a)*[1,0,1])/1.9))
        for i in range(k+1):p=a+(b-a)*i/k;_rs.beam(p,p+[0,h,0],.06,.06,WHITE,0.,0.,up=(1,0,0))
# 进光的洞：窗和门
W_=[]
for s in(1,-1):
    X=lambda x:-s*x
    for c,w,t,y in((12.2,1.25,2.2,.95),(17.,1.9,3.1,0),(21.8,1.25,2.2,.95)):
        for z,o in((12.58,1),(1.42,-1)):W_.append(([[X(c-w/2),y,-z],[X(c+w/2),y,-z],[X(c+w/2),y+t-.2,-z],[X(c-w/2),y+t-.2,-z]],[0,0,-o]))
    for x,o,H in((24.58,1,((4.,1.1,2.1,.95),(10.,1.1,2.1,.95))),(9.42,-1,((10.6,1.7,2.9,0),)+(((4.25,2.,3.,0),) if s>0 else ()))):
        for c,w,t,y in H:W_.append(([[X(x),y,-(c-w/2)],[X(x),y,-(c+w/2)],[X(x),y+t-.2,-(c+w/2)],[X(x),y+t-.2,-(c-w/2)]],[-s*o,0,0]))
# 洗手间进光：天花的星星洞、门、窗
for x0,x1,z0,z1 in((35.3,38.7,20.05,20.55),(35.5,36.4,18.35,18.85),(37.4,37.7,18.5,18.8),(38.5,38.8,18.5,18.8)):W_.append(([[x0,UPY+2.50,-z0],[x1,UPY+2.50,-z0],[x1,UPY+2.50,-z1],[x0,UPY+2.50,-z1]],[0,1,0]))
for c,w,y0,y1,z,o in((-38.3,.55,UPY+.4,UPY+1.5,21.06,1),(-35.7,.7,UPY+1.2,UPY+2.0,21.06,1),(-35.7,.7,UPY+1.3,UPY+2.3,17.74,-1)):W_.append(([[-c-w/2,y0,-z],[-c+w/2,y0,-z],[-c+w/2,y1,-z],[-c-w/2,y1,-z]],[0,0,-o]))
out={}
for k,x in M.items():
    if x.v and k not in('dots','yring','stones'):out[k]=(x.shade,*[np.asarray(a,'f4') for a in x.arrays()])
pickle.dump(dict(M=out,win=W_,lmove={k:[float(a) for a in v] for k,v in LMOVE.items()}),open(LO_+'/M.pkl','wb'),-1)
js=lambda o:o.tolist() if hasattr(o,'tolist') else float(o)
json.dump(dict(SIGNS=SIGNS,CLOCKS=CLOCKS,SIGN3=SIGN3,RLOG=RLOG),open(LO_+'/keep.json','w'),ensure_ascii=False,default=js)
exec(open('/tmp/t/pack_oas.py').read())
if not os.path.exists(LO_+'/palms.pkl'):
    R=[]
    for i,h in enumerate((6.4,5.4,7.2,6.0)):
        M.clear();WD=mesh('wood');palm(0.,0.,0.,h,i*7+1,1.);R.append([np.concatenate([np.asarray(q.arrays()[j],'f4') for q in M.values() if q.v]) for j in range(3)])
    pickle.dump(R,open(LO_+'/palms.pkl','wb'))
