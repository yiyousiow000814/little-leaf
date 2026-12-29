"""Read #740 star plans once, expansion of paired towers and shared public plans."""
import json
from pathlib import Path
from collections import defaultdict,Counter
from math import atan2,hypot,pi,cos,sin,ceil

def designs(base):
    path=Path(base)/'星川/房子设计'
    seen=Counter()
    for source in sorted((path/'房子').glob('*.json')):
        for h in json.loads(source.read_bytes()):
            key=h['编号']
            if '哪一半' in h:
                seen[key]+=1
                h['地图编号']=[key]
                h['编号']=10*key+seen[key]
            yield h
    for h in json.loads((path/'大房子/大房子.json').read_bytes()):
        if h['编号']==13307 and h['名字']=='星川中央大楼': h['编号']=1330702
        if h.get('同样的还有'):
            for entry in h['同样的还有']:
                yield dict(h,位置=entry,编号=entry['编号'],地图编号=[entry['编号']])
        else:
            yield h

from facades5 import Local,wall
from stream import Archive,jsonfile
from mesh import shade
import shapely as sh


def lid(f,loops,z,col):
    for loop in loops:
        p=sh.Polygon(loop)
        if not p.is_valid:p=p.buffer(0)
        for t in sh.constrained_delaunay_triangles(p).geoms:
            a,b,c,_=t.exterior.coords
            f.tri((*a,z),(*c,z),(*b,z),col)


def wall_frame(f,edge):
    a,b,c,d=edge
    return f.sub(a,b,0,atan2(d-b,c-a)),hypot(c-a,d-b)


def pane(g,x,z,w,h,trim,illuminated,divider=False):
    # Recess glazing behind a continuous lip and a raised sill.
    if divider and not illuminated:
        for sign in (-1,1):
            g.panel(x+sign*(w/2-.03),.11,z,.06,h,trim)
            g.panel(x,.11,z+(h-.06 if sign>0 else 0),w,.06,trim)
        g.sub(key='Pane5').panel(x,.12,z+.06,w-.12,h-.12,'abcadc')
    else:
        g.panel(x,.13,z,w,h,trim)
        # Encode half-hours and palette in one shared mesh per building.
        tone=(0,0,0)
        if illuminated:
            palette=['#ffc98a','#ffd6a0','#ffe6c0','#f3ead0']
            tone=(round(illuminated['开']*2),round(illuminated['关']*2),palette.index(illuminated['颜色'])+1)
        g.sub(key='StarPane').panel(x,.12,z+.06,w-.12,h-.12,tone)
    if w>1.:
        n=max(2,ceil(w/(1.5 if w>2.6 else .75)))
        for i in range(1,n):g.panel(x-w/2+w*i/n,.018,z,.059,h,trim)
        g.panel(x,.012,z+h*.76,w,.051,trim)
    if divider:
        g.b(x,-.03,z+.025,w+.075,.24,.06,'ddd6c6')


def threshold(g,x,entry,base=0):
    w,h=entry['宽'],entry['高']
    trim=entry.get('颜色','#5a686e')
    for i in (-1,1):
        g.b(x+i*w/2,0,base+h/2,.085,.28,h,trim)
    g.b(x,0,base+h,w+.085,.28,.1,trim)
    # Pocket doors sit in the open position, leaving a clear sightline.
    for s in (-1,1):
        g.b(x+w*.422*s,.03,base+h*.5,w*.14,.07,h-.02,trim)
        g.sub(key='Windows').panel(x+w*.427*s,-.012,base+h*.29,w*.102,h*.62,'89abba')
        g.b(x+w*.387*s,-.05,base+1.05,.033,.08,.45,'e5c880')
    n=entry.get('门前台阶',0)
    if n:
        span=entry['比路面高']/n
        for j in range(n):
            g.b(x,-.15-j*.3,base-j*span-.5*span,w+.35,.31,span,'cabda4')


def slopes(f,roof,z):
    for tile in roof.get('每块',[]):
        a,b,c,d=tile['范围']
        u,v=(a+c)/2,(b+d)/2
        along=tile.get('屋脊方向')=='前后'
        g=f.sub(u,v,z,pi/2 if along else 0,'Roofs')
        w,d=(c-a)/2,(d-b)/2
        if along:w,d=d,w
        e=tile.get('挑檐',.3)
        h=tile['屋脊比墙顶高']
        color=tile['颜色']
        hip='四面' in tile['形']
        x=max(.01,w-d*.78) if hip else w+e
        w+=e
        d+=e
        for s in (-1,1):
            g.q((-w*s,-d*s,0),(w*s,-d*s,0),(x*s,0,h),(-x*s,0,h),color)
            g.tri((s*w,-s*d,0),(s*w,s*d,0),(x*s,0,h),color if hip else 'd7cfba')
            g.b(0,d*s,0,2*w,.1,.16,shade(color,.78))
        g.b(0,0,h,2*x,.2,.17,shade(color,1.04))


