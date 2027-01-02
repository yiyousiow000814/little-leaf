# 小叶车站零件 -> glb：python3 glb_leaf.py 输出文件夹。原点 X 9333，高 65.10，Z 7115；+X 东，+Z 南
import sys,os,io,json,struct,re,math;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True)
sys.path.insert(0,'/tmp/t')
import lkit as _lk
_lk.TMODE=os.environ.get('TM','game')
RLOG=[];_ir0=_lk.irail
def _irl(m,path,h=1.10,*a,**k):RLOG.append(([[float(v) for v in p] for p in path],h));return _ir0(m,path,h,*a,**k)
_lk.irail=_irl
_src=open('/tmp/t/leafst.py').read();_tb=_src[_src.index('# 时刻表和路线图'):_src.index('for L_ in(SIGNS,CLOCKS)')]
exec(compile(('_WL=[]\n'+_src.split("track(8.0,-1.10")[0]+'\n'+_tb).replace('def wallrow(','_w0=win\ndef win(m,g,P,d,o,k,*a):\n    p=P((k[0]+k[1])/2,k[2],0.);_WL.append([float(x) for x in p]+[list(map(float,o)),k[1]-k[0],k[3]-k[2],bool(a and a[0])]);return _w0(m,g,P,d,o,k,*a)\ndef wallrow(',1).replace('def gate(x,z0,z1,y,m=None):\n','def gate(x,z0,z1,y,m=None):\n    RLOG.append(([[x,float(y(x,z0)),z0],[x,float(y(x,z1)),z1]],1.1))\n'),'leafst','exec'))
_ed=mesh('stones')
for a in((8.0,-1.10,-58,90,1),(-8.55,-.80,-58,90,2),(-19.0,-.80,-58,54,3)):track(*a)
import json;json.dump(_WL,open('/tmp/t/winlist.json','w'));print(len(_WL))
