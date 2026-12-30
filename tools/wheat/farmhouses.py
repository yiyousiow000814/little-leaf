"""The 72 wheat farmhouses and 24 public shells share a street-facing metre grid."""
from math import pi,cos,sin,tau
import facades5
import mill
from mesh import shade,groups


def entry(f,n,side,flush=False):
    g=f.sub(0,0,key='Stone')
    g.b(0,.55,-.55,1.4,1.1,1.08,'bcb097',True)
    last=None
    for i in range(n+1):
        x,y=((.7+i*.29)*side,.55) if side else (0,1.1+.29*i)
        if flush and i:
            if side:x-=.145*side
            else:y-=.145
        z=-.17*i
        if i:
            w,d=(.30,1.1) if side else (1.4,.3)
            g.b(x,y,z-.68,w,d,1.33,'b5a792',True)
            g.b(x,y,z-.025,w+.01,d+.01,.05,'dcd2b8')
        if side:
            if i%2==0 or i==n:g.rod((x,1.04,z),(x,1.04,z+.9),.04,'674636')
            pt=(x,1.04,z+.9)
            if last:g.rod(last,pt,.049,'73503c')
            last=pt


def round_house(h,f,meta):
    q=h['圆']
    e=h['外观']
    r=e['屋顶']
    top=r['脊高']
    crown=q['顶高'] or top-r['檐高']
    sill=top-crown
    g=f.sub(0,-h['深']/2,key='Walls')
    radii=q['内径']
    for i,rad in enumerate(radii):
        bottom=e['层'][i]['底']
        end=e['层'][i+1]['底'] if i+1<len(radii) else sill
        above=radii[min(len(radii)-1,i+1)]
        outer=rad+q['墙厚']
        rim=above+q['墙厚']
        g.rod((0,0,bottom-.01),(0,0,end),outer,e['墙'],rim,48,True)
        g.rod((0,0,bottom),(0,0,end),rad,h['里面'][i]['墙色'],above,48)
        g.rod((0,0,end-.085),(0,0,end),rim+.036,'998f7f',rim+.036,48)
        for angle,w,z,ht in q['窗'][i]:
            t=g.sub(0,0,0,-angle*pi/180,'Timber')
            for side in (-1,1):
                depth=outer+.035 if side==1 else rad-.04
                depth+=(above-rad)*(z+ht*.5)/(end-bottom)
                t.sub(0,0,key='Windows').b(0,depth,bottom+z+ht*.5,w,.08,ht,'91aeb4')
                for dx in [-w/2,0,w/2]:
                    t.b(dx,depth+.04*side,bottom+z+ht*.5,.07,.11,ht,'f5e6d1')
                for k in (z,z+ht*.56,z+ht):
                    t.b(0,depth+.055*side,bottom+k,w+.12,.1,.072,'efe2c8')
    g.sub(0,0,key='Stone').rod((0,0,-3.1),(0,0,.008),radii[0]+.46,'a99e8c',n=48)
    dome=r['形']=='圆顶'
    cap=g.sub(0,0,key='Roofs')
    paint=r['瓦'].split('#')[-1]
    def arc(i):
        t=i/16.
        return (rim+.15)*(cos(t*pi/2) if dome else 1.-t),sill+crown*(sin(t*pi/2) if dome else t)
    for i in range(16):
        radius,z=arc(i)
        rr,Z=arc(i+1)
        cap.rod((0,0,z),(0,0,Z),radius+.025,shade(paint,1-.035*(i%2)),max(.02,rr),48)
    if h['编号']==2076:
        mill.sails(g,meta)
    elif h['编号']==2244:
        for i in range(1,7):
            g.rod((0,0,i*1.5),(0,0,i*1.5+.048),rim+.02,'879699',n=48)
        g.sub(0,0,key='Windows').rod((0,0,top-.075),(0,0,top),.49,'acc6cc',.45,32)


