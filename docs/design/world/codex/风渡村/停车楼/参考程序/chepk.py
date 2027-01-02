# 两座停车楼的模型：python3 chepk.py（放在 wk.py、zaoxing.py、che.py 旁边）
import sys,json,os,types
sys.path[:0]=['/tmp/t/ref',os.path.dirname(os.path.abspath(__file__))]
import wk,che,zaoxing as Z
C=dict(json.load(open('/tmp/t/fn.json'))['风渡村']['col']) if os.path.exists('/tmp/t/fn.json') else json.load(open('颜色.json'))
O=sys.argv[1];os.makedirs(O,exist_ok=True);a,b=che.spec()
P={o['编号']:o for o in json.load(open('/tmp/t/out/风渡村.json')) if o['编号'] in(17277,17297)}
for s,fn,w,d in((a,che.deck,24.8,44.8),(b,che.tower,8.0,8.4)):
    wk.reset();E=dict(Fr=wk.Fr,NIGHT=False,ball=wk.ball,cyl=wk.cyl,face=wk.face);c=types.SimpleNamespace(near=True,NI=False);fn(E,wk.Fr(0,-d/2,0,0),w,d,{},c,cars=False);C.setdefault('inn_','#e6c79a');wk.glb(f"{O}/{s['编号']}.glb",C)
    s={'编号':s['编号'],'位置':P[s['编号']]['位置'],**s};json.dump(s,open(f"{O}/{s['编号']}_{s['名'][-3:]}.json",'w'),ensure_ascii=False,indent=1);print(s['编号'],os.path.getsize(f"{O}/{s['编号']}.glb"),sum(map(len,wk.M.values())),[k for k in wk.M if k not in C])
json.dump(C,open(O+'/颜色.json','w'),ensure_ascii=False)
