import pickle,json,math,numpy as np
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from shapely.geometry import Point,LineString
H=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png')).astype(float)/50-200;hz=lambda x,y:round(H[int(y//6),int(x//6)],1)
W=pickle.load(open('/tmp/bt/w371.pkl','rb'));B=W['blds'];F=json.load(open('/tmp/h/gamedata/房子高度.json'))['房子']
R=json.load(open('/tmp/h/gamedata/道路高度.json'));R=R.get('道路',R) if isinstance(R,dict) else R
def grid(x0,x1,y0,y1,s=12):
    print('      ',*[f'{x:6d}' for x in range(x0,x1,s)])
    for y in range(y0,y1,s): print(y,*[f'{hz(x,y):6.1f}' for x in range(x0,x1,s)])
def roads(x,y,r):
    for i,q in enumerate(R):
        P=[p for p in q['线形'] if math.dist(p[:2],(x,y))<r]
        if P: print(' road',i,q.get('名字'),q['种类'],q.get('宽'),[tuple(round(v,1) for v in p) for p in P][:14],[g for g in q['分段'] if g['位置']!='地面'][:3])
def houses(x,y,r):
    for i,b in enumerate(B):
        if b['g'].distance(Point(x,y))<r: print(' house',i,b.get('n') or b.get('use'),'floor',F[i][1],'g',hz(*b['g'].centroid.coords[0]),[round(v) for v in b['g'].bounds],b.get('door') and [round(float(v)) for v in b['door'][:2]])
if __name__=='__main__':
    print('2381');grid(22690,22790,7090,7270);roads(22725,7180,95);houses(22734,7140,30)
    print('259');grid(22910,23070,6980,7100);roads(22975,7045,35);houses(22959,7039,38)
    print('11341');grid(12210,12330,6660,6760);roads(12255,6720,40);houses(12251,6713,42)
    print('17313');grid(11440,11520,3300,3380);roads(11462,3330,28);houses(11477,3329,25)
