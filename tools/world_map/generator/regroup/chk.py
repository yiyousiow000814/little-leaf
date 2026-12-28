import pickle,json,numpy as np,shapely,wild
from shapely.geometry import LineString
from lookv import A,N,tr
B=(0,0,28000,17600);o=tr(A,B,0);n=tr(N,B,.85)
so={(round(x,2),round(y,2)) for x,y in o[:,:2]};new=np.array([ (round(x,2),round(y,2)) not in so for x,y in n[:,:2]]);print('trees now',len(o),'after',len(n),'new spots',new.sum(),'taken away',len(o)-(~new).sum())
np.savez('trees.npz',o=o,n=n,new=new)
R=pickle.load(open('g.pkl','rb'));pt=shapely.points(n[new,:2]);op=shapely.points(o[:,:2]);T=shapely.STRtree(pt);TO=shapely.STRtree(op);rd=n[new,2]
def c(name,G,d=0):
    G=np.array(G,dtype=object);q=lambda T:len(np.unique(T.query(G,predicate='dwithin',distance=d)[1]));print(f'{name} <= {d} m: new {q(T)} | all old {q(TO)}')
br=[g for g,p in R['桥和隧道'] if p['kind']=='tunnel']
c('roads+0.5',[g.buffer(p['width']/2,quad_segs=2) for g,p in R['道路'] if p['kind']!='ghost'],.5)
c('houses',[g for g,p in R['房子']],3);c('rail',[g for g,p in R['铁路']],6)
c('fields/yards/water',[g for g,p in R['地块'] if p['kind'] not in('green','pasture','graze','knoll','longgrass','urban','turf','vegbed','spot')],0)
c('rivers lakes',[g for g,p in R['水面']],0);c('brooks',[g for g,p in R['线状物'] if p['kind']=='brook'],2);c('walls fences',[g for g,p in R['线状物'] if p['kind'] in('fence','lowwall','whitewall','mudwall','hedge')],.5)
c('pipes',[LineString(p['线']) for p in json.load(open('/tmp/h/gamedata/地下管线.json'))['管线'] if len(p['线'])>1],2)
c('things',[g for g,p in R['小物件'] if p['kind'] not in('tuft','rock','stone','bush','blooms','rocks','pebbles')],1.2);c('hv',[g for g,p in R['线状物'] if p['kind'] in('hv','lift')],4)
c('sea',[],0) if 0 else None
land=[g for g,p in R['海岸线']];q=np.unique(T.query(np.array(land,dtype=object),predicate='intersects')[1]);print('new not on land',len(pt)-len(q))
