# put roads' surface, areas, points, houses and labels of world.pkl into site/world.json without a full export (heights stay as they were)
import pickle,json,re
W=pickle.load(open('/tmp/h/world.pkl','rb'));J=json.load(open('/tmp/h/site/world.json'));from surfenc import surfenc;J['sf']=surfenc(W['surf'],0);J['jk']=[]
s=open('/tmp/h/export.py').read();print('sf',len(json.dumps(J['sf'])));old=[a for a in J['areas'] if a['k'] in('zz',)]
def enc(c,q=10):
    o=[];x=y=0
    for u,v in c:
        a,b=int(round(u*q)),int(round(v*q));o+=[a-x,b-y];x,y=a,b
    return o
pl=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
penc=lambda g:[[enc(u.exterior.coords)]+[enc(i.coords) for i in u.interiors] for u in pl(g)]
new=('parking','sandp','stall_a','stall_b','stall_g','stall_k','stall_s','pkisle','pkwalk','walk','asphalt','gravelc','grass_p','court','lawn','clar','filterbed','slab')
J['areas']=[a for a in J['areas'] if a['k'] not in new+('jdeck',)]
add=[(a.get('pri',1.7),{**dict(k=a['k'],g=penc(a['g'])),**({'a':round(a['a'],3)} if 'a' in a else {}),**({'n':a['n']} if a.get('n') else {})}) for a in W['areas'] if a['k'] in new];add.sort(key=lambda t:t[0]);J['areas']+=[a for _,a in add]
P=W['pts'];pk=sorted({p[0] for p in P});J['ptk']=pk;ix={k:i for i,k in enumerate(pk)};J['pts']=[z for p in P for z in(ix[p[0]],int(round(p[1]*10)),int(round(p[2]*10)),int(round((p[3]%6.2832)*100)),int(round(p[4]*100)))]
J['labels']=[{**l,'x':round(l['x']),'y':round(l['y'])} for l in W['labels']]
J['lines']=[{**dict(k=l['k'],p=enc(l['l'].coords)),**({'n':l['n']} if l.get('n') else {})} for l in W['lines']]
import math
_s=s.split('\n');_i=next(k for k,l in enumerate(_s) if l.startswith('def col'));_e=next(k for k,l in enumerate(_s) if l.startswith("J['blds']=bo"));_ns=dict(blds=W['blds'],math=math,J0=1)
_code='\n'.join(_s[_i-2:_e+1]).replace(";J={}","");_ns['J']=J;exec(_code,_ns)
J['pois']=[{**p,'x':round(p['x']),'y':round(p['y'])} for p in W['pois']]
json.dump(J,open('/tmp/h/site/world.json','w'),ensure_ascii=False,separators=(',',':'))
