# nothing stands in the way of people at the ends of a zebra
import pickle as _p
_d=[(q[0],q[1],q[2]) for q in _p.load(open('/tmp/bt/ttree.pkl','rb'))]+[('ginkgo',25401.32,10463.146),('ginkgo',25400.157,10463.697),('round',25396.86,10463.019),('round',16013,13184)]
n0=len(PT);PT[:]=[t for t in PT if not any(t[0]==k and abs(t[1]-x)<.6 and abs(t[2]-y)<.6 for k,x,y in _d)];print('out of the way',n0-len(PT))
