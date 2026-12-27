"""Assemble the three Shell Island shops."""
from shop_parts import *
from grocery import grocery

from smokehouse import grill
from buttonworks import workshop

for fun in (grocery,grill,workshop):
 plan=json.loads((Path(__file__).parent/'plans'/('button' if fun==workshop else fun.__name__)).with_suffix('.json').read_bytes())
 m=plan['地图位置'];key='Shop'+str(plan['房子id'])
 random.seed(int(plan['房子id']))
 g=Frame(*m['门面正中'],m['一楼地面海拔'],atan2(*m['往右一米'][::-1]),key+'_body')
 meta['sites'][key]=[g.at(0,0),g.a]
 if fun is grocery:fun(g)
 else:fun(g,plan)
with (dest/'shops.bin').open('wb') as fp:write_geometry(fp,meta)
(dest/'shops.json').write_text(json.dumps(meta,indent=1),encoding="utf8",newline="\n")
print(meta['sites'],sum(n for k,n in meta['groups']))