def facade(f,h,grade):
    e=h['外观']
    wall_c=e['墙']['颜色']
    trim=e['窗框']['颜色']
    cornice=e['墙'].get('层间线')
    roof=e['屋顶']
    by=defaultdict(list)
    for kind in ('窗','橱窗','门','空调外机'):
        for it in e[kind]:
            by[it.get('层',1),tuple(it['墙'])].append((kind,it))
    for tier in h['轮廓']:
        bottom=h['每层'][tier['从层']-1]['地板']
        loops=tier['轮廓']
        level=h['每层'][tier['到层']-1]
        top=level['地板']+level['层高']
        lid(f,loops,top,'b6bec4')
        for loop in loops:
            for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]):
                edge=(a,b,c,d)
                g,w=wall_frame(f,edge)
                if w<.0001:continue
                if bottom==0:
                    z=min(grade(*g.at(k,0)[:2])-g.h for k in (0,w))-.12
                    g.panel(w/2,0,min(z,-.1),w,max(-z,.1),'948679')
                for i in range(tier['从层'],tier['到层']+1):
                    level=h['每层'][i-1]
                    z=level['地板']
                    end=z+level['层高']
                    holes=[]
                    for kind,item in by[i,edge]:
                        x=item.get('沿墙',item['中'])
                        lo=item.get('底',0)+z
                        if kind=='空调外机':
                            if .45<x<w-.45:
                                g.b(x,-.23,lo+.31,.87,.43,.62,'c5c5b9')
                                g.panel(x,-.451,lo+.095,.58,.43,'758087')
                            continue
                        width,height=item['宽'],item['高']
                        holes.append((x-width/2,x+width/2,lo,lo+height))
                        if kind=='门':threshold(g,x,item,z)
                        else:
                            pane(g,x,lo,width,height,trim,item.get('夜里'),i==1)
                            if item.get('浅阳台'):
                                k=item['浅阳台']
                                q=k['伸出']
                                g.b(x,-q*.5,z+.08,k['宽'],q,.16,'d5d6ce')
                                g.b(x,-q,z+k['栏杆高'],k['宽'],.052,.07,trim)
                                count=max(3,ceil(k['宽']/.34))
                                for j in range(count+1):
                                    g.panel(x-k['宽']/2+j*k['宽']/count,-q,z,.037,k['栏杆高'],trim)
                    if holes:wall(g,0,w,z,end,.25,wall_c,holes)
                    else:g.panel(w/2,0,z,w,end-z,wall_c)
                    if cornice and w>.25:
                        g.b(w/2,-.018,end-.12,w,.09,.13,cornice['颜色'])
                if tier['到层']==len(h['每层']) and roof.get('女儿墙'):
                    k=roof['女儿墙']
                    g.b(w/2,k['厚']/2,top+k['高']/2,w,k['厚'],k['高'],wall_c)
    slopes(f,roof,top)
    for k in roof.get('东西',[]):
        if '范围' not in k:continue
        a,b,c,d=k['范围']
        w,v=c-a,d-b
        ht=k['高']
        x,y=(a+c)/2,(b+d)/2
        if k['东西']=='水箱':
            f.rod((x,y,top),(x,y,top+ht),w/2,'a0b9c3',n=10)
            for dz in (.16,ht-.15):f.rod((x,y,top+dz),(x,y,top+dz+.06),w/2+.05,'627882',n=10)
        else:
            f.b(x,y,top+ht/2,w,v,ht,'acb1ac')
            f.b(x,y,top+ht,w+.1,v+.1,.08,'475f73' if k['东西']=='太阳能板' else '808889')
    for k in e['管子']:
        x,y=k['位置']
        f.b(x,y,(k['从']+k['到'])/2,k['粗'],k['粗'],k['到']-k['从'],'7f8589')
    for k in e['雨棚和布帘']:
        n=max(1,int(k['宽']/.33))
        w=k['宽']/n
        t=k['伸出']
        z=k['底']
        for j in range(n):
            x=k['中']-k['宽']/2+j*w
            y=k['在']
            col=k['颜色'][j%len(k['颜色'])]
            f.q((x,y-t,z),(x+w,y-t,z),(x+w,y,z+k['高']),(x,y,z+k['高']),col)
            f.panel(x+w/2,y-t,z-.12,w,.12,col)
    for k in e['招牌']:
        if k['种']=='转筒':continue
        x,y=k['中'],k['在']
        w,ht=k['宽'],k['高']
        t=k['伸出']
        z=k['底']+ht/2
        key='Walls'
        g=f.sub(x,y-t/2,z,pi/2 if t>w else 0)
        if t>w:w,t=t,w
        col=k.get('底色','#8e493b')
        g.b(0,0,0,w,t,ht,shade(col,.68))
        for side in (-1,1):
            g.sub(key=key).panel(0,(t/2+.008)*side,-ht*.44,w*.94,ht*.88,col)




