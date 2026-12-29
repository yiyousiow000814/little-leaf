"""Build individually streamable #740 house interiors, in metres (u, z, -v).
Usage: python tools/town/interior_bake.py <codex directory> [<district> ...]
"""
import json
import re
import struct
import sys
import zlib
from collections import Counter
from functools import lru_cache
from bisect import bisect_right
from math import pi, sin, cos, hypot, radians, atan2, ceil, dist
from pathlib import Path

import shapely as sh

PLACES = dict(zip('oldcity coast maple viaduct cloud'.split(),
                  '旧城区 海边小镇 枫林城 长桥镇 云端城市'.split()))
VILLAGES = dict(zip(
    'nori indigo cedar barley bamboo sail plum persimmon oyster aurora dairy fishnet snowgate resin'.split(),
    '潮见村 染井村 杉下村 麦笛村 竹里村 风渡村 东角村 枫脚村 东望港 极光湾 松林牧场 北角渔港 雪口驿 雾松哨'.split()))
PLACES.update(dict(zip('snow canopy kiln breeze crane fogport sheaves kasa onsen sylvan antler'.split(), '雪山村庄 森林小镇 红岩村 热带岛屿 白鹤城 灯河港 千层湾 雪笠村 雾泉乡 精灵森林 鹿鸣原'.split())))
from villages21 import PLACES as SURVEY21
VILLAGES.update({slug:k for k,slug in SURVEY21.items()})
PLACES.update(VILLAGES,wheat='麦丘村',leaf='小叶镇',oasis='沙漠绿洲',cherry='樱花小镇',antler='鹿鸣原')
OUT = Path(__file__).resolve().parents[2] / 'game/town/interior_data'
# Shader motif IDs. Instance color = pigment and motif, custom = contrasting dye.
WOOD, STONE, TILE, HEX, MAT, PLASTER, PAPER, RUG, GLOW, PICTURE, COPPER, DIRT, VERTICAL = range(13)
BEAM = '704731'
OAK = '986741'
BRASS = 'af7840'
BANDS = 'a9c0d2 c0b3cf ead69f e3b8a8 a5c6bb b9c9d6'.split()
CLOTH = 'a35748 668a87 d1a352 62829c 957699 6b8b78'.split()
WET = ('wc','bath','kitchen','laundry')
PACK = struct.Struct('<20f').pack


@lru_cache(None)
def dye(s):
    return tuple(b / 255 for b in bytes.fromhex(s.lstrip('#')))


def cut(rect, holes):
    cells = [rect]
    for x,y,u,v in holes:
        new = []
        for a,b,c,d in cells:
            if x>=c or y>=d or u<=a or v<=b:
                new.append((a,b,c,d))
                continue
            l,r=max(a,x),min(c,u)
            for p,q,w,t in ((a,b,l,d),(r,b,c,d),(l,b,r,min(y,d)),(l,max(v,b),r,d)):
                if w-p>.001 and t-q>.001:
                    new.append((p,q,w,t))
        cells = new
    return cells


def material(label):
    colors = re.findall('#([a-fA-F0-9]{6})',label)
    style = next((s for k,s in (('木',WOOD),('竹板',WOOD),('船板',WOOD),('草席',MAT),('六角',HEX),('砖',TILE),('土地',DIRT),('泥地',DIRT)) if k in label),STONE)
    return colors[0],style,colors[-1]


def arc(q, t, r):
    return q['心'][0]+r*cos(t), q['心'][1]+r*sin(t)


def arc_path(q, r):
    a,b = radians(q['起']), radians(q['止'])
    n = q['级数']
    return [arc(q,a+(b-a)*i/n,r) for i in range(n+1)]


