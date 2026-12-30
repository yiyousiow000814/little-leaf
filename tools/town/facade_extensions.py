"""Mapped annexes and roofs for the next published street schedules."""
from math import pi,cos,sin,sqrt
import re
from mesh import shade
import shapely as sh
from facades5 import WALLS,TILES,GREEN,WOOD,walls
from facade_trim import flower

def tone(text,default):
    match=re.search(r'#[0-9a-fA-F]{6}',str(text))
    return match[0] if match else default

def prepare(h,f,p,terrain):
    e=h['外观']
    p['leaf']=h['_place']=='小叶镇'
    p['pink']=h['_place']=='樱花小镇'
    if h['_place']=='沙漠绿洲':
        from facade_oasis import mud
        mud(h,f,p,terrain)
        return True
    if h['_place']=='长桥镇' and h.get('_public'):
        if e['层'][0]['料'] in ('gr','noW'):
            shelter(f,h)
            return True
        if '招牌'in e:
            s=e['招牌']
            s.setdefault('铁杆高',2.76)
            s.setdefault('颜色','c8553f')
            s.setdefault('中',0)
    if p['leaf']:
        c=e.get('墙颜色',e.get('墙','f5efe0'))
        for m in e['层']+e.get('块屋顶',[]):
            m.setdefault('料',c)
            WALLS[m['料']]=tone(m['料'],c)
        for m in e.get('烟囱',[]):WALLS[m['料']]=tone(m['料'],'c9a58c')
        TILES[e['屋顶']['瓦']]=tone(e['屋顶']['瓦'],'996442')
        for key in ('块屋顶','烟囱','老虎窗'):e.setdefault(key,[])
    r=e['屋顶']
    r.setdefault('脊','山墙朝街' if h['深']>h['宽'] else '跟街平行')
    r.setdefault('厚',.14)
    r.setdefault('出檐',.38)
    r.setdefault('檐口',r.get('檐高',0))
    r.setdefault('升高',r['脊高']-r['檐口'])
    if r['形'].startswith('一面坡'):
        r.setdefault('前面出檐',.55);r.setdefault('后面出檐',.35)
    return False

def shelter(f,h):
    w,d=h['宽'],h['深'];r=h['外观']['屋顶']
    top=r['檐口'];y=d/2
    n=12 if r['形'].startswith('蝴蝶') else max(1,round(w/5))
    for i in range(n+1):
        x=(w-.52)*(i/n-.5)
        f.b(x,y,top/2,.26,.26,top,GREEN)
        for side in (-1,1):f.rod((x,y,top-1.2),(x,y+side*y*.93,top+r['升高']*.9),.085,GREEN,n=5)
        if i<n:f.sub(key='PorchLight').b(x+w*.5/n,y,top-.25,.36,.26,.32,'ffe3b6')
    for v in (0,d):f.q((-w/2,v,r['脊高']),(w/2,v,r['脊高']),(w/2,y,top),(-w/2,y,top),'cf6a54')

def special_roof(h,f,r,rect,color,wall,i):
    x,u,y,v=rect;w=u-x;d=v-y;z=r['檐口'];a=r['升高']
    typ=r.get('形','')
    front=r['脊'] in ('山墙朝街','v')
    g=f.sub((x+u)/2,(y+v)/2,0,0 if front else pi/2,'Roofs')
    L=(w if front else d)*.5;B=(d if front else w)*.5
    X=L+r.get('出檐',.3);Y=B+r.get('山墙出檐',.25)
    if typ.startswith('四面') or '四面坡'in typ or typ in ('八角尖顶','圆锥顶','水箱在上面'):
        b=max(0,B-r.get('屋脊两头缩进',L)) if '尖'not in typ and '锥'not in typ else 0
        for j in (-1,1):
            g.q((j*X,-Y,z),(j*X,Y,z),(0,b,z+a),(0,-b,z+a),color)
            g.tri((-X,j*Y,z),(X,j*Y,z),(0,j*b,z+a),color)
            g.rod((X,j*Y,z),(0,j*b,z+a),.085,shade(color,1.08),n=4)
            g.rod((-X,j*Y,z),(0,j*b,z+a),.085,shade(color,1.08),n=4)
            g.b(j*X,0,z-.056,.12,Y*2,.13,'815541')
            g.b(0,j*Y,z-.056,X*2,.12,.13,'815541')
        if b:g.b(0,0,z+a,.17,2*b,.13,color)
        return True
    if typ.startswith('平顶') or typ.startswith('草顶'):
        g.b(0,0,z,X*2,Y*2,.24,color)
        return True
    if '锯齿'in typ:
        n=r.get('格数',max(1,round(w/5)))
        for j in range(n):
            x0=x+w*j/n;x1=x0+w/n
            f.q((x0,y,z),(x1,y,z+a),(x1,v,z+a),(x0,v,z),color)
            f.sub(key='Pane5').q((x1,y,z),(x1,v,z),(x1,v,z+a),(x1,y,z+a),'c5ddd9')
            for b in (y,v):
                f.tri((x0,b,z),(x1,b,z),(x1,b,z+a),wall)
                f.rod((x0,b,z),(x1,b,z+a),.105,GREEN,n=4)
        return True
    pink=h['_place']=='樱花小镇'
    if pink or '拱顶'in typ or '弧形'in typ or '桥架'in typ:
        glass='玻璃'in typ or '桥架'in typ
        if glass:g.key='Pane5'
        def pt(j,v):
            s=j/6
            H=z-.18+(a+.18)*max(0,1-abs(s)**1.75)**.93*(1-.2*abs(v/Y)**3) if pink else z+a*sqrt(max(0,1-s*s))
            return (s*X,v,H)
        n=max(2,round((2*Y)/(.95 if pink else 2.7)))
        for j in range(-6,6):
            for a0,a1 in ((-Y,-Y*.5),(-Y*.5,0),(0,Y*.5),(Y*.5,Y)):
                g.q(pt(j,a0),pt(j+1,a0),pt(j+1,a1),pt(j,a1),color)
            for side in (-1,1):
                b=side*B
                g.sub(key='Walls').q((j*X/6,b,z),((j+1)*X/6,b,z),pt(j+1,b),pt(j,b),wall)
            for k in range(n+1):
                b=Y*(2*k/n-1)
                x0,v0,z0=pt(j,b);x1,v1,z1=pt(j+1,b)
                t=.034 if pink else .128
                g.sub(key='Timber').q((x0,b,z0+.023),(x1,b,z1+.023),(x1,b+t,z1+.023),(x0,b+t,z0+.023),'7aa59b' if pink else GREEN)
        for side in (-1,1):g.sub(key='Timber').b(side*X,0,z-.18,.118,Y*2,.128,'7aa59b' if pink else GREEN)
        if '桥架'in typ:g.sub(key='Timber').b(0,0,z+a,1.6,Y*2,.16,'cf6a54')
        return True
    return False