def color(s):
    return s.split('#')[-1][:6] if '#' in s else {'gl':'69949f','con':'d3cfbe','slab':'b5ada2'}.get(s,'93a3ab')



def cap(f,tier,curves):
    spec=tier.get('屋顶')
    if not spec:return
    z=tier['顶']
    a,b,c,d=tier['范围']
    kind=spec['形']
    ht=spec['升高']
    tint=color(spec['料'])
    if kind=='平屋顶，一圈矮墙':
        for loop in curves:
            for p,q in zip(loop,loop[1:]+loop[:1]):
                g,w=wall_frame(f,(*p,*q))
                g.b(w/2,.08,z+ht/2,w,.16,ht,tint)
    elif '面坡' in kind:
        slopes(f,{'每块':[{'范围':tier['范围'],'形':kind,'屋脊方向':'左右' if spec.get('屋脊沿','u')=='u' else '前后',
                           '屋脊比墙顶高':ht,'颜色':tint,'挑檐':spec.get('出檐',0)}]},z)
    elif kind=='圆拱长顶':
        span=(c-a)/2
        over=spec.get('出檐',0)
        # Seven consecutive barrel vaults, with thin ribs at either end.
        g=f.sub((a+c)/2,b-over,z,0)
        length=d-b+2*over
        for i in range(20):
            u,v=pi*i/20.,pi*(i+1)/20.
            x,y=span*cos(u),span*cos(v)
            lo,hi=ht*sin(u),ht*sin(v)
            g.q((x,0,lo),(x,length,lo),(y,length,hi),(y,0,hi),tint)
            for edge in (0,length):
                g.q((x,edge,0),(x,edge,lo),(y,edge,hi),(y,edge,0),'70939e')
                g.rod((x,edge,lo),(y,edge,hi),.127,tint,n=6)
            if i%2==0:
                g.b(x,0,lo*.5,.069,.092,lo,'c7dadd')
        g.b(0,0,0,span*2,.28,.32,tint)
    elif kind=='平板棚顶':
        e=spec.get('出檐',0)
        f.b((a+c)/2,(b+d)/2,z+ht/2,c-a+e*2,d-b+e*2,ht,tint)
    else:
        n=1 if kind=='圆锥顶' else 8
        x,y,r=(a+c)/2,(b+d)/2,(c-a)/2
        for i in range(n):
            q,t=pi/2*i/n,pi/2*(i+1)/n
            f.rod((x,y,z+ht*sin(q)),(x,y,z+ht*sin(t)),r*cos(q),tint,r*cos(t),n=24)


