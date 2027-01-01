# 检查用：外面的地、房子方块、门，写成 json 给 t.gd
import json,sys,numpy as np,shapely as sh
from PIL import Image
nm,x0,y0,R=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]);D='/tmp/lv/data/'+nm;g={};sys.argv=['x',nm];exec(compile(open('/tmp/lv/plan.py').read().split("if __name__=='__main__'")[0],'plan','exec'),g)
xs=np.arange(x0-R,x0+R,.5);ys=np.arange(y0-R,y0+R,.5);X,Y=np.meshgrid(xs,ys);Z=g['after'](X,Y).reshape(X.shape);P=sh.points(X,Y);pv=g['onpav'](P.ravel()).reshape(X.shape)
J=json.load(open(D+'/整平.json'));cov=[sh.Polygon(o['外圈'],o.get('洞',[])) for k in('平台','车位','门口的地','人行道铺到墙脚') for o in J[k]];T=sh.STRtree(cov);h=np.zeros(X.size,bool);a,b=T.query(P.ravel(),'intersects');h[a]=True
Z=Z-.03-np.where(h.reshape(X.shape),.25,0)
H=json.load(open(D+'/房子轮廓.json'));hh=[dict(c=c,z=g['H'].get(int(i),g['H'].get(i,0)) ) for i,L in H.items() for c in L if np.hypot(*(np.mean(c,0)-[x0,y0]))<R]
json.dump(dict(x0=x0-R,y0=y0-R,n=len(xs),z=np.round(Z,3).ravel().tolist(),pv=pv.astype(int).ravel().tolist(),h=[dict(c=q['c'],z=float(q['z'])) for q in hh],gate=[q for q in J['大门'] if np.hypot(*(np.mean(q['柱子'],0)-[x0,y0]))<R]),open('/tmp/gdt/t.json','w'))
