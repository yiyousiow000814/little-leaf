"""Bake outdoor buildings in #740 world coordinates. Run with the codex folder."""
import json
from math import atan2, cos, sin, pi, tau, ceil, hypot
from pathlib import Path
import sys
import shapely as sh

from cape import BASE, Topo, anchor, emit, mesh, read
from facades5 import Local, face, wall
from mesh import shade
from south_large import entry, features, window
import outland_hardware
import granary

TARGET = BASE/'outland'
OPEN = {'没有门扇的门口', '没有门扇的拱口', '石拱门'}


def color(code):
    return {'gl':'add5dc','br0':'a8694f'}.get(code,code.split('#')[-1])


def surround(f, part, h, topo):
    w, height = part['宽'], part['高']
    style, colors = part['式'], h['颜色']
    arch = '拱' in style
    if part.get('大门'):
        if style not in OPEN:
            entry(f,part,colors,topo)
        f.b(0,.18,-.028,w,.48,.056,'aba08e')
    else:
        window(f,part,colors)
        trim = color(colors['窗框'])
        if style in ('木格纸窗','铁框大玻璃','上下拉的格窗','店面宽窗'):
            bars = max(2,round(w/(.26 if style=='木格纸窗' else .65)))
            for j in range(1,bars):
                f.b(w*(j/bars-.5),.056,height/2,.034,.055,height,trim)
            for j in ([.32,.66] if style=='木格纸窗' else [.58]):
                f.b(0,.06,height*j,w,.04,.037,trim)
    if arch:
        r = min(.48*height,w*.5)
        trim = color(colors['石线和框'])
        for i in range(12):
            a,b = pi*i/12,pi*(i+1)/12
            f.rod((r*cos(a),-.024,height-r+r*sin(a)),
                  (r*cos(b),-.024,height-r+r*sin(b)),.074,shade(trim,1-.035*(i%3)),n=6)
        for side in [-1,1]:
            f.b(side*(r+.032),-.015,(height-r)*.5,.132,.17,height-r,trim)


def openings(h):
    for level in h['里面']:
        for item in level['窗']+[d for d in level['门'] if d.get('大门')]:
            bottom = level['地板高'] + item.get('底',0)
            yield item, bottom, bottom+item['高']


def rectangular(f,h,tier,slots):
    if tier.get('四面敞开'):
        return
    a,b,c,d = tier['范围']
    bottom,top=tier['底'],tier['顶']
    for side in 'SNEW':
        g,lo,hi,sign=face(f,a,c,b,d,side)
        plane=tier['范围']['WSEN'.index(side)]
        holes=[]
        thickness=.26
        for item,z,end in slots:
            x=sign*item['中']
            # Three secondary entrances face a separate adjoining wing.
            # Match the opening in that wall as well.
            if (h['编号'] in (13108,13247,13433) and item.get('大门')
                    and (side,item['面']) in [('S','N'),('W','E')]
                    and 0<plane-item['在']<.51 and lo<x<hi):
                holes.append((x-item['宽']/2,x+item['宽']/2,z,end))
            if side!=item['面'] or abs(plane-item['在'])>.16 or not lo<=x<=hi:
                continue
            if h['编号']==13642 and not item.get('大门'):
                # Stone frames in the tool shed project 5 cm past the facade.
                # Measure from the frame and allow a 12 mm return over the plaster.
                thickness=item['墙厚']-abs(plane-item['在'])+.012
                half=item['宽']/2-.014
                holes.append((x-half,x+half,z+.008,end-.008))
            else:
                holes.append((x-item['宽']/2,x+item['宽']/2,z,end))
                thickness=item.get('墙厚',thickness)
        # Remove the parts inside intersecting wings. An inner partition
        # belongs to the room plan, never to both exterior volumes.
        peer_cuts=[]
        for peer in h['体量']:
            if peer is tier or peer.get('四面敞开') or peer.get('圆，几条边'):
                continue
            u,v,m,n=peer['范围']
            if u>=a and m<=c and v>=b and n<=d:
                continue
            k,l,r,t=(u,m,v,n) if side in 'SN' else (v,n,u,m)
            if r-.001<=plane<=t+.001 and (r<plane-.001 or side in 'NE') and (t>plane+.001 or side in 'SW'):
                peer_cuts.append((*sorted((k*sign,l*sign)),peer['底'],peer['顶']))
        spans=[bottom]+[q['地板高'] for q in h['里面'] if bottom<q['地板高']<top]+[top]
        for j,(z,end) in enumerate(zip(spans,spans[1:])):
            mat=tier['墙料'][min(j,len(tier['墙料'])-1)]
            g.key='Pane5' if mat=='gl' else 'Walls'
            # Partition overlapping volumes without adding a reveal across the room.
            mask=sh.box(lo,z,hi,end)
            if peer_cuts:
                mask=mask.difference(sh.union_all([sh.box(l,b0,r,t0) for l,r,b0,t0 in peer_cuts]))
            # A notch may leave a U-shaped remnant. Decompose into exact
            # strips so the thin lintel never seals the entire passage.
            cuts=sorted({lo,hi,*(x for cut in peer_cuts for x in cut[:2] if lo<x<hi)})
            strips=(piece for left,right in zip(cuts,cuts[1:])
                    for piece in sh.get_parts(mask.intersection(sh.box(left,z,right,end))))
            for segment in strips:
                if segment.area<.001:continue
                x0,z0,x1,z1=segment.bounds
                wall(g,x0,x1,z0,z1,thickness,color(mat),holes)
                if h['编号'] in (13866,13867):
                    granary.siding(g,side,x0,x1,tier,holes,color(mat))
                elif mat.startswith('v:'):
                    for i in range(1,ceil((x1-x0)/.28)):
                        px=x0+i*.28
                        if not any(l-.025<px<r+.025 for l,r,_,_ in holes):
                            g.b(px,-.004,(z0+z1)*.5,.012,.012,z1-z0,shade(color(mat),.84))


