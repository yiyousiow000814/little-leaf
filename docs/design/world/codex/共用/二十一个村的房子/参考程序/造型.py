# 照数字直接做出房子的外观模型（GLB），不用 Blender，只要 Python 和 numpy
# python3 造型.py 村名            → 整个村，每栋一个 GLB，放在 模型/村名/编号.glb
# python3 造型.py 村名 编号 编号   → 只做这几栋
# 模型原点：门面正中、一楼地板。+X 往右（站在街上看），+Y 往上，+Z 往街。材料名字就是颜色表里的代号
import sys,json,os,types,math
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import wk,zaoxing as Z
def build(J,ids=None):
    HS=J['房子'];C=types.SimpleNamespace(DRAW=getattr(Z,J['造型']),RUIN=[J['塌的小棚']]);E=dict(Fr=wk.Fr,dc=lambda *a:1.,NIGHT=False,C=C,HS=HS,lamp=lambda *a:0,ball=wk.ball,cyl=wk.cyl,face=wk.face);by={}
    for q in HS:by.setdefault(q['id'],[]).append(q)
    for i,A in by.items():
        if ids and i not in ids:continue
        wk.reset();m=next(q for q in A if q['main'])
        for q in A:
            it=iter(q['ok']);r=dict(q,ask=lambda *a,it=it:next(it)=='1');Z.house(E,r)
        a=m['a'];o=(m['x']-math.sin(a)*m['d']/2,m['y']+math.cos(a)*m['d']/2);c,s=math.cos(a),math.sin(a)      # 转到自己的坐标
        for k,F in wk.M.items():wk.M[k]=[[((x-o[0])*c+(y-o[1])*s,-(x-o[0])*s+(y-o[1])*c,z-m['zf']) for x,y,z in f] for f in F]
        yield i
if __name__=='__main__':
    v=sys.argv[1];J=json.load(open(f'{D}/../造型输入/{v}.json'));os.makedirs(f'模型/{v}',exist_ok=True);n=0
    for i in build(J,set(map(int,sys.argv[2:]))):wk.glb(f'模型/{v}/{i}.glb',J['颜色']);n+=1
    print(v,n,'栋')