class Home:
    def __init__(self, h, district):
        self.h=h
        self.district=district
        self.z=0
        self.mesh=[bytearray() for _ in range(5)]
        self.collider=[]
        self.lights=[]
        self.doors=[]
        self.totals=Counter()

    def add(self, kind, rows, c, style, alt, solid):
        buf=self.mesh[kind]
        if solid:
            self.collider.append([kind,len(buf)//80])
        buf.extend(PACK(*rows,*dye(c),style/255,*dye(alt or c),1.))

    def box(self,x,y,z,w,d,h,c,style=WOOD,alt=None,*,ang=0,solid=False,kind=0):
        if min(w,d,h)<.0005:
            return
        a,b=cos(ang),sin(ang)
        self.add(kind,(w*a,0,d*b,x, 0,h,0,self.z+z, -w*b,0,d*a,-y),c,style,alt,solid)

    def board(self,rect,z,h,*color,solid=False):
        a,b,c,d=rect
        self.box((a+c)/2,(b+d)/2,z+h/2,c-a,d-b,h,*color,solid=solid)

    def rod(self,p,q,r,c=BEAM,style=WOOD):
        x,y,z=p
        u,v,h=q
        a,b,e=u-x,h-z,y-v
        span=hypot(a,e)
        length=hypot(span,b)
        if length<.001:
            return
        i,k=(e/span,-a/span) if span>1.e-5 else (1,0)
        s=r*2/length
        self.add(1,(2*r*i,a,-k*b*s,(x+u)/2, 0,b,(k*a-i*e)*s,self.z+(z+h)/2,
                    2*r*k,e,i*b*s,-(y+v)/2),c,style,None,False)

    def slab(self, polygon, z, thick, c, style=WOOD, alt=None, solid=True):
        if not polygon.is_valid:
            polygon=polygon.buffer(0)
        for t in sh.constrained_delaunay_triangles(polygon).geoms:
            if t.area<.0000001:
                continue
            (x,y),(a,b),(u,v),_=t.exterior.coords
            if (a-x)*(v-y)<(b-y)*(u-x):
                a,b,u,v=u,v,a,b
            self.add(2,(a-x,0,x-u,x, 0,thick,0,self.z+z-thick/2, y-b,0,v-y,-y),
                     c,style,alt,solid)

    def lamp(self,x,y,h,cloud=False,extra=0):
        if cloud:
            z=2.15
            self.rod((x,y,z),(x,y,h+.60),.006,BEAM)
            self.box(x,y,z,.26,.26,.26,'fff1cf',GLOW,kind=3)
        elif self.district=='cherry':
            z=h-.62
            self.rod((x,y,z),(x,y,h+extra),.007,BEAM)
            self.box(x,y,z,.38,.38,.38,'fff0db',GLOW,kind=3)
            for dz in (-.185,.185):
                self.box(x,y,z+dz,.115,.115,.032,BEAM,kind=1)
        else:
            paper=self.district=='maple'
            z=h-(.75 if paper else .72)
            if self.district in VILLAGES:
                z=max(2.10,z)
            self.rod((x,y,z+.13),(x,y,h+extra),.007,BEAM)
            self.box(x,y,z+.15,.30 if paper else .12,.30 if paper else .12,.32 if paper else .09,
                     'ffebc5' if paper else BRASS,GLOW if paper else COPPER,kind=1)
            if not paper:
                self.box(x,y,z+.068,.35,.35,.156,BRASS,COPPER,kind=4)
                self.box(x,y,z,.15,.15,.16,'ffdf94',GLOW,kind=3)
            for q in (0,.304) if paper else (0,):
                self.box(x,y,z+q,.31 if paper else .36,.31 if paper else .36,.019,BEAM,kind=1)
        self.lights.append([round(x,3),round(z+self.z-.16,3),round(-y,3)])

    def stairs(self,st,f):
        a,b,c,d=st['范围']
        width=(c-a-.06)/2
        mid=(a+c)/2
        # The harbour plan starts along the eave and returns under the ridge.
        # Swap the handrail offsets and the guard at the top with the treads.
        up_right = a < 0
        if self.district == 'fogport' and st['种'] == '回转' and st.get('反'):
            # A narrow well may straddle zero. Its centre selects the eave.
            up_right = mid > 0
        near,far=(c-width,a) if up_right else (a,c-width)
        top=f==len(st['每层'])
        if st['种']=='螺旋':
            if top:
                self.guard([(a,b),(a,d),(c,d),(c,b),(mid+.15,b)])
            else:
                level=st['每层'][f]
                self.rod((mid,(b+d)/2,0),(mid,(b+d)/2,level['升']),.05,'b3a58a',STONE)
                self.circular({'心':[mid,(b+d)/2],'内':.044,'外':(c-a)/2-.012,
                               '起':-90,'止':248,'级数':level['级数']},level['升'],False)
            return
        if top:
            self.guard([(near,b+.03),(near+width,b+.03)])
            return
        level=st['每层'][f]
        n=level['级数']
        rise=level['升']/n
        n1=ceil(n/2)
        for start,count,base,sign,edge in [(near,n1-1,0,1,mid+(.05 if up_right else -.05)),
                                             (far,n-n1,n1,-1,mid+(-.05 if up_right else .05))]:
            run=(d-b-1)/count
            rail=None
            for j in range(count):
                y=(b if sign>0 else d-1)+sign*(j+.5)*run
                z=rise*(base+j+1)
                self.box(start+width/2,y,z-.092,width,run+.003,.184,OAK if j%2 else '896044',solid=True)
                self.box(start+width/2,y-sign*run*.5,z-.017,width,.031,.036,'bb8d61')
                end=(edge,y,z+.9)
                self.rod((edge,y,z),end,.018)
                if rail:
                    self.rod(rail,end,.031)
                rail=end
            corner=(edge,d-1,n1*rise+.9)
            self.rod(corner,rail if sign>0 else (edge,d-1-run*.5,(n1+1)*rise+.9),.03)
        self.box(mid,d-.5,n1*rise-.10,c-a,1,.20,OAK,solid=True)
        self.rod((mid,d-1,n1*rise),(mid,d-1,n1*rise+1.02),.052)
        self.totals['steps']+=n

    def guard(self,line):
        for (a,b),(c,d) in zip(line,line[1:]):
            for z in (.54,.965):
                self.rod((a,b,z),(c,d,z),.027)
            self.collider.append([a,b,c,d,self.z])
            n=max(1,ceil(hypot(a-c,b-d)/.18))
            for j in range(n+1):
                x,y=a+(c-a)*j/n,b+(d-b)*j/n
                self.rod((x,y,0),(x,y,.98),.016)

    def circular(self,q,height,cloud=True):
        a,b=radians(q['起']),radians(q['止'])
        rail=None
        n=q['级数']
        for i in range(n):
            t=a+(b-a)*i/n
            u=a+(b-a)*(i+1)/n
            z=height*(i+1)/n
            lo,hi=q['内'],q['外']
            p=sh.Polygon([arc(q,t,lo),arc(q,t,hi),arc(q,u,hi),arc(q,u,lo)])
            self.slab(p,z,.07,'c9aa78' if cloud else OAK)
            x,y=arc(q,(t+u)/2,lo+.035 if cloud else hi-.04)
            if cloud:
                left=arc(q,t,hi-.085)
                right=arc(q,u,hi-.085)
                self.rod((*left,z-height/n-.124),(*right,z-.124),.075,'8d6045')
                self.rod((x,y,z-.13),(*arc(q,(t+u)/2,hi-.085),z-.13),.051,'8d6045')
            if not cloud and i==n-1:
                self.rod((x,y,z-.07),(x,y,z+.9),.032)
            end=(x,y,z+.9)
            self.rod((x,y,z),end,.017)
            if rail:
                self.rod(rail,end,.028)
            rail=end
        self.totals['steps']+=n

    def wall(self,rect,opening,height,pigment,paper,wallpaper=None):
        a,b,c,d=rect
        along=c-a>d-b
        x,y=(a,c) if along else (b,d)
        at=(b+d)/2 if along else (a+c)/2
        line='u' if along else 'v'
        thickness=(d-b if along else c-a) if self.district=='oasis' else .12
        spans=[]
        for door in opening:
            if door['向']!=line or abs(door['在']-at)>.022:
                continue
            m,w=door['中'],door['宽']/2
            if m+w<x or m-w>y:
                continue
            bottom=door.get('底',0)
            if self.district=='oasis' and not bottom:
                for j in range(16):
                    r=(j-7.5)/8.
                    spans.append((m-w+w*j/8.,0,m-w+w*(j+1)/8.,door['高']-w*(1-(1-r*r)**.5)))
                continue
            spans.append((m-w,bottom,m+w,bottom+door['高']))
            if not x-.01<=m<=y+.01:
                continue
            for loc in (m-w-.028,m+w+.028,m):
                bar=loc==m
                self.box(loc if along else at,at if along else loc,
                         bottom+door['高']*(1. if bar else .5),
                         2*w+.115 if bar else .055,.165,.069 if bar else door['高'],
                         OAK,VERTICAL if not bar else WOOD,ang=0 if along else pi/2)
            if bottom:
                self.box(m if along else at,at if along else m,bottom,2*w,.17,.06,OAK,ang=0 if along else pi/2)
                for k in (-.5,0,.5):
                    self.box(m+k*w if along else at,at if along else m+k*w,bottom+.25,.034,.034,.5,OAK)
            elif door.get('种') in ('门','矮门','拱门，木门扇','编的推门'):
                self.doors.append([m if along else at,self.z, -(at if along else m),0 if along else 1,2*w,door['高'],int(paper)])
        for l,z,r,t in cut((x,0,y,height),spans):
            x0,y0=(l+r)/2,at
            if not along:
                x0,y0=y0,x0
            if paper and z<.9:
                self.box(x0,y0,(z+min(.9,t))/2,r-l,.12,min(.9,t)-z,'8a6250',VERTICAL,ang=0 if along else pi/2,solid=True)
                z=.9
            self.box(x0,y0,(z+t)/2,r-l,thickness,t-z,'fff3dc' if paper else pigment,
                     PAPER if paper else 13 if wallpaper else PLASTER,wallpaper,ang=0 if along else pi/2,solid=True)

    def panels(self,room,openings,f):
        a,b,c,d=room['范围']
        q=room['护墙板']
        for line,at,l,r,face in [('u',b+.014,a,c,'S'),('u',d-.014,a,c,'N'),('v',a+.014,b,d,'W'),('v',c-.014,b,d,'E')]:
            gates=[o for o in openings if o['向']==line and abs(o['在']-at)<.48 and not o.get('底')]
            gates.extend(o for o in self.h['外观']['门'] if o['面']==face and o.get('层',1)==f+1)
            gates.extend(o for o in self.h['外观']['窗'] if o['面']==face and o.get('层',1)==f+1 and o.get('底',1)<q['高'])
            holes=[(o['中']-o['宽']/2-.06,0,o['中']+o['宽']/2+.06,1) for o in gates]
            if '楼梯' in self.h:
                x,y,u,v=self.h['楼梯']['范围']
                if line=='u' and y-.18<at<v+.18:
                    holes.append((x-.1,0,u+.1,1))
                if line=='v' and x-.18<at<u+.18:
                    holes.append((y-.1,0,v+.1,1))
            for x,_,u,_ in cut((l,0,r,1),holes):
                k=(x+u)/2
                for z,w,h in [(q['高']/2,.026,q['高']),(q['高'],.049,.047)]:
                    self.box(k if line=='u' else at, at if line=='u' else k,z,u-x,w,h,q['颜色'],VERTICAL,ang=0 if line=='u' else pi/2)


    def ceiling(self,room,base,roof,beam):
        # Cross-section sampled in household space. Return cheek panels close
        # the space above the walls without sealing the vault.
        arc=room['圆天花']
        along=arc['顺着']=='u'
        a,b,c,d=room['范围']
        length,span=(c-a,d-b) if along else (d-b,c-a)
        dx,dy=(1,0) if along else (0,-1)
        centre=((a+c)/2,(b+d)/2)
        rise=arc['升高']
        intervals=18
        def point(t):
            return span*(t-.5),base+rise*(max(0,1-abs(2*t-1)**2.2))**.8
        for k in range(intervals):
            y,z=point(k/intervals)
            v,h=point((k+1)/intervals)
            seg=hypot(v-y,h-z)
            for n in range(-1,ceil(length/1.05)):
                if n==-1:
                    w,offset,t,col=length,0,.05,roof
                else:
                    w,offset,t,col=.093,-length*.5+.52+n*1.05,.087,beam
                    if offset>=length*.5:
                        break
                l,m=(v-y)/seg,(h-z)/seg
                r=(y+v)/2
                x0=centre[0]-dy*r+dx*offset
                y0=centre[1]+dx*r+dy*offset
                self.add(0,(dx*w,dy*m*t,dy*(seg+.01)*l,x0,
                            0,l*t,-(seg+.01)*m,(z+h)*.5+(.025 if n<0 else -.042),
                            -dy*w,dx*m*t,dx*(seg+.01)*l,-y0),col,WOOD,None,False)
            for sign in (-1,1):
                height=(z+h)/2-base
                x0=centre[0]-dy*(y+v)/2+dx*length*.5*sign
                y0=centre[1]+dx*(y+v)/2+dy*length*.5*sign
                self.add(0,(.05*dx,0,dy*(v-y),x0, 0,height,-(h-z)*.5,base+height*.5,
                            -.05*dy,0,dx*(v-y),-y0),roof,WOOD,None,False)

    def grass_height(self,x,y):
        roof=self.h['外观']['屋顶']
        sample=roof['高度表']
        def position(grid,v):
            index=max(0,min(len(grid)-2,bisect_right(grid,v)-1))
            return index,(v-grid[index])/(grid[index+1]-grid[index])
        i,u=position(sample['u'],x)
        j,v=position(sample['v'],y)
        p,q=sample['高'][j:j+2]
        return (1-v)*((1-u)*p[i]+u*p[i+1])+v*((1-u)*q[i]+u*q[i+1])-roof['厚']

    def grass_partition(self,rect,doors,color,paper):
        # The lower wall carries the door. The lintel extends to the sampled
        # turf soffit, split at each survey line so seams follow the slope.
        a,b,c,d=rect
        along=c-a>d-b
        x,y=(a,c) if along else (b,d)
        at=(b+d)/2 if along else (a+c)/2
        grid=self.h['外观']['屋顶']['高度表']['u' if along else 'v']
        limits=[x]+[v for v in grid if x+.001<v<y-.001]+[y]
        levels=[(self.grass_height(v,at) if along else self.grass_height(at,v))+.025 for v in limits]
        base=min(2.21,min(levels)-.015)
        self.wall(rect,doors,base,color,paper)
        for l,r,s,t in zip(limits,limits[1:],levels,levels[1:]):
            k=(l+r)/2
            h=(s+t)/2-base+abs(s-t)*.5+.008
            centre=(s+t-h)*.5
            # Inset the lower edge slightly where the wedge overlaps the body.
            if along:
                rows=(r-l,0,0,k, t-s,h,0,centre, 0,0,.119,-at)
            else:
                rows=(0,0,.119,at, t-s,h,0,centre, l-r,0,0,-k)
            self.add(0,rows,'fff3dc' if paper else color,PAPER if paper else PLASTER,None,False)

    def entrance(self):
        """Sunken front doors have a flight behind the jamb, not on the street."""
        fittings=self.h['外观']
        st=next((t for t in fittings.get('加的东西',[]) if t.get('名')=='门里台阶'),None)
        if not st:
            return []
        q=fittings['门'][0]
        n=int(st['级数'])
        rise,run=st['每级高'],st['踏面']
        assert q['面']=='S' and abs(q['底']+n*rise)<.001
        x=q['中']
        left,right=x-q['宽']/2,x+q['宽']/2
        end=.44+run*n
        base=q['底']-.14
        self.board((left,0,right,.44),base,.14,'977053',solid=True)
        for j in range(n):
            y=.44+run*j
            self.board((left,y,right,y+run),base,.14+(j+1)*rise,OAK,solid=True)
            self.board((left,y-.012,right,y+.023),q['底']+(j+1)*rise-.033,.033,'c1956d')
        for edge in (left-.025,right+.025):
            self.box(edge,.5*end,base/2,.05,end,-base,BEAM)
        self.totals['steps']+=n
        return [(left,0,right,end)]

    def flat(self,r,f):
        h=self.h
        layer=h['外观']['层'][f]
        self.z=layer['底']
        height=r['净高']
        st=h.get('楼梯')
        cutout=[st['范围']] if st else []
        well=h['外观'].get('天光脊',{}).get('光井')
        ceil_holes=cutout if f+1<len(h['里面']) else []
        if well and well['层']==f+1:
            a,b,c,d=well['范围']
            ceil_holes=ceil_holes+[well['范围']]
            top=h['外观']['天光脊']['脊上']-self.z-h['外观']['天光脊']['高']
            for rect in [(a-.04,b,a,d),(c,b,c+.04,d),(a,b-.04,c,b),(a,d,c,d+.04)]:
                self.board(rect,height,top-height,'a27854')
            self.board(well['范围'],top,.012,'fff0ca',PAPER)
        w=h['宽']/2
        rects=[(-w+.042,-layer.get('前墙伸出',0)+.044,w-.042,h['深']-.042)]
        station_gap=self.district=='leaf' and h['编号']==1929
        if station_gap:
            # The east station entrance (13310) occupies this part of the yard.
            # Keep both source records. Clip only the coincident floor/ceiling.
            rects=cut(rects[0],[(-.04,-1,16.25,h['深']+1)])
        for g in h['旁边的块']:
            if not g.get('太窄只做外形') and g.get('层数',len(g.get('层',[])))>f:
                rects.append(g['范围'])
        if self.district in VILLAGES:
            # Retain the roof shell over open and sloping rooms. Round façades
            # have regularly sampled exclusion rectangles in the survey.
            ceil_holes += [room['范围'] for room in r['房间'] if '顶' in room]
        if self.district in ('kiln','breeze'):
            rects=layer['范围组']
        void=h.get('高间')
        if void:
            if f==0:
                ceil_holes=ceil_holes+[void['范围']]
            else:
                cutout=cutout+[void['范围']]
        arches=[m for m in r['房间'] if '圆天花' in m]
        ceil_holes=ceil_holes+[m['范围'] for m in arches]
        roof,beam=h.get('天花',('8a6a4b','6b4a32'))
        blocked=[cell for m in r['房间'] for cell in m.get('不能走',[])]
        if blocked:
            rects=[(-w+.34,.34,w-.34,h['深']-.34)]
        entrance=self.entrance() if not f and self.district in VILLAGES else []
        if self.district=='sheaves' and f==0 and h['外观'].get('水道'):
            a,b,c,d=h['外观']['水道']['范围']
            entrance=entrance+[(a,b,c,d+.14)]
        round_room=self.district=='wheat' and '圆' in h
        if round_room:
            radius=h['圆']['内径'][f]+.065
            circle=sh.Point(0,h['深']/2).buffer(radius,quad_segs=16)
        for rect in rects:
            for part in cut(rect,(cutout if f else entrance)+blocked):
                if round_room:
                    self.slab(circle.intersection(sh.box(*part)),0,.17,*material(r['地面']))
                else:
                    self.board(part,-.17,.17,*material(r['地面']),solid=True)
            if round_room:
                for part in cut(rect,ceil_holes):
                    self.slab(circle.intersection(sh.box(*part)),height+.053,.053,roof,solid=False)
                continue
            if self.district in ('antler','breeze'):
                continue
            for part in cut(rect,ceil_holes+blocked):
                self.board(part,height,.053,roof)
            a,b,c,d=rect
            narrow=self.district=='leaf'
            delta=.62 if narrow and not h.get('大房子') else 1.6 if narrow else 1.05
            wd,depth=(.0275,.035) if narrow else (.07,.12)
            y=b+delta/2
            while y<d-.28:
                for part in cut((a,y-wd,c,y+wd),ceil_holes+blocked):
                    self.board(part,height-depth,depth,beam)
                y+=delta
        if st and st['种']=='直楼梯':
            if not f:
                a,b,c,d=st['范围']
                n=st['级数']
                for j in range(n-1):
                    y=b+(j+.5)*(d-b)/(n-1)
                    if st['上去']=='往前':
                        y=b+d-y
                    height_step=(j+1)*st['升']/n
                    self.box((a+c)/2,y,height_step/2,c-a,(d-b)/(n-1),height_step,'bc7456',TILE,solid=True)
                self.totals['steps']+=n-1
        elif st:
            self.stairs(st,f)
        if self.district=='oldcity' and f+1==len(h['里面']):
            a,b,c,d=st['范围'] if st else (0,1.7,0,1.7)
            self.box((a+c)/2,b-.66,height-.018,.7,1.2,.036,BEAM)
            self.box((a+c)/2,b-.66,height-.04,.6,1.08,.028,roof)
            self.box((a+c)/2,b-1.09,height-.07,.115,.04,.036,BRASS,COPPER)
        doors=list(r['内门'])
        for room in r['房间']:
            a,b,c,d=room['范围']
            x,y=(a+c)/2,(b+d)/2
            rise=room.get('抬高',0.)
            curved=room.get('圆天花',{})
            if curved:
                self.ceiling(room,height,roof,beam)
            if '地' in room:
                for rect in cut(room['范围'],blocked+(cutout if f else entrance)):
                    if round_room:
                        self.slab(circle.intersection(sh.box(*rect)),rise+.004,rise+.016,*material(room['地']),solid=rise>0)
                    else:
                        self.board(rect,-.012,rise+.016,*material(room['地']),solid=rise>0)
            elif room['类'] in WET:
                palette=h.get('湿地',('d8cfba','b9ad94'))
                for rect in cut(room['范围'],entrance):
                    self.board(rect,-.02,.025,palette[0],TILE,palette[1])
            if '矮顶' in room:
                self.board(room['范围'],room['矮顶'],.13,roof)
            self.z+=rise
            if room['类'] not in ('store','void') and not(well and well['层']==f+1 and well['照到']==room['名']):
                if self.district=='antler':
                    if not any(l['范围'][0]-.2<x<l['范围'][2]+.2 and l['范围'][1]-.2<y<l['范围'][3]+.2
                               for l in h['外观']['天窗']):
                        self.lamp(x,y,max(2.86,self.grass_height(x,y)))
                elif self.district=='leaf':
                    nx,ny=max(1,round((c-a)/4)),max(1,round((d-b)/4))
                    for i in range(nx):
                        for j in range(ny):
                            u=a+(i+.5)*(c-a)/nx
                            if not station_gap or not -.04<u<16.25:
                                self.lamp(u,b+(j+.5)*(d-b)/ny,height)
                elif self.district in VILLAGES and '顶' in room:
                    # Exposed pitched ceiling. Support the pendant from a tie
                    # spanning between walls rather than an invisible flat cap.
                    if room['顶']=='露出屋顶' and height>=2.4 and not blocked:
                        along=c-a<=d-b
                        self.box(x,y,height-.056,c-a+.08 if along else .108,
                                 .108 if along else d-b+.08,.112,beam)
                        self.lamp(x,y,height-.06)
                    elif room['顶']=='露出屋顶':
                        self.lights.append([x,self.z+2.07,-y])
                else:
                    self.lamp(x,y,room.get('矮顶',height)-rise,extra=curved.get('升高',0))
            if '借光窗' in room:
                doors.append(dict(room['借光窗'],向='u',在=b-.06))
            if '地毯' in room:
                q=room['地毯']
                self.board(q['范围'],.006,.012,q['颜色'],RUG)
            if h.get('护墙'):
                room=dict(room,护墙板={'高':1.1,'颜色':h['护墙']})
            if '护墙板' in room:
                self.panels(room,r['内门'],f)
            for q in room.get('画',[]):
                self.box(q['u'],q['v'],q['中高'],q['宽'],.037,q['高'],'d3b584',PICTURE,CLOTH[q['图']%6],ang=pi/2)
            self.z-=rise
        for i,rect in enumerate(r['隔墙']):
            paper=isinstance(r.get('隔墙料'),list) and r['隔墙料'][i]=='纸格'
            if self.district=='antler':
                self.grass_partition(rect,doors,r['墙色'],paper)
            else:
                self.wall(rect,doors,2.1 if self.district=='breeze' else height,r.get('隔墙料') if self.district=='breeze' else r['墙色'],paper,r.get('墙纸'))

    def recess(self,g,r):
        pts=g['线']
        length=sh.LineString(pts)
        gaps=[]
        for q in r['门']:
            pt=sh.Point(q['中'])
            if q['种']=='大门' or length.distance(pt)>.125:
                continue
            loc=length.project(pt)
            radius=q['宽']/2
            for i in range(12):
                t=radius*(i/6-1)
                top=q['高']-radius+(radius**2-(t+radius/12)**2)**.5
                gaps.append((loc+t,0,loc+t+radius/6,top))
        self.cloud_wall(pts,gaps,g['厚'],r['层高'],False)

    def cloud_wall(self,pts,gaps,thick,height,outside):
        # Split the curved line by distance along the boundary, keeping windows clear.
        start=0.
        band=BANDS[self.h['编号']%6]
        for (x,y),(u,v) in zip(pts,pts[1:]):
            end=start+hypot(u-x,v-y)
            if end-start<.001:
                continue
            ang=atan2(v-y,u-x)
            for a,b,c,d in cut((start,0,end,height),gaps):
                m=(a+c)/2-start
                for lo,hi,col,style in [(0,.086,'956d52',WOOD),(.086,1,band,PLASTER),(1,height,'f0e9dd',PLASTER)]:
                    z,t=max(b,lo),min(d,hi)
                    if t>z and (not outside or lo<1):
                        self.box(x+m*cos(ang),y+m*sin(ang),(z+t)/2,c-a+.004,
                                 thick+(.012 if lo==0 else 0),t-z,col,style,ang=ang,solid=not outside)
            start=end

    def cloud(self,r,f,top):
        self.z=r.get('底',0)
        poly=sh.Polygon(r['里面的边']).buffer(0)
        hole=r.get('楼梯口')
        if hole:
            inner=arc_path(hole,hole['内'])
            outer=arc_path(hole,hole['外'])
            poly=poly.difference(sh.Polygon(inner+outer[::-1]))
            self.guard([outer[0]]+inner)
        self.slab(poly,0,.2,'b9b4ab' if f==0 else 'c9b48c',STONE if f==0 else WOOD)
        height=r['层高']
        if not top:
            center=poly.centroid.coords[0]
            for i in range(12):
                t=i*pi/6
                delta=(cos(t),sin(t))
                line=sh.LineString([center,(center[0]+100*delta[0],center[1]+100*delta[1])])
                fit=poly
                if r.get('上楼'):
                    q=r['上楼']
                    fit=fit.difference(sh.Polygon(arc_path(q,q['内'])+arc_path(q,q['外'])[::-1]))
                for seg in sh.get_parts(line.intersection(fit)):
                    if seg.length>.1:
                        self.box(*seg.centroid.coords[0],height-.26,seg.length,.12,.12,'b79a6c',ang=t)
        if '上楼' in r:
            self.circular(r['上楼'],height)
        for wall in r['隔墙']:
            self.recess(wall,r)
        ring=r['里面的边']+[r['里面的边'][0]]
        edge=sh.LineString(ring)
        gaps=[]
        for q in r['门']+r['窗']:
            pt=sh.Point(q['中'])
            if edge.distance(pt)<.25:
                a=edge.project(pt)
                w=q['宽']/2+.035
                for k in (-edge.length,0,edge.length):
                    gaps.append((k+a-w,q.get('底',0),k+a+w,height))
        self.cloud_wall(ring,gaps,.050,height,True)
        for room in r['房间']:
            shape=sh.Polygon(room['边']).buffer(0)
            p=shape.centroid
            if not shape.contains(p):
                p=shape.representative_point()
            if room['名'] not in ['储物间','储藏室'] and room['面积']>=3:
                self.lamp(p.x,p.y,height if top else height-.8,True)
            if room['名'] in ('洗澡间','厕所','洗衣间'):
                self.slab(shape,.005,.03,'d8cfba',TILE,'b9ad94',False)
            for q in room['地毯']:
                self.box(*q['心'],.013,q['宽'],q.get('深',q['宽']),.014,CLOTH[q['色']%6],RUG,
                         kind=int(q['形']=='圆'),ang=radians(q.get('朝',0)))
            for q in room['墙上']:
                self.hanging(q)


    def clay_stairs(self,st,f):
        a,b,c,d=st['范围']
        if f:
            self.board(st['口墙'],0,.95,'cd9864',PLASTER,solid=True)
        if f>=len(st['每层']):
            return
        q=st['每层'][f]
        sign=1 if st['口']=='W' else -1
        end=c if sign>0 else a
        n=q['级数']
        mid=ceil(n/2)
        span=(d-b-.16)/2
        col=('c5966a',PLASTER) if f==0 else ('916743',WOOD)
        for i in range(n):
            z=(i+1)*q['升']/n
            solid_depth=z if f==0 else .14
            if i==mid-1:
                x,y,l,w=end-sign*.5,(b+d)*.5,1,d-b
            else:
                l=(c-a-1)/(mid-1 if i<mid else n-mid)
                w=span
                y=b+w/2 if i<mid else d-w/2
                x=end-sign*(1+l*((mid-i-1.5) if i<mid else i-mid+.5))
            self.box(x,y,z-solid_depth*.5,l,w,solid_depth,*col,solid=True)
        self.box(end-sign*((c-a+1)/2),(b+d)/2,q['升']/2,c-a-1,.16,q['升'],*col,solid=True)
        self.totals['steps']+=n

    def niche(self,k):
        along=k['面'] in ('S','N')
        ang=0 if along else pi/2
        s=1 if k['面'] in ('S','W') else -1
        b,h,w=k['底'],k['高'],k['宽']
        def part(u,v,z,width,dep,ht,c,kind=0,style=PLASTER):
            mid=k['中']+u
            at=k['在']+s*v
            self.box(mid if along else at,at if along else mid,b+z,width,dep,ht,c,style,ang=ang,kind=kind)
        part(0,.044,-.016,w+.058,.16,.04,'d3ac7d')
        for j in range(9):
            offs=(j-4)*w/9
            total=h-w/2+((w/2)**2-offs**2)**.5
            part(offs,.023,total/2,w/9+.001,.024,total,'8b6243')
        props=k['放']
        if props=='一叠布':
            for j in range(4):
                part(0,.08,.025+j*.052,w*.69,.18,.052,CLOTH[j],style=RUG)
        elif props!='空的':
            for x in (-w*.23,w*.23) if props=='两只小罐' else (0,):
                width=w*(.37 if props=='两只小罐' else .55)
                height=.11 if props=='碗' else .20
                part(x,.08,height/2,width,.17,height,'e6bf86',3)
                part(x,.08,height,width*.72,.14,.025,BRASS,1,COPPER)
                if props=='油灯':
                    part(x,.08,height+.056,.048,.05,.092,'ffc756',3,GLOW)

    def desert(self,r,f):
        h=self.h
        level=h['外观']['层'][f]
        self.z=level['底']
        st=h.get('楼梯')
        aperture=st['范围'] if st else None
        openings=r['内门']+r['内窗']
        for rect in r['隔墙']:
            self.wall(rect,openings,r['净高'],r['墙色'],False)
        if st:
            self.clay_stairs(st,f)
        floor_cut=([aperture] if f and st else [])+([r['天井']] if r.get('天井') else [])
        # Rooms on the flat roof can extend far beyond the upper wall line.
        sq=[m['范围'] for m in r['房间']]+r['隔墙']+r['外墙']
        if f==0 and aperture:
            sq.append(aperture)
        footprint=sh.union_all([sh.box(*rect) for rect in sq])
        for hole in floor_cut:
            footprint=footprint.difference(sh.box(*hole))
        self.slab(footprint,0,.16,*material(r['地面']))
        well=h['外观'].get('院子天井') or {}
        roof_cut=[well['范围']] if not f and well.get('范围') else []
        if st and f<len(st['每层']):
            roof_cut.append(aperture)
        if not f and well.get('遮阳布'):
            a,b,c,d=well['范围']
            left=well['遮阳布']['边']=='左'
            self.box((a+c)/2+(-1 if left else 1)*(c-a)/4,(b+d)/2,level['高']+.035,
                     (c-a)/2,d-b,.018,well['遮阳布']['颜色'],RUG)
        for m in r['房间']:
            a,b,c,d=m['范围']
            x,y=(a+c)*.5,(b+d)*.5
            if m['类']=='court':
                self.board(m['范围'],-.01,.014,'d9b98c',STONE,'cfac7c')
            if m['类']!='roof':
                for rect in cut(m['范围'],roof_cut):
                    z=m['净高']
                    cap=sh.box(*rect)
                    for dome in h['外观'].get('圆顶',[]):
                        if abs(dome['底']-self.z-z)<1.5:
                            cap=cap.difference(sh.Point(*dome['中']).buffer(dome['半径'],quad_segs=10))
                    self.slab(cap,z+.088,.088,'c9a86c',MAT,'a0884b',False)
                    across=c-a<d-b
                    start,stop=(rect[1],rect[3]) if across else (rect[0],rect[2])
                    for j in range(round((stop-start)/.62)):
                        t=start+.31+j*.62
                        line=sh.LineString([(a,t),(c,t)] if across else [(t,b),(t,d)])
                        for segment in sh.get_parts(line.intersection(cap)):
                            if segment.length>.04:
                                self.rod((*segment.coords[0],z-.058),(*segment.coords[-1],z-.058),.065,'8a6440')
            if not m.get('露天') and m['类'] not in ('store','roof'):
                self.rod((x,y,2.3),(x,y,m['净高']),.007,BRASS)
                self.box(x,y,2.3,.245,.245,.21,BRASS,COPPER,kind=4)
                self.box(x,y,2.196,.135,.135,.12,'ffd788',GLOW,kind=3)
                self.lights.append([x,self.z+2.1,-y])
            if '墙裙' in m:
                self.panels(dict(m,护墙板=m['墙裙']),openings,f)
            for niche in m.get('壁龛',[]):
                self.niche(niche)
            for rect in m.get('土台',[]):
                self.board(rect,0,.38,'bd8865',PLASTER,solid=True)
                self.board(rect,.38,.064,m.get('窗布','daae7e'),RUG)
            if '地毯' in m:
                self.board(m['地毯']['范围'],.005,.012,m['地毯']['颜色'],RUG)
            for u,v,col in m.get('坐垫',[]):
                self.box(u,v,.053,.51,.51,.10,col,RUG,kind=1)
            for rect in m.get('隔板',{}).get('范围组',[]):
                self.board(rect,.15,1.95,BEAM,VERTICAL,solid=True)

    def hanging(self,q):
        x,y=q['中']
        a=radians(q['朝'])
        z=q['底']+q['高']/2
        w,h=q['宽'],q['高']
        c=CLOTH[q['色']%6]
        def panel(u,v,dz,l,d,t,color,style=WOOD,kind=0):
            self.box(x+v*cos(a)+u*sin(a),y+v*sin(a)-u*cos(a),z+dz,l,d,t,color,style,c,ang=a-pi/2,kind=kind)
        k=q['东西']
        if k=='壁灯':
            panel(0,.055,0,w,.087,h,BRASS,COPPER)
            panel(0,.128,0,w,.15,h*.8,'ffe4ae',GLOW,3)
        elif k=='圆镜':
            panel(0,.045,0,w,.068,h,BRASS,COPPER,3)
            panel(0,.066,0,w*.9,.066,h*.9,'a2c1bd',COPPER,3)
        elif k=='干花束':
            for j in range(-2,3):
                panel(j*.055,.052,0,.018,.034,h,'98a375')
                panel(j*.055,.086,h*.27-abs(j)*.034,.093,.096,.136,c,PLASTER,3)
        elif k=='一排挂绳和小瓶':
            panel(0,.06,.46*h,w,.06,.04,OAK)
            for i in range(5):
                u=w*(i-2)/5
                panel(u,.065,.16*h,.011,.011,.57*h,BEAM)
                panel(u,.07,-h*.2,.082,.082,.16,CLOTH[i],COPPER,3)
        elif k=='小纸鸢':
            for i in range(11):
                panel(0,.056,(i-5)*h/11,w*(1-abs(i-5)/6),.023,h/11,c,RUG)
        else:
            n=3 if k=='一排小相框' else 1
            for i in range(n):
                panel((i-(n-1)/2)*w/n,.042,0,w*.96/n,.04,h,c,RUG if k=='编织挂毯' else PICTURE)

    def export(self):
        floors=self.h['里面']
        annexes=[p['里面'] for p in self.h.get('旁屋',[]) if isinstance(p.get('里面'),dict)]
        for i,floor in enumerate(floors):
            if self.h.get('_large_plan'):
                from large_plan import emit
                emit(self,floor,i)
            elif self.district in ('snow','kasa','onsen','sylvan'):
                from timber_rooms import furnish_floor
                furnish_floor(self, floor, i)
            elif self.district=='oasis':
                self.desert(floor,i)
            elif self.district=='cloud':
                self.cloud(floor,i,i==len(floors)-1)
            else:
                self.flat(floor,i)
        for floor in annexes:
            self.cloud(floor,0,True)
        head=json.dumps([[len(m)//80 for m in self.mesh],self.collider,self.lights,self.doors],
                        separators=(',',':')).encode()
        payload=struct.pack('<I',len(head))+head+b''.join(self.mesh)
        rooms=sum(len(f['房间']) for f in floors+annexes)
        openings=sum(len(f.get('门',f.get('内门',[]))) for f in floors+annexes)
        return payload,[len(floors),rooms,openings,self.totals['steps']]


def designs(base,slug):
    place=Path(base)/PLACES[slug]
    def read(path):
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        return list(data.values()) if isinstance(data,dict) else data
    if slug in VILLAGES:
        filename=place.name+'.json'
        exteriors={h['编号']:h for h in read(place/'房子'/filename)}
        for house in read(place/'里面'/filename):
            shape=exteriors[house['编号']]
            house['位置']=shape['位置']
            house['外观']=dict(shape['外观'],层=[dict(q,底=q['地板高']) for q in house['层']])
            house['旁边的块']=shape['旁边的块']
            yield house
        return
    designs=place/'房子设计'
    public=read(designs/'公共房子/公共房子.json') if slug in ('viaduct','antler') else []
    for extra in ('公共房子.json','大房子/大房子.json'):
        if slug in ('sheaves','kasa','onsen','crane','fogport') and (designs/extra).exists():
            rows=read(designs/extra)
            if slug in ('crane','fogport'):
                from large_plan import instances, normalize
                rows=[normalize(v,slug) for h in rows for v in instances(h,slug)]
            public.extend(rows)
    if (designs/'大房子.json').exists():
        public.extend(read(designs/'大房子.json'))
    seen=Counter()
    for house in public:
        if slug=='antler':
            from antler_plan import normalize
            house=normalize(house,slug)
        if not house['里面']:
            continue
        key=str(house['编号'])
        if seen[key]:
            house['编号']=key+'_'+str(seen[key])
        seen[key]+=1
        yield adapt(house,slug)
    for source in sorted((designs/'房子').glob('*.json')):
        for house in read(source):
            if not seen[str(house['编号'])]:
                yield adapt(house,slug)


def adapt(h,slug):
    if slug in ('breeze','kiln'):
        h.setdefault('旁边的块',[])
        for layer,room in zip(h['外观']['层'],h['里面'],strict=True):
            room.setdefault('净高',layer['高']-.14)
    return h


def build(base,slug):
    ground={}
    anchors={}
    built=OUT.parent/slug/'houses.json'
    if PLACES[slug] in SURVEY21 and built.exists():
        anchors=json.loads(built.read_bytes())['anchors']
    heights=Path(base)/PLACES[slug]/'地图/房子高度.json'
    if heights.exists():
        ground={r[0]:r[1] for r in json.loads(heights.read_text('utf8'))['房子']}
    entries=[]
    raw=bytearray()
    for house in designs(base,slug):
        if slug=='oldcity' and house.get('名字'):
            continue
        home=Home(house,slug)
        try:
            payload,counts=home.export()
        except Exception:
            print(slug,house['编号'],flush=True)
            raise
        packed=zlib.compress(payload,4)
        site=house['位置']
        x,y=site['门面正中']
        key=house['编号']
        if slug in ('leaf','canopy','wheat') and isinstance(key,int) and key not in ground and (key>=100000 or slug=='canopy' and key in (5401,5402,5403)):
            key=key//100
        if slug=='kasa' and str(house.get('号','')).endswith('b'):
            key=int(str(house['号'])[:-1])
        level=ground.get(key,site['一楼地板海拔'])
        if PLACES[slug] in SURVEY21:
            level=anchors.get(str(key),[None,site['一楼地板海拔']])[1]
        if slug=='leaf' and key==13308:
            # The surveyed footprint is at street level. The only designed
            # interior here is the overhead concourse adjoining the lift.
            level=70.93
        extents=[(-house['宽']/2,0,house['宽']/2,house['深'])]
        extents.extend(m['范围'] for f in house['里面'] for m in f['房间'] if '范围' in m)
        if slug=='cloud':
            extents.extend(sh.Polygon(part['外边']).bounds for part in house['旁屋'] if '外边' in part)
        bounds=[fn(e[i] for e in extents) for i,fn in enumerate((min,min,max,max))]
        entries.append([str(house['编号']),x,level,y,*site['往右'],
                        house['深'],house['宽'],len(raw),len(packed),len(payload),*counts,*bounds])
        raw.extend(packed)
    assert entries and len({row[0] for row in entries})==len(entries)
    head=json.dumps(entries,separators=(',',':')).encode()
    OUT.mkdir(exist_ok=True)
    with (OUT/(slug+'.bin')).open('wb') as out:
        out.write(struct.pack('<I',len(head)))
        out.write(head)
        out.write(raw)
    print(slug,len(entries),len(raw),[sum(row[i] for row in entries) for i in range(11,15)],flush=True)


if __name__=='__main__':
    for slug in sys.argv[2:] or PLACES:
        build(sys.argv[1],slug)