def round_wall(f,x,y,z,h,r,r2,n,col,slots):
    """Open tapered light towers at their real sill. Never cap through a stair."""
    # Use the same tessellation for all adjoining paint bands, even above
    # the lintel. Different chords on either side open pinholes at grazing angles.
    n=max(n,160)
    cx,cz,_=f.at(x,y)
    f=f.sub(key=('drum',cx,cz,(r-r2)/h))
    cuts={z,z+h}
    holes=[]
    for d,b,t in slots:
        if t<=z or b>=z+h:continue
        a={'S':-pi/2,'N':pi/2,'W':pi,'E':0}[d['面']]
        holes.append((a,d['宽']/2,b,t))
        cuts.update([max(z,b),min(z+h,t)])
    def vertex(angle,level):
        radius=r+(r2-r)*(level-z)/h
        return x+radius*cos(angle),y+radius*sin(angle),level
    angles={i*tau/n for i in range(n+1)}
    for a,w,l,u in holes:
        da=w/min(r,r2)
        angles.update([(a-da)%tau,(a+da)%tau])
    for b,t in zip(sorted(cuts),sorted(cuts)[1:]):
        arcs=[(a,w/min(r,r2)) for a,w,l,u in holes if l<t and u>b]
        for i,j in zip(sorted(angles),sorted(angles)[1:]):
            if any(abs(((i+j)*.5-a+pi)%tau-pi)<da for a,da in arcs):continue
            f.q(vertex(i,b),vertex(j,b),vertex(j,t),vertex(i,t),col)


