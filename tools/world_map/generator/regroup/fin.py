import numpy as np,shapely,pickle,json
from PIL import Image
from shapely.geometry import box,Point
from shapely.affinity import translate
z=np.load('trees.npz');n=z['n'];k=z['new'];R=pickle.load(open('g.pkl','rb'));T=shapely.STRtree(shapely.points(n[k,:2]))
bad=set()
for G,d in(([g for g,p in R['线状物'] if p['kind'] in('fence','lowwall','whitewall','mudwall','hedge')],.5),([g for g,p in R['小物件'] if p['kind'] not in('tuft','rock','stone','bush','blooms','rocks','pebbles')],1.2)):bad|=set(T.query(np.array(G,dtype=object),predicate='dwithin',distance=d)[1].tolist())
im=np.array(Image.open('veg_new.png').convert('RGB'))
for i in bad:x,y=n[k][i][:2];im[int(y/6),int(x/6),0]=0
Image.fromarray(im).save('veg_new.png');print('cleared',len(bad))
