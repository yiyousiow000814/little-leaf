"""Street coordinates for six towns with custom exterior schedules."""
import json
import re
from math import atan2, ceil, pi
from facades5 import Local, face, wall, jamb, arch
from mesh import shade

COUNTS={'红岩村':83,'热带岛屿':360,'雪山村庄':189,'森林小镇':704,'白鹤城':842,'灯河港':742}
BLUE='39405a'
OAK='6f5138'
IRON='46505e'


def load(d):
    directory=d/'房子设计'
    levels={k:z for k,z,*_ in json.loads((d/'地图/房子高度.json').read_bytes())['房子']}
    result={}
    parts=[]
    for path in sorted((directory/'房子').glob('*.json'))+[directory/'大房子.json']:
        if not path.is_file():continue
        rows=json.loads(path.read_text('utf-8-sig'))
        for h in rows.values() if isinstance(rows,dict) else rows:
            k=h['编号']
            parent=k if k in levels else k//100
            h['_place']=d.name
            h['位置']['一楼地板海拔']=levels[parent]
            if parent==k:
                assert k not in result,k
                result[k]=h
            else:
                assert d.name=='森林小镇' and parent in (54,2230,2288,2316)
                parts.append((parent,h))
    for parent,h in parts:result[parent].setdefault('_also',[]).append(h)
    assert len(result)+len(parts)==COUNTS[d.name]
    if d.name=='白鹤城':
        from city_eaves import prepare
        prepare(result)
    return result


def build(h,terrain):
    p=h['位置']
    u,v=p['往右']
    f=Local(*p['门面正中'],p['一楼地板海拔'],atan2(v,u),'Walls')
    for child in h.get('_also',[]):build(child,terrain)
    if h['_place'] in ('红岩村','热带岛屿'):
        from city_south import clay,island
        (clay if h['_place']=='红岩村' else island)(f,h,terrain)
    elif h['_place']=='雪山村庄':
        from city_alpine import snow
        snow(f,h,terrain)
    else:
        from city_gables import build_gables
        build_gables(f,h,terrain)
    return f.h


def pigment(description):
    return re.search('#[0-9a-fA-F]{6}',description)[0]


def foundation(f,rect,ground,color,lip=0):
    a,b,c,d=rect
    z=min(-.2,min(ground(*f.at(x,y)[:2])-f.h-.16
                  for x in (a,(a+b)/2,b) for y in (c,(c+d)/2,d)))
    f.sub(key='Stone').b((a+b)/2,(c+d)/2,z/2,b-a+lip*2,d-c+lip*2,-z,color)