def roof(f,tier,trim):
    spec=tier['屋顶']
    if not spec:return
    a,b,c,d=tier['范围']
    kind=spec['形']
    along=spec.get('屋脊沿','u')=='u'
    q=f.sub((a+c)*.5,(b+d)*.5,tier['顶'],a=0 if along else pi/2,key='Pane5' if spec['料']=='gl' else 'Roofs')
    w,l=(c-a,d-b) if along else (d-b,c-a)
    r=spec['升高']
    col=color(spec['料'])
    edge=spec.get('出檐',0)
    if kind.startswith('平'):
        q.b(0,0,.5*r if kind=='平板棚顶' else -.055,w+2*edge,l+2*edge,r if kind=='平板棚顶' else .11,col)
        if kind.startswith('平屋顶'):
            for side in [-1,1]:
                q.b(side*(w-.15)/2,0,r/2,.15,l,r,col)
                q.b(0,side*(l-.15)/2,r/2,w,.15,r,col)
        return
    if kind in ('圆顶','圆锥顶'):
        radius=w*.5+edge
        n=10 if kind=='圆顶' else 1
        for j in range(n):
            u,v=j*pi/(2*n),(j+1)*pi/(2*n)
            q.rod((0,0,r*sin(u)),(0,0,r*sin(v)),radius*cos(u),col,max(.008,radius*cos(v)),n=32)
        return
    if kind=='圆拱长顶':
        for i in range(20):
            def pt(s,j):return (s*w/2,l/2*cos(pi*j/20),r*sin(pi*j/20))
            q.q(pt(1,i),pt(-1,i),pt(-1,i+1),pt(1,i+1),col)
        return
    # Meet the wall at z=0 even when the roof projects beyond it.
    u,v=w/2+edge,l/2+edge
    hip=kind=='四面坡'
    ridge=max(.01,u-min(u,v)*.82) if hip else u
    e=-edge*r/(l/2)
    for s in [-1,1]:
        points=[(-ridge,0,r),(ridge,0,r),(u,s*v,e),(-u,s*v,e)]
        if s>0:points.reverse()
        planes=[points]
        if hip:planes.append([(ridge*s,0,r),(s*u,-v,e),(s*u,v,e)])
        elif not tier.get('四面敞开'):
            q.tri((s*w/2,-l/2,0),(s*w/2,l/2,0),(s*w/2,0,r),color(tier['墙料'][-1]))
        for plane in planes:
            inner=[(x,y,z-.085) for x,y,z in plane]
            draw=q.q if len(plane)==4 else q.tri
            draw(*plane,col)
            draw(*inner[::-1],shade(trim,.84))
            for i in range(len(plane)):
                q.q(plane[i-1],plane[i],inner[i],inner[i-1],trim)
        if hip:
            for t in [-1,1]: q.rod((s*ridge,0,r),(s*u,t*v,e),.065,shade(col,.81))
        if kind=='玻璃两面坡':
            for i in range(1,ceil(w/1.4)):
                x=-w/2+i*1.4
                q.sub(key='Iron').rod((x,0,r),(x,s*v,e),.035,trim)
        elif w<28:
            for i in range(1,ceil(v/.38)):
                t=i*.38/v
                x=ridge+(u-ridge)*t
                q.rod((-x,s*v*t,r+(e-r)*t),(x,s*v*t,r+(e-r)*t),.019,shade(col,.89),n=5)
    q.rod((-ridge,0,r),(ridge,0,r),.086,shade(col,.87),n=8)

def split_plinth(f,p,slots,h):
    # Short ribbons of stone on a station facade must end at both jambs.
    x,y,u,v=p['范围']
    z=p['底']
    high=z+p['高']
    col=color(p['料'])
    # Tower drawings include a solid red dummy panel in front of the
    # working door. Keep its masonry head and jambs, never a second leaf.
    if h['体量'][0].get('圆，几条边') and x<0<u and y<0 and v<1 and high>1.8 and 0<=z<.2:
        if v<0:
            return
        cap=max((end for door,start,end in slots if door.get('大门') and start<.2),default=high)
        if cap<high:
            # Stop the jambs below the head. Let the timber lining sit proud
            # of the stone instead of occupying the same three reveal planes.
            f.b((x+u)/2,(y+v)/2,(high+cap)/2,u-x,v-y,high-cap,col)
            high=cap
            for door,start,end in slots:
                if door.get('大门') and start<.2 and door['面']=='S':
                    # Return the sealed timber casing to the inside plaster.
                    # Cover the cut face but keep the clear swing of the leaf.
                    back=door['在']+door['墙厚']-.021
                    start=door['在']+.047
                    if back>start:
                        for side in (-1,1):
                            f.b(side*(door['宽']/2+.011),(back+start)/2,cap/2,
                                .049,back-start,cap,'917052')
                        f.b(0,(back+start)/2,cap+.021,door['宽']+.071,back-start,.057,'917052')
                    for side in (-1,1):
                        inner=door['宽']/2+.018
                        extent=(u if side==1 else -x)-inner
                        if extent>0:
                            f.b(side*(inner+extent/2),(y+v)/2,(z+cap)/2,extent,v-y,cap-z,col)
                    return
    horizontal=u-x>v-y
    l,b,r,t=(x,y,u,v) if horizontal else (y,x,v,u)
    span=[(l,r)]
    if t-b<.65:
        # An open elevated deck is not a ground-floor plinth. The first
        # stairs below it must retain their surveyed depth and width.
        if 0<=z and high<=.5:
            for tier in h['体量']:
                if h['编号'] in (13292,13258,13237,13298,13459) and tier.get('四面敞开') and tier['底']>high:continue
                a0,b1,a1,b2=tier['范围']
                if not horizontal:a0,b1,a1,b2=b1,a0,b2,a1
                if b1+.05<b and t<b2-.05:
                    span=[seg for i,j in span for seg in [(i,min(a0,j)),(max(a1,i),j)] if seg[1]>seg[0]]
        for door,start,end in slots:
            if (not door.get('大门') or start>=high or end<=z
                or horizontal != (door['面'] in 'SN')
                or not b-.08<door['在']<t+.08):
                continue
            a=door['中']-door['宽']*.5
            c=door['中']+door['宽']*.5
            span=[seg for i,j in span for seg in [(i,min(a,j)),(max(c,i),j)] if seg[1]>seg[0]]
    for i,j in span:
        a,b0,c,d=(i,b,j,t) if horizontal else (b,i,t,j)
        f.b((a+c)/2,(b0+d)/2,(z+high)/2,c-a,d-b0,high-z,col)


