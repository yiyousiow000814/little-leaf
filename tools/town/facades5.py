"""Dimensioned PR 740 homes. Map-centred geometry with independent local elevations."""
from math import atan2, sin, cos, pi, ceil, radians
import json
import mesh
from mesh import shade

WALLS=dict(sto='c3bcb8',glb='8fb1bc',gr='3f8a78',noW='3f8a78',g0='b3a78f',g1='a89d88',g2='bcae92',h0='d3bf98',h1='c8b48f',h2='dccaa6',
 p0='e0d2b4',p1='d8c09a',p2='d9b99a',p3='cfc7b0',p4='c9a988',br0='a8694f',fr='efe3cc',
 w0='e6d3b0',w1='e3c79c',w2='e8dcc4',w3='dfb58c',w4='d99f80',w5='cf8a5c',w6='c9b58f',
 pl0='efdfc2',pl1='eddab8',pl2='fbf4e4',wa0='f6e8cf',wa1='e9dccb',wa2='cfdad0',slp='80604f')
TILES=dict(sto='c3bcb8',lfg='96ad65',cu0='a3c9bd',cu1='93bdb2',cu2='b6d3c6',cuN='cfa58c',ro='8a5f4c',ro1='7a6354',ro2='96705a',ro3='6f675c',tile0='66789a',tile1='5f7194',tile2='7383a2',rf0='cf6a54',rf1='da806a',rf2='b45c4c')
SEA=dict(ro='b5714a',ro1='a96a4a',ro2='c08560')
GREEN='3f8a78'
WOOD='6b4636'
PLACES={'旧城区':1305,'海边小镇':877,'枫林城':2365,'长桥镇':279,'小叶镇':1967,'沙漠绿洲':506,'樱花小镇':806,'云端城市':614}

class Local(mesh.Frame):
    """+u goes right. The map v axis points into the house, reversing handedness."""
    def at(self,x,y,z=0):
        return self.x+x*self.c+y*self.s,self.y+x*self.s-y*self.c,self.h+z
    def sub(self,x=0,y=0,z=0,a=0,key=None):
        return Local(*self.at(x,y,z),self.a-a,key or self.key)
    def tri(self,a,b,c,col,solid=False):
        super().tri(a,c,b,col,solid)
    def panel(self,x,y,z,w,h,c):
        self.q((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h),c)

