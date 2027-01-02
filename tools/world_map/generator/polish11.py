# 眠风分拣场 burns what is left over and pipes the hot water to a bathhouse on the ring road (exec'd in build2.py after _snap('net'); python3 polish11.py patches the saved worlds)
import math
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from shapely import affinity
def _r11(x,y,w,h,a=0): return affinity.rotate(Polygon([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]),a,origin=(x,y),use_radians=True)
def _soft(P): return Polygon(P).buffer(5).buffer(-10).buffer(5)
def _bl11(ps,k,n,use,h=1): blds.append(dict(parts=[tuple(p) for p in ps],k=k,n=n,a=None,h=h,g=unary_union([_r11(*p[:5]) for p in ps]),use=use,public=1))
def polish11():
    global blds,areas,pts,lines,pois,labels,roads
    yard=next(a for a in areas if a['k']=='yard' and a['g'].distance(Point(25775,7750))<1);ext=_soft([(25737,7652),(25815,7654),(25815,7706),(25735,7706)]);yard['g']=unary_union([yard['g'],ext]).buffer(3).buffer(-3)
    bath=_soft([(25781,7566),(25843,7567),(25842,7611),(25780,7611)]);way=LineString([(25793,7668),(25793,7650),(25798,7628),(25800,7606)])
    clear=unary_union([ext.buffer(3),bath.buffer(4),way.buffer(3),LineString([(25835,7588),(25856,7588)]).buffer(5)])
    keep=[p for p in pts if not(25700<p[1]<25880 and 7540<p[2]<7705 and clear.contains(Point(p[1],p[2])) and p[0] not in('gtruck','skip_g','skip_b','skip_y','skip_r'))];n=len(pts)-len(keep);pts[:]=keep
    # fence: goes round the new part
    for l in lines:
        if l['k']=='fence' and l['l'].distance(Point(25775,7692.5))<2: l['l']=LineString([(25820,7757),(25818,7811),(25724,7808),(25727,7691),(25734,7691),(25735,7650),(25788,7651)])
        elif l['k']=='fence' and l['l'].distance(Point(25821,7720))<2: l['l']=LineString([(25798,7651),(25817,7652),(25817,7694),(25822,7694),(25820,7748)])
    _bl11([(25764,7675,26,15,.03,'gable','#8a5f4c'),(25782,7675.6,10,11,.03,'flat','#a39a8c')],'factory','焚烧间','修不了、也不能回收的东西在这里烧掉。炉子要够热，烟要先洗过才出烟囱',2)
    _bl11([(25796,7678,9,9,.03,'flat','#7f97a0')],'house','热水房','炉子的热气在这里把水烧热，送去余温澡堂',1)
    pts.extend([('chimney',25757,7661,0,1.7),('steam',25757.6,7657.6,0,1.3),('watertank',25806,7666,0,1),('watertank',25806,7673,0,1),('barrow',25773,7687,.4,1),('skip_r',25752,7688,1.57,1)])
    roads.append(dict(c='path',n=None,l=LineString([(25779,7718),(25778.4,7705),(25776,7695),(25770,7688)]),w=5,br=[],tn=[],bt=[]))
    lines.append(dict(k='pipe',l=way));labels.extend([dict(c='part',t='焚烧间',x=25764,y=7675),dict(c='part',t='热水房',x=25796,y=7684),dict(c='part',t='烟囱',x=25748,y=7659),dict(c='part',t='热水管',x=25806,y=7634)])
    # the bathhouse
    areas.append(dict(k='gravelc',g=bath,a=0));_bl11([(25805,7597,30,14,0,'hip','#5b6b73'),(25795,7584,11,14,0,'gable','#6f7f86')],'machiya','余温澡堂','男汤和女汤各一边，中间是收钱的台子',2)
    areas.append(dict(k='hotspring',g=Polygon([(25786+6*math.cos(t)*(1+.1*math.sin(2*t)),7600+4*math.sin(t)) for t in [i*.3 for i in range(21)]]).buffer(0)))
    lines.append(dict(k='wall2',l=LineString([(25791,7608),(25779,7608),(25779,7592),(25789,7592)])))
    pts.extend([('steam',25786,7600,0,.8),('chimney',25817,7600,0,.8),('steam',25817.4,7597.6,0,.8),('bench',25815,7585,0,1),('bench',25821,7585,0,1),('vending',25811.5,7587.6,0,1),('lantern',25809,7587,0,1),('lantern',25800.5,7576,0,1),('bike',25828,7599,0,1),('bike',25829.6,7599,0,1),('bike',25831.2,7599,0,1),('linen',25795,7571.6,0,1),('car',25835,7571.5,1.57,1),('car',25835,7576,1.57,1),('pine',25778,7569,0,1.1),('pine',25778,7580,0,1),('redmaple',25836,7608,0,1.1),('redmaple',25842,7613,0,1),('bs_pole',25861.4,7580,0,1)])
    roads.append(dict(c='rural',n=None,l=LineString([(25855.5,7588),(25846,7588),(25838,7588)]),w=5,br=[],tn=[],bt=[]))
    pois.append(dict(i='steam',n='余温澡堂',x=25805,y=7597,d='分拣场烧剩下的垃圾，热水顺着管子流到这里。水要多热，看当天有多少东西修不好，所以大家都希望水不要太热。',lv=2))
    for p in pois:
        if p['n']=='眠风分拣场': p['d']='眠风的垃圾不过海，都在这里分。能修的先修，修好的摆在门口，谁需要谁拿走。修不了、也不能回收的，在焚烧间烧掉，热水送去旁边的余温澡堂。';p['lv']=0
        if p['n']=='垃圾总收集站': p['lv']=0
    print('分拣场 rebuilt, trees out',n)
if __name__=='__main__' and 'blds' not in globals():
    import pickle
    for f in('prenet','world'):
        W=pickle.load(open(f'/tmp/h/{f}_b4.pkl','rb'));blds,areas,pts,lines,pois,labels,roads=[W[k] for k in('blds','areas','pts','lines','pois','labels','roads')];polish11();pickle.dump(W,open(f'/tmp/h/{f}.pkl','wb'))
elif 'blds' in globals(): polish11()
