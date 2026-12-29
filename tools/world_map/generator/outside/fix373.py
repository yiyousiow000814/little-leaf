import json,math,numpy as np,pickle
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from shapely.geometry import Point
g='/tmp/h/gamedata/';n=np.array(Image.open(g+'高度图_16位.png'));o=np.asarray(Image.open('/tmp/x/h371live.png'));B=pickle.load(open('/tmp/bt/w372.pkl','rb'))['blds'];G=[]
for i in(254,255):
    q=B[i]['g'];b=q.bounds
    for r in range(int(b[1]//6)-1,int(b[3]//6)+2):
        for c in range(int(b[0]//6)-1,int(b[2]//6)+2):
            if q.distance(Point(c*6+3,r*6+3))<4.5 and int(o[r,c])!=int(n[r,c]): G.append([r,c,int(n[r,c]),int(o[r,c])])
for r,c,a,b in G: n[r,c]=b
D=json.load(open(g+'道路高度.json'));R=D['道路'];W=[]
def put(i,k,z): p=R[i]['线形'][k];W.append([i,k,p[0],p[1],p[2],round(z,2)]);p[2]=round(z,2)
q={k:(b,a) for i,k,x,y,b,a in json.load(open('/tmp/h/road372.json')) if i==1364}
for k,(b,a) in q.items(): put(1364,k,b+(a-b)*1.3/2.6)
print([p for p in R[1364]['线形']][:4],R[1364]['线形'][-3:],R[1362]['线形'][-3:]);k=len(R[1362]['线形'])-1;put(1362,k,16.7) if abs(R[1362]['线形'][k][1]-11618)<1 else print('other end')
A=[a for a in json.load(open('/tmp/h/add363.json')) if a[0] in(1362,1364)];print('added points',A)
json.dump(G,open('/tmp/h/ground373.json','w'));json.dump(W,open('/tmp/h/road373.json','w'));print(len(G),W)
Image.fromarray(n).save(g+'高度图_16位.png');json.dump(D,open(g+'道路高度.json','w'),ensure_ascii=False,separators=(',',':'))
