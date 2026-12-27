from home_views import dst,shots
import json,math
from pathlib import Path
views=[]
def pair(key,p,t,f=70,positions=(0.,1.)):
 m=json.loads((Path(__file__).parent/'plans'/f'home{key}.json').read_bytes())['地图位置']
 a,b=m['门面正中'];c,s=m['往右一米']
 def pt(x,v,z):return [a+x*c+v*s,m['一楼地面海拔']+z,b+x*s-v*c]
 u=pt(*p);v=pt(*t)
 for ratio in positions:views.append([1,u,v,u,v,f,0,0,ratio])
views.extend([shots[13],shots[22],shots[23]])
pair(12157,(5.12,5,1.67),(7.45,8.4,.88),71,(1.,))
pair(12157,(7.28,10,8),(7.35,8.3,.4),72,(1.,))
pair(12157,(-.41,4.32,1.46),(-.415,6.5,1.23),83)
pair(12102,(.59,3.56,1.58),(1.6,5.78,1.25))
pair(12109,(-.53,4.82,1.59),(1.54,4.69,1.14))
pair(12109,(-2.95,3.48,1.48),(-3.03,5.72,1.12))
pair(12109,(1.93,4.48,1.53),(3.18,6.43,.81),74,(1.,))
pair(12109,(2.25,5.05,1.32),(4.17,5.64,.972),57,(1.,))
views.extend([shots[0],shots[10],shots[20],shots[3],shots[12]])
(dst/'inside.json').write_text(json.dumps(views))