def public(f,h):
    # Adjacent wings at a shared datum form a single shell. Interior contact
    # faces would otherwise obstruct the hospital wards and station hall.
    levels=defaultdict(list)
    for entry in h['体量']:
        levels[(entry['底'],entry['顶'])].append(entry)
    for tier in h['体量']:
        a,b,c,d=tier['范围']
        z=tier['底']
        ht=tier['顶']
        n=tier.get('圆，几条边')
        curves=tier.get('平面',[[(a,b),(c,b),(c,d),(a,d)]])
        if n:curves=[[(a+(c-a)*(.5+.5*cos(2*pi*i/n)),b+(d-b)*(.5+.5*sin(2*pi*i/n))) for i in range(n)]]
        linked=levels[z,ht]
        if len(linked)>1 and all('平面' not in peer and '圆，几条边' not in peer for peer in linked):
            if tier is not linked[0]:
                cap(f,tier,curves)
                continue
            body=sh.union_all([sh.box(*q['范围']) for q in linked])
            curves=[list(sh.geometry.polygon.orient(p).exterior.coords)[:-1] for p in sh.get_parts(body)]
        for loop in curves:
            for (x,y),(u,v) in zip(loop,loop[1:]+loop[:1]):
                g,w=wall_frame(f,(x,y,u,v))
                if w<.001:continue
                holes=[]
                for room in h['里面']:
                    base=room['地板高']
                    if base<z-.01 or base>=ht:continue
                    for it in room.get('窗',[])+room.get('门',[]):
                        if '在' not in it:continue
                        vertical=abs(x-u)<.001
                        if (it.get('向','v' if it.get('面','S') in 'WE' else 'u')=='v')!=vertical:continue
                        if abs(it['在']-(x if vertical else y))>.25:continue
                        k=(it['中']-y)*(1 if v>y else -1) if vertical else (it['中']-x)*(1 if u>x else -1)
                        if not 0<k<w:continue
                        l=it['宽']
                        lo=base+it.get('底',0)
                        holes.append((k-l/2,k+l/2,lo,lo+it['高']))
                        if '面' in it and '向' not in it:pane(g,k,lo,l,it['高'],'586468',False,True)
                        elif '没有' not in it['式']:threshold(g,k,it,base)
                col=color(tier['墙料'][0])
                if holes:wall(g,0,w,z,ht,.20,col,holes)
                else:g.panel(w/2,0,z,w,ht-z,col)
                if z==0:g.panel(w/2,0,-.75,w,.75,'918a82')
                if tier.get('楼层线'):
                    for r in h['里面']:
                        level=r['地板高']
                        if z<level<=ht:g.b(w/2,0,level,w,.22,.16,'dcd5c7')
        lid(f,curves,ht,'afbac1')
        cap(f,tier,curves)
    if h['编号']==176:return
    for ob in h['外面的东西']:
        typ=ob['东西']
        c=color(ob.get('料',ob.get('颜色','#b0ac9f')))
        z=ob.get('底',0)
        if typ in ('方块','铺地'):
            a,b,q,d=ob['范围']
            ht=ob.get('高',.045)
            f.b((a+q)/2,(b+d)/2,z+ht/2,q-a,d-b,ht,c)
        elif typ=='杆':f.rod(ob['起点'],ob['终点'],ob['半径'],c,n=6)
        elif typ=='圆柱':
            u,v=ob['u'],ob['v']
            f.rod((u,v,z),(u,v,z+ob['高']),ob['半径'],c,n=12)
        elif typ=='灯泡':f.sub(key='PorchLight').ball(ob['u'],ob['v'],z,ob['半径'],c)
        elif typ=='多边形块':
            top=z+ob['高']
            lid(f,ob['点'],top,c)
            for loop in ob['点']:
                for p,q in zip(loop,loop[1:]+loop[:1]):
                    f.q((*p,z),(*q,z),(*q,top),(*p,top),c)
        elif typ=='斜面':f.q(*ob['点'],c)
        elif typ=='钟面':
            x,y=(ob['中'],ob['在']) if ob['面'] in 'NS' else (ob['在'],ob['中'])
            g=f.sub(x,y,z,'SENW'.index(ob['面'])*pi/2)
            r=ob['半径']
            g.rod((0,0,0),(0,-.22,0),r,'3b484b',n=32)
            g.sub(key='PorchLight').rod((0,-.22,0),(0,-.24,0),.93*r,'ffedb8',n=32)
            for i in range(12):
                a=i*pi/6
                g.rod((r*.78*cos(a),-.25,r*.78*sin(a)),(r*.88*cos(a),-.25,r*.88*sin(a)),.03*r,'454d51')
            for u,v in [(.58,.49),(-.42,.2)]:g.rod((0,-.29,0),(u*r,-.29,v*r),.036*r,'2d3438')


def build(D,topo,out):
    a=Archive(out,'houses')
    anchors={}
    for h in designs(D.parent):
        key=h['编号']
        loc=h['位置']
        x,y=loc['门面正中']
        z=loc['一楼地板海拔']
        ang=atan2(*reversed(loc['往右']))
        f=Local(x,y,z,ang,'Walls')
        try:
            if '外观' in h:facade(f,h,topo.z)
            else:public(f,h)
        except Exception:
            print('Error',key,h.get('名字'),flush=True)
            raise
        anchors[str(key)]=[x,z,y,0,0,ang,'home',[x,y]]
        a.drain(key)
        if len(anchors)%250==0: print(len(anchors),a.count,flush=True)
    a.close(dict(anchors=anchors,count=len(anchors)))
