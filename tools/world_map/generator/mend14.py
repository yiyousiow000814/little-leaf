# single faults of the water found when the last version was checked again (487, 582). exec'd at the end of waterjoin.py 
import pickle,math
W=pickle.load(open('/tmp/h/world.pkl','rb'))
def _m14():
    n=0
    for a in list(W['areas']):
        if a['k']!='water' or not a.get('brook') or a['g'].area>220: continue
        c=a['g'].centroid
        if math.dist((c.x,c.y),(14313,10633))<14:           # two branches round a tiny island become one mouth
            g=a['g'].buffer(3.5).buffer(-3.3);a['g']=g if g.geom_type=='Polygon' else a['g'];n+=1
        elif math.dist((c.x,c.y),(3342,1839))<16: W['areas'].remove(a);n+=1     # a blunt piece of an old bed beside the bridge
    print('mend14',n)
_m14()
pickle.dump(W,open('/tmp/h/world.pkl','wb'))
