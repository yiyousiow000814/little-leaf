"""给地图用：老地面、老路拿掉的范围，接边的高度，树要重新站的高度。python3 site_.py"""
from lay import *
from shapely.geometry import LineString as LS,Point
import shapely as sh
ss=np.arange(-20,LEN+20.1,1.);PATCH=LS(at(ss)[0][:,:2]).buffer(34,cap_style=2).buffer(0)
v=np.fromfile(OUT+'盖土点.bin',np.float32).reshape(-1,3);k=cKDTree(v[:,[0,2]]);H=lambda x,y:float(np.median(v[k.query((x-OX,y-OZ),3)[1],1]))
e=sh.get_coordinates(sh.segmentize(PATCH.exterior,1.5))
q=LS(at(np.arange(0,LEN+.1,1.))[0][:,:2]).buffer(RH+3.6,cap_style=2)
T=[]
for r in json.load(open('/home/user/m/trees.json')):
    x,y=float(r['x']),float(r['y'])
    if not PATCH.contains(Point(x,y)):continue
    s,x_,_=sx(x,y);s,x_=s[0],abs(x_[0]);bad=(s<0 or s>LEN) and x_<11 or -14<s<5 and x_<19 or LEN-5<s<LEN+14 and x_<19
    T.append(dict(x=x,y=y,拿掉=True) if bad else dict(x=x,y=y,新高度=round(H(x,y),2)))
R=lambda a:[[round(float(c),3) for c in p] for p in a]
d=dict(说明='坐标是地图 x、y，高度是海拔',老地面让开=R(e),接边的高度=[round(H(x,y),2) for x,y in e],老路和老洞拿掉=R(sh.get_coordinates(q.exterior)),树=T)
json.dump(d,open(OUT+'地图要让开的.json','w'),ensure_ascii=False);print(len(e),len(T),sum('拿掉' in t for t in T))