def load(d):
    if d.name not in PLACES:return {}
    folder=d/'房子设计'
    files=sorted((folder/'房子').glob("*.json"))
    extras=[folder/'大房子.json',folder/'公共房子/公共房子.json']
    levels={row[0]:row[1] for row in json.loads((d/'地图'/'房子高度.json').read_bytes())['房子']}
    data={}
    for path in files+extras:
        if not path.exists():continue
        source=json.loads(path.read_text('utf-8-sig'))
        for h in source.values() if isinstance(source,dict) else source:
            h['_place']=d.name
            k=h['编号']
            pos=h['位置']
            pos['一楼地板海拔']=levels[k if k in levels else k//100]
            if path in extras:h['_public']=True
            if k==410 and k in data:
                data[k].setdefault('_also',[]).append(h)
            else:data[k]=h # 4596 has a more recent public interior and elevation.
    # Four room records moved into multi-building designs after 913c9118.
    # Do not generate their obsolete entrances on top of the main facilities.
    retired = {'旧城区':{2338,2334},'海边小镇':{8758,62}}.get(d.name,set())
    expected = PLACES[d.name]
    if (folder/'大房子/大房子.json').exists():
        expected -= len(retired-data.keys())
    assert len(data)==expected,(d.name,len(data))
    for h in data.values():
        if h.get('跟左边打通'):
            ids=h['同一栋']
            left=data[ids[ids.index(h['编号'])-1]]
            left['跟右边打通']=h['跟左边打通']
    if d.name=='云端城市':
        for h in json.loads((folder/'水箱.json').read_text()):
            h.update(_place=d.name,位置={'门面正中':h['中心'],'往右':[1,0],'一楼地板海拔':levels[h['编号']]})
            data[h['编号']]=h
    return data

def jamb(f,x,z,w,h,trim,c):
    # A projecting stone or timber reveal outside the recessed glass.
    for side in (-1,1):
        u=x+side*(w+trim)/2
        f.panel(u,-.054,z,trim,h,c)
        u=x+side*w/2
        f.q((u,-.054,z),(u,.14,z),(u,.14,z+h),(u,-.054,z+h),shade(c,.8))
    f.panel(x,-.054,z+h,w+2*trim,trim,c)
    f.q((x-w/2,-.054,z+h),(x+w/2,-.054,z+h),(x+w/2,.14,z+h),(x-w/2,.14,z+h),shade(c,.73))

def arch(f,x,z,w,h,trim,c):
    r=min(w*.5,h*.24)
    for side in (-1,1):f.panel(x+side*(w+trim)/2,-.061,z,trim,h-r,c)
    for i in range(9):
        def pt(k,depth):
            t=k*pi/9
            return (x+(w*.5+depth)*cos(t),-.061,z+h-r+(r+depth)*sin(t))
        a,b=pt(i,0),pt(i+1,0)
        f.q(a,pt(i,trim),pt(i+1,trim),b,shade(c,1 if i%2 else .94))
        f.q(a,b,(b[0],-.06,z+h+trim),(a[0],-.06,z+h+trim),c)

def window(f,s,p,base):
    from facade_trim import flower,balcony
    x=s['中'];z=base+s.get('底',0);w,h=s['宽'],s['高']
    style=s['式']
    old,sea,maple,rail=p['flags']
    c='cdbd9d' if old else WOOD if maple else 'fbf3e2' if rail else 'ece6d6'
    if p.get('pink'):c='d8ae82'
    if p.get('leaf'):c='f8f2e4'
    if s.get('花箱'):
        f.b(x,-.15,z-.12,w,.22,.2,'927052')
        for i in (-1,0,1):flower(f,x+i*.28*w,-.17,z,.63)
    if style=='钟面':
        f.rod((x,0,z+h/2),(x,-.1,z+h/2),w*.48,'fff8db',n=24)
        for a,b in ((.18,.32),(-.26,.13)):f.rod((x,-.12,z+h/2),(x+a*w,-.12,z+h/2+b*h),.052,'524738',n=4)
        return
    if '店面' in style and not old:c=GREEN if rail else p['paint'] if sea else WOOD
    t=.13 if old else .09 if rail else .08
    if '石拱'in style or s.get('拱') or '拱'in style:arch(f,x,z,w,h,t,c)
    else:jamb(f,x,z,w,h,t,c)
    if '没有玻璃'in style or '店面开口'in style:return
    if '堵起'in style:
        f.panel(x,.045,z,w,h,WALLS.get(s.get('料'),'c8b48f'))
        return
    f.sub(key='Pane5').panel(x,.12,z,w,h,'adc7ce')
    sill=.5 if '大玻璃'in style else .12
    f.q((x-w/2-t,-sill,z),(x+w/2+t,-sill,z),(x+w/2+t,.15,z),(x-w/2-t,.15,z),c)
    f.panel(x,-sill,z-.09,w+2*t,.09,shade(c,.81))
    count=2
    if maple:count=max(2,round(w/s.get('格',.45 if '店面'in style else .2)))
    elif '店面'in style:count=3 if old else max(2,round(w/(.8 if rail else .7)))
    elif rail and w>1.2:count=3
    if maple and '店面' not in style:f.panel(x,.103,z,w,h*.49,'f8efda')
    for i in range(1,count):f.panel(x+w*(i/count-.5),.078,z,.036 if maple else .053,h,c)
    for a in ((.33,.67) if sea and '店面' not in style else (.5 if maple else .62 if old else .72,)):
        f.panel(x,.073,z+h*a,w,.055,c)
    if '窗板'in s:
        for side in (-1,1):
            u=x+side*(w*.75+t)
            f.b(u,-.064,z+h*.5,w*.49,.054,h,s['窗板'])
            for i in range(1,8):
                f.panel(u,-.094,z+h*i/8,.42*w,.03,shade(s['窗板'],.72))
    if s.get('花盆'):flower(f,x,-.24,z-.1,.92)
    if s.get('阳台'):balcony(f,x,z,s['阳台'])

def door(f,s,p,base):
    x=s['中'];w,h=s['宽'],s['高'];style=s['种']
    old,sea,maple,rail=p['flags']
    c='8a6a4b' if '后门' in style else p['door']
    trim='cdbd9d' if old else WOOD if maple else GREEN if rail else 'fbf3e2'
    if '石拱'in style or s.get('拱') or '拱'in style:arch(f,x,base,w,h,.2,trim)
    else:jamb(f,x,base,w,h,.12 if rail else .1,trim)
    if '敞开' in style or '开着' in style or '拱洞' in style or '门洞' in style:return
    g=f.sub(x,.105,base,key='Timber')
    gl='玻璃'in style or '推拉'in style
    t=.85 if gl else h
    g.b(0,0,t/2,w,.06,t,c)
    if gl:g.sub(key='Pane5').panel(0,.01,t,w,h-t,'a9c0c2')
    for j in range(1,6):
        g.panel(w*(j/6-.5),-.031,0,.034 if gl else .012,h,shade(c,.77))
    if rail:g.sub(key='Pane5').panel(0,-.044,h-.35,w,.31,'bddcdc')
    if '石拱' in style:
        g.panel(0,-.043,.3,w,.07,'453c38')
        g.panel(0,-.043,h-.62,w,.07,'453c38')
    g.b(w*.32,-.082,1,.16,.09,.055,'cda456')

def face(f,x0,x1,y0,y1,side):
    if side=='S':return f.sub(0,y0),x0,x1,1
    if side=='N':return f.sub(0,y1,a=pi),-x1,-x0,-1
    if side=='E':return f.sub(x1,0,a=pi/2),y0,y1,1
    return f.sub(x0,0,a=-pi/2),-y1,-y0,-1

def wall(f,lo,hi,z,top,t,c,holes):
    # Sweep strips between reveals. Return faces close the actual wall thickness.
    def piece(a,b,bot,end):
        if b-a<.001 or end-bot<.001:return
        f.panel((a+b)/2,0,bot,b-a,end-bot,c)
        f.panel((a+b)/2,t,bot,b-a,end-bot,'e8ddc5')
    spans=[(max(lo,a),min(hi,b),max(z,bottom),min(top,end)) for a,b,bottom,end in holes
           if b>lo and a<hi and end>z and bottom<top]
    cuts=sorted({lo,hi,*(v for a,b,_,_ in spans for v in (a,b))})
    for a,b in zip(cuts,cuts[1:]):
        floor=z
        for bottom,end in sorted((u,v) for x,y,u,v in spans if x<b and y>a):
            piece(a,b,floor,bottom)
            floor=max(floor,end)
        piece(a,b,floor,top)
    for a,b,bottom,end in spans:
        for x in (a,b):f.q((x,0,bottom),(x,t,bottom),(x,t,end),(x,0,end),c)
        for u in (bottom,end):f.q((a,0,u),(b,0,u),(b,t,u),(a,t,u),c)

def walls(f,h,p,rect,block,idx,level,top):
    old,sea,maple,rail=p['flags']
    e=h['外观'];z=level['底'];mat=level['料'];c=WALLS[mat]
    for side in 'SNEW':
        g,l,r,sign=face(f,*rect,side)
        g.key='Stone' if mat[0] in 'ghb' else 'Timber' if mat=='slp' else 'Walls'
        if p.get('pink'):c={'pl0':'fbf4e8','pl1':'f6ead8','pl2':'fffbf4'}.get(mat,c)
        if p.get('leaf') and not idx and side=='S' and not block and e.get('店面'):c=e['店面']['颜色']
        joined=not block and ((side=='W' and h['左边贴着同一栋']) or (side=='E' and h['右边贴着同一栋']))
        openings=[]
        for typ,func in (('门',door),('窗',window)):
            for s in e[typ]:
                if s['面']!=side or s.get('块',0)!=block or s['层']!=idx+1:continue
                center=sign*s['中'];bottom=z+s.get('底',0)
                if '堵起' not in s.get('式',''):
                    openings.append((center-s['宽']/2,center+s['宽']/2,bottom,bottom+s['高']))
                func(g,dict(s,中=center),p,z)
        if idx<len(h.get('里面') or []):
            for s in h['里面'][idx].get('内门',[]):
                if s['向']!=('u' if side in 'SN' else 'v'):continue
                normal=rect['WESN'.index(side)]
                if abs(s['在']-normal)>.45:continue
                x=sign*s['中']
                openings.append((x-s['宽']/2,x+s['宽']/2,z,z+s['高']))
        if joined and idx==0:
            b=h.get('跟左边打通' if side=='W' else '跟右边打通')
            if b:openings.append(tuple(sorted((sign*b['从'],sign*b['到'])))+(z,b['高']))
        wall(g,l,r,z,top,.2 if joined else h.get('外墙厚',.4) if not idx else .35 if p.get('dune') else .4,c,openings)
        if joined:continue
        x=(l+r)/2
        if idx==0:
            height=.28 if maple else .3 if sea else .95 if rail else .15
            start=l
            for a,b,bot,end in sorted(openings+[(r,r,0,0)]):
                if bot>=height:continue
                stop=min(a,r)
                if stop>start:g.sub(key='Stone').panel((start+stop)/2,-.018,-.015,stop-start,height,'d3ccbd' if maple else 'b3a994')
                start=max(start,b)
        if mat=='fr' or maple:
            w=.14 if mat=='fr' else .16
            posts=max(1,round((r-l)/1.15)) if mat=='fr' else max(1,round((r-l)/3)) if side in 'EW' else 1
            for j in range(posts+1):
                u=l+.08+(r-l-.16)*j/posts
                if not any(a-.07<u<b+.07 for a,b,_,_ in openings):g.b(u,-.042,(z+top)/2,w,.106,top-z,'5a4433' if old else WOOD)
            for y in ([z+.07,z+.85,top-.1] if mat=='fr' else [top-.1]):
                start=l
                for a,b,bot,end in sorted(openings):
                    if not bot<y<end:continue
                    if a>start:g.panel((a+start)/2,-.047,y-.07,a-start,.14,WOOD)
                    start=max(start,b)
                if r>start:g.panel((r+start)/2,-.047,y-.07,r-start,.14,WOOD)
        if old and idx and not block and e['层'][idx-1]['料']!=mat:
            g.b(x,-.023,z,r-l,.056,.14,'b3a58a')
        if side=='S' and level['前墙伸出'] and not block and idx==1:
            for i in range(max(1,int((r-l)/.9))):g.b(l+.3+i*.9,.14,z-.08,.15,.51,.16,'5a4433')

def build(h,terrain):
    pt=h['位置'];base=pt['一楼地板海拔'];dx,dy=pt['往右']
    f=Local(*pt['门面正中'],base,atan2(dy,dx),'Walls')
    from facade_extensions import prepare,finish
    for part in h.get('_also',[]):build(part,terrain)
    bridge=h['_place']=='小叶镇' and h['编号']==13308
    if bridge:
        # The listed ground floor is the station ground datum. The bridge
        # itself must meet the existing lifts above the tracks.
        f=f.sub(0,0,70.93-base)
        e=h['外观']
        e['窗']=[s for s in e['窗'] if not
                 (s['面']=='W' and min(abs(s['中']-x) for x in (10.5,20.,28.7))<2.3
                  or s['面']=='E' and abs(s['中']-20)<2.3)]
        for side,x,w in [('W',10.5,2.05),('W',28.7,2.05),('W',20.,2.74),('E',20.,2.74)]:
            e['门'].append(dict(面=side,中=x,宽=w,高=2.55,层=1,种='敞开'))
    elif '外观' in h and not h.get('_custom_landing'):
        from entrance_steps import landing
        landing(h,f,terrain)
    if h['_place']=='云端城市':
        from facade_cloud import cloud
        cloud(f,h,terrain)
        return base
    from facade_trim import details,roof
    flags=[h['_place']==v for v in ('旧城区','海边小镇','枫林城','长桥镇')]
    e=h['外观'];w,d=h['宽'],h['深']
    p=dict(flags=flags,paint=e.get('窗板颜色',WOOD),door=e.get('门颜色',WOOD))
    if prepare(h,f,p,terrain):return base
    for i,r in enumerate([e['屋顶']]+e['块屋顶']):
        box=(-w/2,w/2,0,d) if not i else (r['范围'][0],r['范围'][2],r['范围'][1],r['范围'][3])
        a,b,y0,y1=box
        z=min(-.15,min(terrain(*f.at(x,y)[:2]) for x in (a,b) for y in (y0,y1))-base-.13)
        if bridge:
            z=-.225
            for v in (5.2,17.85,26.45,43.7):
                f.b(0,v,-.33,w,.52,.3,'538777')
                for u in (-6.4,6.4):
                    foot=terrain(*f.at(u,v)[:2])-f.h-.63
                    f.b(u,v,(foot-.37)/2,.46,.47,-foot-.37,'37625c')
                    for sign in [-1,1]:
                        f.rod((u,v,-1.31),(u,v+sign*1.17,-.26),.077,'467166',n=4)
        if h['编号']==409 and h['_place']=='长桥镇':
            f=f.sub(0,0,7.4)
            z=-.18
        f.sub(key='Stone').b((a+b)/2,(y1+y0)/2,z/2,b-a,y1-y0,-z,'b3a994')
        levels=e['层'][:r.get('层',len(e['层']))]
        for ix,level in enumerate(levels):
            surf=level if not i else dict(level,料=r['料'],前墙伸出=0)
            rect=(a,b,y0-surf['前墙伸出'],y1)
            top=r['檐口'] if ix==len(levels)-1 else levels[ix+1]['底']
            walls(f,h,p,rect,i,ix,surf,top)
        roof(f,h,p,r,rect,i)
    details(f,h,p)
    finish(h,f,p)
    if h['_place']=='小叶镇' and h['编号']==1929:
        freight_gap()
    return base

def freight_gap():
    # The platform-side freight warehouse footprint includes the independent
    # east station entrance. Trim the two wings at the entrance party walls.
    def keep(a,b,c,*color):
        for edge,sign in ((7100.75,-1),(7117.04,1)):
            poly=[]
            for p,q in ((a,b),(b,c),(c,a)):
                inside=(p[1]-edge)*sign>=0
                if inside:poly.append(p)
                if inside!=((q[1]-edge)*sign>=0):
                    k=(edge-p[1])/(q[1]-p[1])
                    poly.append(tuple(u+(v-u)*k for u,v in zip(p,q)))
            for i in range(1,len(poly)-1):
                yield (poly[0],poly[i],poly[i+1],*color)
    for group in [*mesh.groups.values(),mesh.collision]:
        group[:]=[t for a in group for t in keep(*a)]
    f=mesh.Frame(9361.5,0,65.7,0,'Walls')
    for y in (7100.74,7117.05):
        f.b(0,y,2.30,9,.12,4.6,'d6ccb7')
        f.tri((-4.5,y,4.6),(4.5,y,4.6),(0,y,6.3),'d6ccb7')
