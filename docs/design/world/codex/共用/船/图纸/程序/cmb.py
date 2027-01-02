# 里面那份和外面（去掉 里面_简）叠在一起看没接住的
import re
s=open('boatgap.py').read()
s=s.replace("ps=[p for p in ps if p.node!='过河的绳' and p.name not in('稻草丝','稻草')]","n0=len(ps);ps=ps+[q for q in load(f.replace('_里面',''))[0] if q.node!='里面_简'];n=n+'+外'")
s=s.replace("glob.glob(SRC+'/模型/*.glb')","glob.glob(SRC+'/模型/*_里面.glb')").replace("L=max(p.size.max() for p in ps);st=max(.006,L/1500)","st=.012")
open('_cmb.py','w').write(s)
