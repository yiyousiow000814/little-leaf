# 四等星 on the stage of 银河大街 30 (user, 2026-12-28 01:14): four stand-up figures, five flags on lamp posts, five window posters
import json,math
from shapely.geometry import Point,LineString,Polygon
_D7=json.load(open('/tmp/h/idols327.json'));_C7={'微微':'#f0a3b8','安可':'#ef9a4c','弯弯':'#3f5288','阿拍':'#3fa79b','四种果子':'#e9c46a'}
_b7=next(b for b in BL if any(d[2]=='四等星的小舞台' for d in b.get('deco',[])))
def _bar7(a,b,w):
    n=math.dist(a,b);u=((b[1]-a[1])/n*w/2,-(b[0]-a[0])/n*w/2);return [[round(a[0]+u[0],2),round(a[1]+u[1],2)],[round(b[0]+u[0],2),round(b[1]+u[1],2)],[round(b[0]-u[0],2),round(b[1]-u[1],2)],[round(a[0]-u[0],2),round(a[1]-u[1],2)]]
_n7=0
for t in _D7['东西']:
    c=_C7.get(t['名字'].split()[-1])
    if '立牌' in t['名字']: x,y=t['位置'];h=t['宽']/2*.7071;P=_bar7((x-h,y+h),(x+h,y-h),.16)
    elif '两端' in t: P=_bar7(*t['两端'],.14)
    else: continue
    _b7['deco'].append(['p',P,'四等星的'+t['名字'].split()[0],t['顶'],c]);_n7+=1
    if '灯杆' in t:
        q=t['灯杆']
        if not any(p[0]=='lamp' and math.dist(p[1:3],q)<1.5 for p in PT): PT.append(('lamp',*q,0,1))
print('327 pieces of 四等星',_n7)