def used(f,e,drop=0):
    if '门灯' in e:
        b=e['门灯'];g=f.sub(b['中'],.16,b['高'])
        g.b(0,-.07,0,.095,.24,.08,'60442f')
        g.sub(0,0,key='PorchLight' if b['亮'] else 'Timber').ball(0,0,-.12,.115,'ffd79a',rz=1.18)
        g.rod((0,0,-.036),(0,0,.056),.16,'614131',.07)
    if '藤' in e:
        vine=e['藤']
        prev=None
        for i in range(18):
            x=vine['从']+(vine['到']-vine['从'])*i/17
            y=vine['高']-.24*sin(pi*i/17)
            pt=(x,.115,y)
            if prev:f.rod(prev,pt,.016,'706338')
            prev=pt
            f.ball(x,.117,y+.06*(-1)**i,.078,shade(vine['叶'],.86+.18*sin(i*2.3)),.5,1.32,n=4)
    f=f.sub(0,0,-drop)
    obj=e.get('门边',{})
    g=f.sub(obj.get('中',0),.38,0,key='Timber')
    k=obj.get('东西','')
    if k=='木长凳':
        for x in (-.62,.62):
            for y in (-.15,.15):g.b(x,y,.21,.073,.072,.44,'6f4a37')
        for y in (-.14,0,.14):g.b(0,y,.46,1.65,.135,.062,'996244')
    if '木桶'in k or '雨水槽'in e.get('坏掉的',''):
        if '木桶' not in k:g=f.sub(-1.1,.45,key='Timber')
        g.rod((0,0,0),(0,0,.69),.32,'a77248',.35,n=16)
        for z in (.14,.57):g.rod((0,0,z),(0,0,z+.046),.36,'60584b',n=16)
    if '胶鞋'in k:
        for i in range(4):
            x=i*.156-.23;y=.05*sin(7.*i)
            g.rod((x,y,0),(x,y,.29),.067,'626f57',.074)
            g.ball(x,y+.088,.054,.072,'626f57',1.51,.86)
        g.rod((.43,0,.13),(.61,-.26,1.49),.021,'aa7954')
        g.rod((.43,0,.01),(.43,0,.28),.125,'c49c63',.042)
    if '柴' in k:
        for j in range(7):
            for i in range(6-j//3):
                x=(i-2.5+j//3*.5)*.175
                g.rod((x,-.25,j*.16+.09),(x,.16+.04*cos(i+j*4),j*.16+.09),.09,'9f7244')


def build(h,f,terrain,meta):
    e=h['外观']
    if '圆' in h:
        round_house(h,f,meta)
    else:
        # The wheat plans use the same shutters and named pigment convention as Leaf.
        h['_place']='小叶镇'
        h.setdefault('左边贴着同一栋',False)
        h.setdefault('右边贴着同一栋',False)
        if e.get('店面',{}).get('高')==0:e.pop('店面')
        for door in e.get('门',[]):door.setdefault('种','大门')
        for window in e.get('窗',[]):window.setdefault('式','白框十字窗')
        h['_custom_landing']=h.get('_indoor_flight',False) or any(d.get('台阶',h['位置'].get('门前台阶',0)) for d in e['门'] if d['面']=='S' and d['层']==1)
        facades5.build(h,terrain)
        if h.get('_survey'):
            # Doorstep props belong on the ground, not on the floor upstairs.
            n = h['_survey'][0]
            used(f,e,.17*n)
        else:used(f,e)
        for src,dst in [('Pane5','Windows'),('Roofs','Panel_200_280_9_844b38')]:
            if src in groups:groups[dst].extend(groups.pop(src))
    for d in e['门']:
        if d['面']!='S':continue
        n=d.get('台阶',h['位置'].get('门前台阶',0))
        if n or d['层']==2:
            direction=h['位置'].get('台阶走向','')
            entry(f.sub(d['中'],0,e['层'][d['层']-1]['底']),n,(-1 if '左' in direction else 1) if direction else 0,h.get('_survey',False))
