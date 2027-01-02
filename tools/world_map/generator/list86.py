# the school's pool lies on its paving, not under it; the red quarry gets blocks, a ledge way and green
for a in AR:
    if a['k']=='pool': a['pri']=3.2
import random as _r86
rg=_r86.Random(86);C=(15213,7070);Q=sorted([a for a in AR if a['k'] in('quarry','quarry2') and a['g'].distance(Point(C))<20],key=lambda a:-a['g'].area)
_w=_s84((15216,7046,-.1,1),(15206,7066,-.95,.3),14);_w=LineString(_w);g=_w.buffer(2.2,cap_style=2);AR.append({'k':'sandp','g':g,'pri':3.4,'t':'下到采石坑的斜路'})
def _red(k,x,y,r=None,s=1.): PT.append((k,round(x,2),round(y,2),rg.uniform(0,6.28) if r is None else r,round(s,2)))
for a in Q[1:]:
    e=a['g'].exterior;s=0
    while s<e.length:
        s+=rg.expovariate(1/6);p=e.interpolate(s%e.length)
        for _ in range(rg.choice((1,1,2))):
            x,y=p.x+rg.gauss(0,1.2),p.y+rg.gauss(0,1.2)
            if not g.buffer(1).contains(Point(x,y)): _red(rg.choice(('redrock','stone','rock')),x,y,None,rg.uniform(.3,.6) if 1 else 1)
for i in range(7): _red('bricks',15222+i%3*3.1,7064+i//3*2.4,.05*i-.1,.8)      # cut blocks stacked for the carts
_red('cart',15209,7074,.4,.8);_red('ladder',15226,7077,.9);_red('crane',15204,7074,-.5,.6);_red('tools',15217,7062,.3);_red('board',15219.5,7046.5,0)
for _ in range(9):
    e=Q[0]['g'].exterior.interpolate(rg.random(),normalized=True);_red('tuft',e.x+rg.gauss(0,1.5),e.y+rg.gauss(0,1.5),None,.8)
print('pool, red quarry',len(Q))
