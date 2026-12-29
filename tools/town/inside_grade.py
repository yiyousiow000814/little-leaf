"""Clear the terrain mesh below rooms. Preserve survey levels and separate road and parking meshes."""
import numpy as np
import shapely as sh
import json


def lower(bed,origin,d,report=None):
    root=d/'房子设计'
    levels={k:z for k,z,*_ in json.loads((d/'地图/房子高度.json').read_bytes())['房子']}
    delta=np.zeros_like(bed)
    for src in [root/'公共房子.json',*sorted((root/'房子').glob('*.json'))]:
        if not src.exists():continue
        data=json.loads(src.read_bytes())
        for h in data.values() if isinstance(data,dict) else data:
            if not h.get('里面'):continue
            base=h['里面'][0]
            site=h['位置']
            key=h['编号']
            parent=int(str(h.get('号',key)).rstrip('b')) if d.name=='雪笠村' else key
            x,y=site['门面正中']
            a,b=site['往右']
            z=levels.get(parent,site['一楼地板海拔'])+base['底']
            px,py=x-origin[0],y-origin[1]
            shape=sh.Polygon(base['里面的边']).buffer(0)
            for q in base['门']:
                if q['种'] in ('大门','后门'):
                    shape=shape.union(sh.Point(q['中']).buffer(.82))
            extent=max(abs(v) for v in shape.bounds)*1.5+7
            s=np.s_[max(0,int(py-extent)):min(bed.shape[0],int(py+extent)+1),
                    max(0,int(px-extent)):min(bed.shape[1],int(px+extent)+1)]
            local=bed[s]
            if not local.size or local.max()<z-.04:continue
            j,i=np.mgrid[s]
            u=(i-px)*a+(j-py)*b
            v=(i-px)*b-(j-py)*a
            dist=sh.distance(sh.points(u,v),shape)
            excess=np.maximum(local-z+.075,0)
            peak=np.max(excess[dist<1.3],initial=0.)
            if peak<.03: continue
            t=np.clip((dist-1.34)/np.clip(peak*.87,.72,5.5),0.,1.)
            cut=np.minimum(excess,peak)*(1.-t*t*(3.-2.*t))
            if report is not None:report.append((d.name,key,x,y,round(float(cut.max()),3),int((cut>0).sum())))
            np.maximum(delta[s],cut,out=delta[s])
    bed-=delta
