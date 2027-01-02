# 小叶车站第一步：算出形状，存成 leafout/M.pkl，再写碰撞和点位。python3 leafgeo.py（约两分钟）
import sys,os,io,json,struct,re,math,pickle;sys.path.insert(0,'/tmp/t');LO_='/tmp/t/leafout';OUTD=LO_+'/m'
for q in('m','动','m3'):os.makedirs(f'{LO_}/{q}',exist_ok=True)
import lkit as _lk
_lk.TMODE=os.environ.get('TM','game');RLOG=[];_ir0=_lk.irail
def _irl(m,path,h=1.10,*a,**k):RLOG.append(([[float(v) for v in p] for p in path],h));return _ir0(m,path,h,*a,**k)
_lk.irail=_irl
_src=open('/tmp/t/leafst.py').read();_tb=_src[_src.index('# 时刻表和路线图'):_src.index('for L_ in(SIGNS,CLOCKS)')]
exec(compile((_src.split("track(8.0,-1.10")[0]+'\n'+_tb).replace('def gate(x,z0,z1,y,m=None):\n','def gate(x,z0,z1,y,m=None):\n    RLOG.append(([[x,float(y(x,z0)),z0],[x,float(y(x,z1)),z1]],1.1))\n'),'leafst','exec'))
exec(compile(open('/tmp/t/leafwalk.py').read(),'leafwalk','exec'))
if _lk.TMODE=='far':
    for k in M:
        if M[k].v:v,*r=M[k].arrays();M[k].v=[warp(v)]
    pickle.dump({k:x for k,x in M.items() if '_tiles' in k or 'tile' in k},open(LO_+'/M_far.pkl','wb'));sys.exit()
_ed=mesh('stones')
for a in((8.0,-1.10,-58,90,1),(-8.55,-.80,-58,90,2),(-19.0,-.80,-58,54,3)):track(*a)
_rs=mesh('railsh')          # 栏杆的影子：只投扶手、下横条和柱子，竖条太细会碎成点
for path,h in RLOG:
    for a,b in zip(path,path[1:]):
        a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a)
        if L<.05:continue
        for e,w in((h-.03,.07),(.12,.04)):_rs.beam(a+[0,e,0],b+[0,e,0],w,w,WHITE,0.,0.)
        k=max(1,round(np.linalg.norm((b-a)*[1,0,1])/1.9))
        for i in range(k+1):p=a+(b-a)*i/k;_rs.beam(p,p+[0,h,0],.06,.06,WHITE,0.,0.,up=(1,0,0))
q4=lambda a,b,lo,hi:[(a,lo),(b,lo),(b,hi),(a,hi)]
ZW=lambda a,b,lo,hi,z,o:([[float(-z),float(y),float(x)] for x,y in q4(a,b,lo,hi)],[-o,0,0]);XW=lambda a,b,lo,hi,x,o:([[float(-z),float(y),float(x)] for z,y in q4(a,b,lo,hi)],[0,0,o])
W_=[ZW(c-.75,c+.75,F1+.8,F1+3.2,z0_,-1) for c in N1 if 9<abs(c)<HX-1.2 and not -15<c<-12]+[ZW(c-.75,c+.75,F1+.8,F1+3.2,z1_,1) for c in N1 if 9<abs(c)<HX-1.2]+[XW(HZ0+s-.75,HZ0+s+.75,F1+.8,F1+3.2,x_,o) for x_,o in((a0,-1),(HX-LIN,1)) for s in(2.6,6.5,10.4)]
W_+=[ZW(a,b,c,d,Z2-LIN,1) for a,b,c,d in FW]+[ZW(-1.6,1.6,F1,F1+3.2,Z2-LIN,1),ZW(*BO,F1,F1+3.,z0_,-1)]+[ZW(a,a+2.8,F1+4.1,F1+(7.9 if a==-1.4 else 6.8),z,o) for z,o in((z0_,-1),(Z2-LIN,1)) for a in(-4.2,-1.4,1.4)]
W_+=[ZW(a,b,F1,c,EZ0,-1) for a,b,c in DO]+[XW(EZ0+1.25,EZ1-1.25,F1+.55,F1+2.95,x_,o) for x_,o in((EX0,-1),(EX1,1))]
g=dict(DOT=None)
MV={k:x for k,x in M.items()}
keep={k:globals()[k] for k in('SIGNS','CLOCKS','SIGN3','PIERS','RLOG')}
def jl(x):return json.loads(json.dumps(x,default=lambda o:o.tolist() if hasattr(o,'tolist') else float(o)))
out={}
for k,x in M.items():
    if x.v and k!='stones':v,n,c,uv,kd=x.arrays();out[k]=(x.shade,*[np.asarray(a,'f4') for a in(warp(v),n,c,uv,kd)])
pickle.dump(dict(M=out,win=W_,lmove={k:[float(a) for a in v] for k,v in LMOVE.items()},**jl(keep)),open(LO_+'/M.pkl','wb'),-1)
P_=open('/tmp/t/pack_leaf.py').read();P_=P_.split("LM_=sorted(")[0]
exec(compile(P_,'pack_leaf','exec'))
js=json.load(open(LO_+'/signs.json'));js['sign3']=[[t,*pt(x,y,z),a,h,c] for t,x,y,z,a,h,c in SIGN3];json.dump(js,open(LO_+'/signs.json','w'),ensure_ascii=False)