def approach(f,h,x,terrain,porch=0):
    p=h['位置']
    t=h['_place']
    s=h['外观'].get('门前',{}) if t=='雪山村庄' else {}
    n=s.get('台阶',p.get('门前台阶',0))
    side=p.get('台阶走向','')
    wood=t=='雪山村庄'
    col={'红岩村':'9a5e46','热带岛屿':'c9bda2','雪山村庄':'87694b',
         '森林小镇':'8f8d80','灯河港':'bcb7b2','白鹤城':'cfccc6'}[t]
    g=f.sub(x,-porch,key='Timber' if wood else 'Stone')
    path=p.get('门前路') or {}
    if path:n=path['级数']
    depth=path.get('每级深',.32 if t=='热带岛屿' else .3)
    step=path.get('每级高',s.get('每级高',.17))
    if s.get('往')=='下':step=-step
    if not n or s.get('比谁')=='旁边的桥面':
        reach=s.get('离路边',1.12) if s.get('比谁')=='旁边的桥面' else 1.12
        reach=max(.3,reach)
        dz=max(-.24,min(.24,terrain(*g.at(0,-reach)[:2])-g.h+.035))
        g.q((-.8,0,0),(-.8,-reach,dz),(.8,-reach,dz),(.8,0,0),col)
        return
    turn='贴着墙' in s.get('怎么走','') or bool(side) or (n>=6 and t in ('红岩村','热带岛屿'))
    if turn:
        sgn=-1 if '左'in side or (not side and terrain(*g.at(-2,-1)[:2])<terrain(*g.at(2,-1)[:2])) else 1
        if t in ('红岩村','热带岛屿'):
            for j in range(2):g.b(0,-depth*(j+.5),-.11-j*step,1.4,depth,.22,col)
            g=g.sub(0,-2*depth,-2*step)
            n-=2
        g.b(0,-.55,-.12,1.4,1.1,.24,col)
        g=g.sub(sgn*.7,-.55,a=sgn*pi/2)
        width=1.2 if wood else 1.1
    else:
        width=path.get('宽',1.6)
        if path:
            g.b(0,-.3,-.1,width,.6,.2,col)
            g=g.sub(0,-.6)
    dist=0
    for j in range(n):
        length=depth
        if (wood and j and j%12==0) or (t=='森林小镇' and n>=9 and j==n//2):length+=1.
        z=-(j+int(turn or bool(path)))*step
        g.b(0,-dist-length/2,z-.11,width,length,.22,col)
        dist+=length
    if turn or n>=9:
        u=-sgn*width/2 if turn else width/2
        g.rod((u,0,.9),(u,-dist,.9-step*n),.038,OAK,n=5)
        for j in range(ceil(dist/1.2)+1):
            a=j/ceil(dist/1.2)
            g.b(u,-dist*a,.42-step*n*a,.065,.065,.96,OAK)


def band(f,l,r,z,t,depth,col,holes):
    start=l
    for a,b,bot,top in sorted(holes):
        if bot>=z+t or top<=z:continue
        if a>start:f.panel((start+min(a,r))/2,-depth,z,min(a,r)-start,t,col)
        start=max(start,b)
    if r>start:f.panel((start+r)/2,-depth,z,r-start,t,col)


def opening(f,house,s,z,x):
    """Place the frame on the outside of a real hole in the wall."""
    town=house['_place']
    e=house['外观']
    w,h=s['宽'],s['高']
    z+=s.get('底',0)
    style=s.get('种',s.get('式',''))
    is_door='种'in s
    snow=town=='雪山村庄'
    crane=town=='白鹤城'
    port=town=='灯河港'
    clay=town=='红岩村'
    door=pigment(e['门']['说明']) if snow else e['门颜色']
    edge=BLUE if crane else 'ddd6c8' if port else 'f3e9d3' if not is_door or clay else '513526'
    bars=IRON if port else door if clay else edge
    t=.12 if snow else .13 if clay else .22 if port and '店面'in style else .1
    g=f.sub(x,0,z,key='Timber')
    if '拱'in style or s.get('拱') or '半圆'in style:arch(g,0,0,w,h,t,edge)
    else:jamb(g,0,0,w,h,t,edge)
    if not any(word in style for word in ('敞开','开着','开口','通茶屋','通行李房','通信号房','通诊所','通仓库','通食堂')):
        low=0
        if is_door:
            low=.7 if crane else h-.48 if snow or '一条玻璃'in style else h*.48 if '玻璃'in style else h
            g.b(0,.09,low/2,w,.08,low,door)
            for i in range(1,5):g.panel(w*(i/5-.5),.043,0,.016,low,shade(door,.75))
            g.b(w*.32,-.005,1,.15,.1,.06,'cda456')
        if low<h:
            g.sub(key='Pane5').panel(0,.125,low,w,h-low,'a9c0c2')
            count=max(2,round(w/(.19 if crane else .48 if snow else .6))) if crane or snow or '店面'in style else 2
            for i in range(1,count):g.panel(w*(i/count-.5),.07,low,.04,h-low,bars)
            if h-low>.8:
                for k in ((1/3,2/3) if port and not is_door else (.6 if crane else .5,)):
                    g.panel(0,.061,low+(h-low)*k,w,.045,bars)
    if not is_door:
        reach=.5 if '店面'in style else .16 if port else .12
        g.b(0,-reach/2,-.052,w+2*t,reach,.104,edge)
        if snow:
            g.b(0,-.13,.04,w+.22,.2,.08,'eff4fa')
            if e.get('窗板') and h>.8:
                for sign in (-1,1):
                    g.b(sign*(w/2+t+.21),-.04,h/2,.42,.08,h,door)
                    g.panel(sign*(w/2+t+.21),-.085,h*.42,.12,.12,'ede6d6')
    return (x-w/2,x+w/2,z,z+h)


def lantern(f,x,y,z,col,lit=True,square=False):
    g=f.sub(x,y,z,key='Timber')
    g.b(0,-y/2,.31,.055,abs(y)+.14,.055,OAK)
    light=g.sub(key='PorchLight' if lit else 'Walls')
    if square:
        light.b(0,0,0,.28,.4-.12,.42,col)
        for a in (-.14,.14):
            for b in (-.14,.14):g.b(a,b,0,.03,.03,.42,BLUE)
        for a in (-.22,.22):g.b(0,0,a,.34,.34,.055,BLUE)
    else:
        light.rod((0,0,-.13),(0,0,.13),.14,col,n=6)
        g.rod((0,0,.13),(0,0,.24),.18,'835d43',.06,n=6)


def shop_sign(f,s,port=False):
    x=s.get('中',s.get('偏'))
    z=s.get('铁杆高',s.get('高'))
    d=s.get('伸出',.8)
    g=f.sub(x,0,z,key='Timber')
    g.rod((0,0,0),(0,-d,0),.036,IRON,n=5)
    g.rod((0,-d+.22,0),(0,-d+.22,-.25),.018,IRON,n=4)
    g.rod((-.045,-d+.22,-.36),(.045,-d+.22,-.36),.28,IRON if port else '67482e',n=10)
    for i in (-1,1):
        g.sub(key='BeaconGlass' if port else 'Timber').rod((0,-d+.22,-.36),(.052*i,-d+.22,-.36),.234,s.get('颜色','c9a26e'),n=10)
