"""Adapt the f84f795c tree-house modeller to the in-memory town mesh writer."""
import math
from copy import deepcopy

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from shapely.geometry import LineString, Point, Polygon, box


def trunk_profile(body,canopy):
    # Keep the cylindrical part through the floors and deck opening. The
    # merchant huts hanging off a separate branch do not constrain the trunk.
    ridge=max((point[2] for floor in body for point in floor.get('屋脊',[]) if not floor.get('托')),default=0.)
    base=min(max(ridge,6.4),canopy-.5)
    def taper(h):
        return min(1.,max(0.,(h-base)/(canopy-base)))
    return np.unique([-1.2,0,1.5,3.2,5,6.4,base,(base+canopy)/2,canopy,canopy+1.5]),taper


def adapt(module,source,ns):
    # Mirror the reference chdi loader. Never run the designer's scene entry
    # points or temporary file writers. four_homes checks every input SHA first.
    if module=='chlin':
        source=source.replace('def extra(', 'def extra2(').replace(
            'fr=lambda u,o,h:P(270+math.degrees(u/_r),_r+o,h);','')
        source=source.replace("s['外观']['平台']['高']", "s['外观'].get('平台',{'高':6.4})['高']")
    if module=='chxin':
        source=source.replace('(r+i//2)%2',"((i//2) if s.get('竖') else (r+i//2))%2")
        source=source.replace("    if s.get('门'):i=near(s['门']);f,nn=fr(i,1);door(E,f,nn,bo,cols);op.append(i)",
                             "    for q in s['门']:i=near(q);f,nn=fr(i,1);door(E,f,nn,bo,cols,q[2]);op.append(i)")
        source=source.replace('    # 屋顶：一片片',"""    if not s.get('脊'):two(E,'wv1',[W(i,0) for i in range(0,n,2)]);skirt(E,s,P,z,n);return P
    skirt(E,s,P,z,n)
    # 屋顶：一片片""")
        source=source.replace('            for e,Q in((0,[pts',"""            if E.get('empty') and (a+j)%3==0:
                tube(E,'bk1',[tuple(pts[0]),tuple(mc),tuple(md)],.045,5)
                continue
            for e,Q in((0,[pts""")
    if module=='chao':
        # The offline version generates a temporary PNG per trunk. Keep the
        # same grooved surface and colour the vertices with the supplied bark.
        a=source.index('    kk=10;',source.index('def btube('))
        b=source.index('    for i in range(m-1):',a)
        source=(source[:a]+source[b:]).replace("E['face'](f'gen{k}',","E['face'](E['bark'],")
    if module=='chdi':
        ns.update(trunk_profile=trunk_profile,gf=gaussian_filter1d,gaussian_filter=gaussian_filter,
                  Polygon=Polygon,Point=Point,LineString=LineString,box=box)
        source=source.replace("T=W['树'];", "T=W['树'];E['bark']=T['树皮'];")
        a=source.index('tp=lambda h:')
        b=source.index('    Q=[(*pw',a)
        source=source[:a]+"""hs,taper=trunk_profile(W['屋身'],cf)
    tp=lambda h:(tu+lx*taper(h)**2,tv+ly*taper(h)**2)
    tr_=lambda h:r*(1.-.38*taper(h))
"""+source[b:]
        source=source.replace('w=1.05 if big else .9;simple_door(E,V,0,0,w,2.05,R)',
                              'w,h0=(1.2,2.3) if big else (.95,2.15);simple_door(E,V,0,0,w,h0,R)')
        source=source.replace('2.2,.1)','h0+.09,.1)').replace('2.16,.12)','h0+.05,.12)').replace('2.2,.12)','h0+.09,.12)')
        source=source.replace('R,h=1.05','R,h=1.1')
        source=source.replace("    if mid:side(E,s,pw,dm)","    if mid and not E.get('empty'):side(E,s,pw,dm)")
        source=source.replace("for i in range(8,38,6):","for i in range(8,len(K[0]),6):")
    return source


def abandoned(E,ref,p,ropes,z,Frame):
    # Rotate 135 so the existing platform exit meets the first surveyed rope.
    # The map has a second connection at 127. Cut that railing and extend
    # the deck to it as well, leaving both original rope endpoints untouched.
    part=p['parts'][0]
    centre=np.array([part['x'],part['y']])
    ends=[np.array(pt)-centre for ln,_ in ropes for pt in (ln.coords[0],ln.coords[-1])
          if math.dist(centre,pt)<10]
    assert len(ends)==2
    front=ends[0]/np.linalg.norm(ends[0])
    right=np.array([front[1],-front[0]])
    s=deepcopy(ref.SP['135'])
    s['编号']=127
    s['位置']=dict(门面正中=centre+front*s['深']/2,往右=right,往屋里=-front,一楼地板海拔=z)
    w=s['外观']
    w['墙色']=['#9c8f78','#8a7f6c']
    for c in w['墙色']:Frame.colors['nw'+c[1:]]=c
    w['门灯']=[]
    w['外面的楼梯']['级']=w['外面的楼梯']['级'][3:]
    deck=w['平台']
    deck['高']=6.4
    root=np.array(w['树']['心'])
    end=np.array([ends[1]@right,s['深']/2-ends[1]@front])
    spur=LineString([root,end]).buffer(.8,cap_style='flat')
    footprint=Polygon(deck['边'],deck['洞'])
    top=footprint.union(spur.difference(Polygon(deck['洞'][0])))
    deck['边']=list(top.exterior.coords)[:-1]
    def pieces(path):
        return [list(line.coords) for line in getattr(path,'geoms',[path]) if line.length>.03]
    deck['栏杆']=[seg for rail in deck['栏杆'] for seg in pieces(LineString(rail).difference(spur.buffer(.08)))]
    for sign in (-1,1):
        edge=LineString([root,end]).offset_curve(.8*sign)
        deck['栏杆']+=pieces(edge.difference(Polygon(footprint.exterior)))
    w['桥头'].append(dict(点=end))
    ref.SP['127']=s
    ns=ref.hdi.__globals__
    old=ns['fruit']
    ns['fruit']=lambda *args:None
    colors={'gloW':'drk','gloG0':'drk','dim2':'drk'}
    def wrap(method):
        return lambda color,*args:None if color=='gloL' else method(colors.get(color,color),*args)
    try:
        ref.hdi(dict(E,empty=True,face=wrap(E['face']),ball=wrap(E['ball'])),s,{})
    finally:
        ns['fruit']=old
    f=Frame(*s['位置']['门面正中'],math.atan2(*right[::-1]),z)
    x,v=next(d['中'] for d in s['里面'][0]['门'] if d['种']=='大门')
    for j in range(4):
        f.cyl('bk0',(x-.86,-v+.31,.35+j*.45),(x+.86,-v+.31,.35+j*.45+(-1)**j*.34),.084,7)
    layer=s['里面'][-1]
    a=layer['窗'][0]
    angle=math.radians(a['朝'])
    u,v=a['中']
    v+=math.sin(angle)*.23
    u+=math.cos(angle)*.23
    h=layer['底']+a['底']
    f.ball('bk1',(u,-v,h+.25),.22,1.42,9)
    f.ball('bk0',(u,-v,h+.52),.19,.92,9)
    for b in w['桥头']:
        x,y=b['点']
        for j in range(8):
            f.ball('ms%d'%(j%2),(x+math.cos(j)*.54,-y+math.sin(j)*.42,6.4),.27,.48,7)