def finish(h,f,p):
    e=h['外观'];r=e['屋顶']
    if p['pink']:
        b=e.get('石盆')
        if b:
            x=b['中'];y=-b['离墙'];z=b['底']
            f.rod((x,y,z),(x,y,z+b['高']),.27,'afa6a0',.36,n=10)
            f.rod((x,y,z+b['高']),(x,y,z+b['高']+.008),.31,'7fa5a8',n=10)
            f.rod((x,y+.1,z+.95),(x,-.28,r['檐口']),.04,'7aa59b',n=5)
        b=e.get('圆纸灯')
        if b:
            x=b['中'];z=b['中高'];y=-b['离墙']
            f.sub(key='PorchLight' if b['亮'] else 'Walls').ball(x,y,z,b['直径']/2,'f9e6cd',n=8)
            f.b(x,y*.5,z+.22,.045,-y,.055,'ba8364')
        b=e.get('楼上窗台')
        if b:
            f.b((b['从']+b['到'])/2,-b['伸出']/2,b['底'],b['到']-b['从'],b['伸出'],b['厚'],'d8ae82')
            c=e.get('晒着的东西')
            if c:f.sub(key='Linen').panel(c['中'],-b['伸出']-.015,b['底']-c['长'],c['宽'],c['长'],c['颜色'])
        b=e.get('半圆窗')
        if b:
            x=b['中'];z=b['底'];radius=b['半径']
            for j in range(10):
                a=j*pi/10;u=a+pi/10
                f.sub(key='Windows').tri((x,-.04,z),(x+cos(a)*radius,-.04,z+sin(a)*radius),(x+cos(u)*radius,-.04,z+sin(u)*radius),'a1bbbe')
    if p['leaf']:
        for x in e.get('门边花盆',[]):flower(f,x,-.38,.22,1.65)
        if '门罩'in e:
            b=e['门罩'];w=b['宽'];z=b['高'];y=-b['伸出'];x=next((s['中'] for s in e['门'] if s['面']=='S'),0)
            for side in (-1,1):
                u=x+w*.5*side
                f.q((x,y,z+.23),(x,0,z+.23),(u,0,z),(u,y,z),b['瓦'])
                f.rod((u,0,z-.44),(u,y,z),.048,WOOD,n=4)
        for win in e.get('山墙窗',[]):
            if h.get('_survey') and win.get('形')=='圆':continue
            f.sub(key='Windows').panel(win['中'],-.025,win['底'],win['宽'],win['高'],'9cb8bf')
    if h['_place']=='长桥镇' and h.get('_public'):
        for row in e.get('外楼梯',[]):
            side=-1 if row['面']=='W' else 1
            m=f.sub(h['宽']/2*side,row['中'],0,pi/2*side)
            travel=0
            for i in range(row['级数']):
                run=row['平台'][0] if i in (13,26) else row['踏面']
                m.b(0,-travel-run/2,-row['每级高']*i,row['宽'],run,.176,'c3bcb8')
                travel+=run
            for j in (-1,1):
                x=j*row['宽']/2
                m.sub(key='Pane5').q((x,0,0),(x,-travel,-6.48),(x,-travel,-3.65),(x,0,2.83),'b9d2d2')
                m.rod((x,0,2.83),(x,-travel,-3.65),.075,GREEN,n=4)
            m.sub(key='Pane5').q((-1.2,0,2.83),(1.2,0,2.83),(1.2,-travel,-3.65),(-1.2,-travel,-3.65),'b9d2d2')
