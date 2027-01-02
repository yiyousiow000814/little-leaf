CFG.update(石墙=False,院子海拔=71.16,两截门=False)
PATCH=[(-1.62,.95),(-1.43,.95),(-1.53,1.13),(2.35,1.72),(2.55,1.72),(-3.1,.38)]   # 补过的六片瓦 (u,v)
E0=HS[HID]['外观']
def _t():
    slab('door_step',-.04,-.20,1.86,.62,-.02);slab('back_step',-4.35,De+.20,1.5,.60,-.02);barrel('rain_barrel',hw-.42,-.50);rainchain('rain_chain',hw-.42,-.50,YD+.62,2.86)
    Z=2.66;us=[-1.98+.150*i for i in range(8)];nails('eave_nails',us,Z,7)
    for i,(k,K,L,n,rb,mx) in enumerate([(0,'garlic',.92,27,None,None),(1,'garlic',.84,24,None,None),(2,'onion',.96,24,None,'red'),(3,'garlic',.98,29,None,None),(4,'onion',.80,20,None,None),(6,'garlic',.66,18,'b0483c',None)]):
        braid(f'{K}_braid_{i+1}',us[k],Z+.004,L,K,n,v=-.105,sd=30+i,ribbon=rb,mix=mx)
    nails('right_nails',[4.42+.20*i for i in range(4)],Z)
    for i,(k,K,L,n) in enumerate([(0,'onion',.90,23),(1,'garlic',.94,27),(3,'onion',.78,20)]):braid(f'{K}_braid_{i+7}',4.42+.20*k,Z+.004,L,K,n,v=-.105,sd=50+i,mix='red' if i==0 else None)
    bench('bench',1.78,-.34,YD,1.5)
    q=np.random.default_rng(5);F=[(x*.19+q.normal(0,.01),y*.20+q.normal(0,.01),-.012+.045*(abs(x)+abs(y)<2),'garlic',.033) for x in range(-2,3) for y in range(-2,3) if abs(x)+abs(y)<4]
    eggbasket('garlic_basket',1.42,-.34,YD+.45,.42,.31,.14,fill=F)
    dryrack('drying_rack',-3.2,-1.55)
CFG['东西']=_t