def outside(f,h,slots,topo):
    shared=[]
    # The two brass bars at station turnstiles rotate parallel to the lane.
    station = h['名字']=='进站口'
    if station:
        gate=topo.entrance(f.sub(0,1.375,0),3.1,2.15,'station')
    for p in h['外面的东西']:
        if station and p.get('底')==.75 and p.get('高')==.07:
            x,y,u,v=p['范围']
            sign=1 if u>0 else -1
            assert abs(u-x-.90)<.001 and abs(y-1.35)<.001
            with gate.part(sign*.10,0,sign) as arm:
                arm.b(sign*.45,0,.785,.90,.05,.07,color(p['料']))
                arm.b(0,0,.785,.085,.085,.13,'a97c43')
            continue
        typ=p['东西']
        if typ in ('家具','铺地'):continue
        z=p.get('底',0)
        x,y=p.get('u'),p.get('v')
        if typ=='方块':
            split_plinth(f,p,slots,h)
        elif typ=='圆柱' and p['半径']>2 and any(v.get('圆，几条边') for v in h['体量']):
            r=p['半径']
            if z<0 and z+p['高']<=.4:
                f.rod((x,y,z),(x,y,-.015),r,color(p['料']),n=160)
            else:
                # Source band heights round independently to centimetres.
                # Share the next surveyed ring rather than overlapping the paint.
                height=p['高']
                for nxt in h['外面的东西']:
                    if (nxt['东西']=='圆柱' and nxt['u']==x and nxt['v']==y
                        and nxt['半径']==p.get('上半径',r) and abs(nxt['底']-z-height)<.011):
                        height=nxt['底']-z
                        break
                round_wall(f,x,y,z,height,r,p.get('上半径',r),p.get('数',32),color(p['料']),slots)
        elif typ=='斜面':
            pts=p['点']
            for i in range(1,len(pts)-1):
                f.tri(pts[0],pts[i],pts[i+1],color(p['料']))
        elif typ=='花':
            for i in range(p['数']):
                a=2.4*i
                r=p['半径']*((i+.5)/p['数'])**.5
                q=f.sub(x+r*cos(a),y+r*sin(a),z)
                top=.32+.09*cos(i)
                q.rod((0,0,0),(0,0,top),.012,'618643',n=4)
                q.ball(0,0,.12,.091,'81974c',rz=1.45,n=5)
                q.ball(0,0,top,.068,p['颜色'][i%len(p['颜色'])],rz=.66,n=5)
        elif typ=='栏杆':
            a,b=p['起点']
            u,v=p['终点']
            height=p['高']
            n=max(1,ceil(hypot(u-a,v-b)/p['间距']))
            for j in range(n+1):
                px,py=a+(u-a)*j/n,b+(v-b)*j/n
                f.rod((px,py,z),(px,py,z+height),.041,'59493c')
            for level in [.45,1.]:
                up=z+height*level
                f.rod((a,b,up),(u,v,up),.038,'675548')
        elif typ=='烟囱':
            col=color(p['料'])
            f.b(x,y,z+p['高']/2,.56,.46,p['高'],col)
            f.b(x,y,z+p['高'],.67,.57,.13,shade(col,.8))
            f.b(x,y,z+p['高']+.068,.4,.31,.012,'4f4640')
        elif typ=='贴在墙上的假窗':
            a=p['在']
            g,_,_,sign=face(f,a,a,a,a,p['面'])
            g=g.sub(sign*p['中'],-.18,z)
            g.b(0,-.012,p['高']/2,p['宽'],.055,p['高'],'445566')
            window(g,p,h['颜色'])
        elif typ in ('灯泡','路灯'):
            if typ=='路灯':
                f.rod((x,y,z),(x,y,z+3),.076,'474a4a')
                z+=3
            f.sub(key='PorchLight').ball(x,y,z,p.get('半径',.24),p.get('颜色','ffebb5'),n=12)
        else:
            shared.append(dict(p,大小=p.get('大小',1),料='#'+color(p.get('料','#78533f'))))
    features(f,dict(h,外面的东西=shared),topo)


