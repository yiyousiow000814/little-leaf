# 通用出房子模型：HID=11090 python3 mkxh.py 生成 xh.py，再 HID=11090 python3 xh.py
L=open('/tmp/w/h82x.py').read().split('\n')
i=[k for k,l in enumerate(L) if l.startswith("exec(open('/tmp/w/items.py')")][0]
s='\n'.join(L[:i])+'\n'
def r(a,b):
    global s
    assert a in s,a[:80];s=s.replace(a,b)
# 离村子很远的房子：旁边没有别的房子，借村子中间的位置，只为了让程序跑得过去，不影响这一家的模型
r("src=src.replace('L,G=base.load(TOWN)','L,G=base.load(TOWN)')","if HID==13607:src=src.replace('x=A[:,0]-(EYE[0]-CEN[0]);y=-(A[:,2]-(EYE[1]-CEN[1]))','x=A[:,0]-(7293.-CEN[0]);y=-(A[:,2]-(8520.-CEN[1]))')")
import re
s=s.replace("VW_=os.environ.get('VW','A')","HID=int(os.environ['HID']);VW_='A'",1)
s=re.sub(r"\nEYE,DIR,EYEY,ATH,FOV=\{.*?\n","\n_b=[b for b in json.load(open('/tmp/mq/麦丘村.json')) if b['编号']==HID][0]['位置'];EYE=tuple(np.array(_b['门面正中'])-np.array(_b['往屋里'])*6);DIR=(_b['往屋里'][0],-_b['往屋里'][1]);EYEY,ATH,FOV=_b['一楼地板海拔']+1.65,1.6,50\n",s,count=1)
r("**({'高':2.50} if b['编号']==11082 else {})","**({'高':2.50} if b['编号']==HID else {})")
r('_r("if not vis:","if False:")','''_r("if not vis:","if bk and ((f=='E' and x1==-hw) or (f=='W' and x0==hw)):continue\\\\n            if False:")
_r("            else:\\\\n                cutwall('wall',LW,-1.2,zt,ops","            elif i==HID and STONEH:stonewall(f,bk,LW,e_,r_,ops,ws,ds,t,top)\\\\n            else:\\\\n                cutwall('wall',LW,-1.2,zt,ops")
_r("for k in range(st):box((w+.55","for k in range(0 if i==HID else st):box((w+.55")
_r("if E.get('门罩'):","if E.get('门罩') and i!=HID:")
_r("for j in range(m):put((winB if fog else winA)(","for j in range(m):(CFG['开窗画法'] if i==HID and f=='S' and CFG.get('开着的窗') and abs(c-CFG['开着的窗'][0])<.01 else put)((winB if fog else winA)(")
_r("gab and i%3!=1 and","gab and TIMBER and")
_r("x0_,x1_,h0,h1=doorA(","x0_,x1_,h0,h1=(doorG if i==HID else doorA)(")''')
r('_r("x0_,x1_,h0,h1=doorA(','_r("shop=f==\'S\' and bk==0 and","shop=i!=HID and f==\'S\' and bk==0 and");_r("cutwall(\'wall\',LW,-1.2,zt,ops,wcol,\'plaster\'","cutwall(\'wall\',LW,CFG.get(\'墙脚\',-1.2),zt,ops,wcol,\'plaster\'");_r("(s*(hw+.07),.14,-.9)","(s*(hw+.07),.14,YD+.02)")\n_r("x0_,x1_,h0,h1=doorA(')
s=s.replace("z0=-.90\\n","z0=CFG.get('石脚底',-.90)\\n") if 0 else s
k=s.index('_r("    ht=h-.32');e=s.index("exec(_t)",k);s=s[:k]+s[e:]   # 门扇自己做
s=s.replace('        z0=-.90\n',"        z0=CFG.get('石脚底',-.90)\n");s=s.replace('exec(_t)','CFG=dict(石墙=False,木架=False);exec(_t)',1) if 0 else s
open('/tmp/w/xh.py','w').write(s+open('/tmp/w/xh_body.py').read())
