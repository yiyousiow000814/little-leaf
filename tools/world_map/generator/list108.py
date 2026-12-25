# things that had no drawing until now: bushes, reeds, stones, trees of car parks ...  Now that they show, none may stand in the wrong place
from collections import Counter as _C8
_K8={'bamboo':1.6,'banana':1.3,'bush':.8,'crates':.9,'flowers':.5,'jpine':1.2,'log':1.2,'maple':1.2,'olive':1.0,'reed':.4,'rock':.8,'roundbed':2.4,'shrub':.7,'statue':.9,'target':.9,'tree':1.2,'tuft':.3,'woodpile':1.5}
_h8=lambda L:(L,STRtree(L))
_ro=_h8([g for v in S['m'].values() for g in v]);_wa=_h8([g for g in S['w']]);_pa=_h8(list(S['f']));_bu=_h8([b['g'] for b in BL]);_tr=_h8([r['l'].buffer(r['w']/2) for r in RD if r['c'] in('trail','track')]);_ra=_h8([r['l'].difference(unary_union(r['tn'])) if r.get('tn') else r['l'] for r in W['rails']]);_aq=_h8([a['g'] for a in AR if a.get('g') is not None and a['k'] in('pkisle','roundisle','ringisle','green','park')])
_im=_C8();_out=[];_keep=[]
_bay=_h8([Point(p[1],p[2]) for p in PT if p[0].startswith(('bay','cpad','car','dropk','gdoor','kbay','lbay','cbay','busbox','coach'))])
_iv=lambda T,q,r:[T[0][int(i)] for i in T[1].query(q,predicate='dwithin',distance=r)]
for p in PT:
    if p[0] not in _K8 or p[2]>1e6: _keep.append(p);continue
    q=Point(p[1],p[2]);r=_K8[p[0]]*p[4];why=None;green=any(g.contains(q) for g in _iv(_aq,q,.1))
    if _iv(_bu,q,r*.45): why='house'
    elif not green and _iv(_ro,q,r*.5): why='road'
    elif not green and _iv(_wa,q,r*.3): why='pavement'
    elif not green and _iv(_pa,q,r*.3): why='path'
    elif _iv(_tr,q,r*.3): why='trail'
    elif _iv(_ra,q,3+r): why='rail'
    elif _iv(_bay,q,r*.6+1.0): why='car or door'
    if why: _im[(p[0],why)]+=1;_out.append((p[0],round(p[1]),round(p[2]),why))
    else: _keep.append(p)
print('taken away',len(_out),_im.most_common(14));PT[:]=_keep
print('left',_C8(p[0] for p in PT if p[0] in _K8))
import json as _j8;_j8.dump(_out,open('/tmp/x/out8.json','w'))
_h=_j8.load(open('/tmp/h/homepark.json'));_c7=pickle.load(open('/tmp/x/c7.pkl','rb'))
if not any(math.dist((v['x'],v['y']),_c7['H'][0])<1 for v in _h['每户']):
    _h['每户']+=[{'x':x,'y':y,'停在':'自己的车位','走':0} for x,y in _c7['H']];_j8.dump(_h,open('/tmp/h/homepark.json','w'),ensure_ascii=False);print('homes added',len(_h['每户']))