def build(h,topo):
    pose=h['位置']
    f=Local(*pose['门面正中'],pose['一楼地板海拔'],atan2(*pose['往右'][::-1]),'Walls')
    if h['编号']==13108:
        for w in h['里面'][0]['窗']:
            if w['面']=='S' and w['在']==8.45 and w['中']==-1.38:
                w['中']=-.2  # clear the connecting door
    slots=list(openings(h))
    silo = granary.applies(h)
    if silo:
        granary.fittings(f,h)
    for v in ([] if silo else h['体量']):
        if not v.get('四面敞开'):
            if v.get('圆，几条边'):
                a,b,c,d=v['范围']
                r=(c-a)/2
                round_wall(f,(a+c)/2,(b+d)/2,v['底'],v['顶']-v['底'],r,r,v['圆，几条边'],color(v['墙料'][0]),slots)
            else:
                rectangular(f,h,v,slots)
        roof(f,v,color(h['颜色']['檐口木板']))
    for p,z,_ in slots:
        a=p['在']
        g,_,_,sign=face(f,a,a,a,a,p['面'])
        surround(g.sub(sign*p['中'],0,z),p,h,topo)
    if not silo:
        outside(f,h,slots,topo)


def houses(folder):
    rows={}
    for part in ['散屋','三间小车坊']:
        for row in read(folder/'城外/房子'/part/'大房子.json'):
            key=row['编号']
            assert key not in rows or key==13330
            pose=row['位置']
            c,s=pose['往右']
            u,v=pose['往屋里']
            assert abs(hypot(c,s)-1)<.001 and abs(c+v)+abs(s-u)<.001
            rows[key]=row
    return rows


def main(root):
    rows=houses(root)
    TARGET.mkdir(exist_ok=True)
    meta=dict(anchors={},doors={},streams={},faces=0,details={})
    topo=Topo.__new__(Topo)
    with (TARGET/'shells.bin.tmp').open('wb') as fp:
        for key,h in rows.items():
            mesh.groups.clear()
            mesh.collision.clear()
            topo.doors=[]
            try:
                build(h,topo)
                details=outland_hardware.apply(h,topo)
                if details:meta["details"][key]=details
                offset=fp.tell()
                parts,box=emit(fp,mesh.groups)
                if granary.applies(h):granary.emit(fp,h,parts,box)
                doors=[door.encode(fp) for door in topo.doors]
                assert len(doors)==int(h['名字']=='进站口')+sum(bool(d.get('大门')) and d['式'] not in OPEN for d,_,_ in openings(h))
            except Exception:
                print('Failed',key,h['名字'])
                raise
            meta['anchors'][key]=anchor('large',h)
            meta['streams'][key]=[offset,parts,box]
            meta['doors'][key]=doors
            meta['faces']+=sum(n for _,n in parts)+sum(n for d in doors for leaf in d[7] for _,n in leaf[3])
    (TARGET/'index.json.tmp').write_bytes(json.dumps(meta,separators=(',',':')).encode())
    for item in ['shells.bin','index.json']:
        (TARGET/(item+'.tmp')).replace(TARGET/item)
    # These keys are shell byte offsets. They must change in the same bake.
    from shell_rebates import write_region
    write_region('outland', TARGET)
    print(len(rows),'exteriors',sum(map(len,meta['doors'].values())),'gates',meta['faces'],'faces')


if __name__=='__main__':
    main(Path(sys.argv[1]))
