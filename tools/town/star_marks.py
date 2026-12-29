"""Bake surveyed shop graphics. Keep the 63 original PNGs byte-for-byte."""
from collections import defaultdict, Counter
from math import atan2,ceil,cos,pi,sin,tau
from pathlib import Path
import sys

import numpy as np

from facades5 import Local
from star_homes import designs
from stream import jsonfile,block

# Seven straight strokes, arranged top, clockwise round the outside, middle.
DIGITS=('012345','12','01643','01623','5612','05623','056234','012','0123456','012356')


def build(D,topo,out):
    icons=sorted((D/'房子设计'/'招牌图').glob('*.png'))
    ids={p.stem:i for i,p in enumerate(icons)}
    counts=Counter()
    chunks=defaultdict(list)
    lights=[]
    assert len(ids)==63
    used=set()
    for h in designs(D.parent):
        if '外观' not in h:continue
        p=h['位置']
        x,y=p['门面正中']
        f=Local(x,y,p['一楼地板海拔'],atan2(*reversed(p['往右'])))
        batch=chunks[int(x//140),int(y//140)]

        def quad(g,points,uv,ink,mode):
            rgb=tuple(v/255 for v in bytes.fromhex(ink[1:]))
            for k in (0,1,2,0,2,3):
                X,Y,Z=g.at(*points[k])
                batch.append((X,Z,Y,*uv[k],*rgb,mode,close,power))

        def icon(g,i,side,u,v,z,w,h,ink,mode):
            a,b=i%8,i//8
            uv=[((a+.01+.98*s)/8,(b+.01+.98*t)/8) for s,t in ((0,1),(1,1),(1,0),(0,0))]
            quad(g,[(u+side*w/2,v,z-h/2),(u-side*w/2,v,z-h/2),(u-side*w/2,v,z+h/2),(u+side*w/2,v,z+h/2)],uv,ink,mode)

        for item in h['外观']['招牌']:
            kind=item['种']
            counts[kind]+=1
            name=item['图']
            w,t,height=item['宽'],item['伸出'],item['高']
            g=f.sub(item['中'],item['在']-t/2,item['底']+height/2,pi/2 if t>w else 0)
            if t>w:w,t=t,w
            night=item['夜里']
            power=night['亮度']
            close=night.get('关',0)
            main=night['级']=='主要的光'
            if power:
                assert night['开']==17.5
                x1,y1,z1=g.at(0,-t/2-.38 if not main else -t/2-.74,0 if main else height*.46)
                lights.append([x1,z1,y1,night['颜色'],close,main])
                if kind!='转筒':
                    for side in (-1,1) if kind=='伸出来的竖招牌' else (-1,):
                        icon(g,63,side,0,side*(t/2+.012),0,w*.94,height*.88,item['底色'],.74 if main else .21)
            if kind=='转筒':
                for j in range(12):
                    def pt(i,h):
                        return t/2*cos(tau*i/12),t/2*sin(tau*i/12),h*height*.5
                    quad(g,[pt(j,-1),pt(j+1,-1),pt(j+1,1),pt(j,1)],
                         [(j/12,0),((j+1)/12,0),((j+1)/12,1),(j/12,1)],'#ffffff',.99)
                continue
            ink=item['图色']
            if kind=='门牌':
                number=name.split()[-1]
                size=min(w/(len(number)*1.54),height/2.98)
                for j,ch in enumerate(number):
                    u=(j-(len(number)-1)*.5)*size*1.29
                    for stroke in DIGITS[int(ch)]:
                        du,dz=[(0,1),(.5,.5),(.5,-.5),(0,-1),(-.5,-.5),(-.5,.5),(0,0)][int(stroke)]
                        icon(g,63,-1,u+du*size,-t/2-.015,dz*size,size*(.21 if du else 1.13),size*(1.14 if du else .21),ink,.0)
                continue
            used.add(name)
            count=ceil(height/1.4) if kind=='伸出来的竖招牌' else 1
            step=height/count
            size=min(step*.79,w*.87)
            for j in range(count):
                for side in (-1,1) if kind=='伸出来的竖招牌' else (-1,):
                    icon(g,ids[name],side,0,side*(t/2+.018),step*(j-(count-1)*.5),size,size,ink,.5 if main else 0.)
    assert used==ids.keys(),ids.keys()-used
    chunks={k:v for k,v in chunks.items() if v}
    with (out/'marks.bin').open('wb') as fp:
        for icon in icons:
            payload=icon.read_bytes()
            fp.write(len(payload).to_bytes(4,'little'))
            fp.write(payload)
        for batch in chunks.values():
            a=np.array(batch,dtype='<f4')
            block(fp,a[:,:3])
            block(fp,a[:,3:5])
            block(fp,a[:,5:9])
            block(fp,a[:,9:])
    assert sum(v[-1] for v in lights)==54
    jsonfile(out/'marks.json',dict(icons=list(ids),counts=counts,lights=lights,chunks=len(chunks),faces=sum(len(b) for b in chunks.values())//3))
    print('marks',dict(counts))


if __name__=='__main__':
    build(Path(sys.argv[1]),None,Path(__file__).resolve().parents[2]/'game/town/star')
