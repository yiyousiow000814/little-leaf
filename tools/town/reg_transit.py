"""Surveyed transport for exterior regions 12–32. Map coordinates in metres."""
from pathlib import Path
from math import cos, sin, pi, hypot, atan2, ceil
from collections import Counter
from copy import copy
import json
import random

import numpy as np
import shapely as sh
from mesh import Frame, shade
import town_traffic as town
import oasis_transit as oasis
import coast_transit as coast
import reg_track
import reg_alpine
from reg_track import deck_z
from town_traffic import features, panel, slab, IRON, WOOD, STONE, STRAW, GLASS, SIGNS

KINDS = set(town.KINDS) | reg_alpine.KINDS | set("""
    gaslamp glowlamp bs_sea bs_trop bs_des bs_snow bs_wood bs_old bs_kyo bs_neo
    fw_b fw_o fw_c fw_l tramcar bs_sak bs_gas bs_tram subway sp_60
    cport_g tilecan snowcan woodcan clothcan coach_b coach_g
    noentry oneway ticketm gates booth fbstair fblift queue railcar groomer
    bike bik2 bik3 guardbike bikerack bikeshed
""".split())
WEAR = {
    '热带岛屿':('out','coconut'), '红岩村':('weakA','fault'), '旧城区':('weakB','cracked'),
    '雪山村庄':('lean','snow'), '盐湾':('weakB','salt'), '茶坡':('out','vine'),
    '西湾村':('lean','guy'), '鹭湾村':('weakB','warmup'), '南灯村':('weakA','oil'),
    '风草村':('weakA','wind'), '风沙驿':('weakB','sand'), '苔径口':('out','branch'),
    '椰影岛':('out','bent'),'樱花小镇':('out','nest'),'灯河港':('out','glass'),'长桥镇':('weakA','fault')
}
CAP = {'热带岛屿':'8c826d','旧城区':'46635a','云端城市':'858dab','森林小镇':'596143',
       '红岩村':'ac5530','雪山村庄':'883f33','南灯村':'824530'}
TROPIC = ('热带岛屿','椰影岛')


def defects(D):
    # Described in the town briefs, absent from the common damage register.
    if D.name=='樱花小镇':
        return {(21385.2,12739.1):{'样子和原因':'花见大道，灯罩内有鸟窝，暂时不点灯'}}
    if D.name=='灯河港':
        return {(23750.7,13117.8):{'样子和原因':'灯河岸边，等点灯人带新玻璃罩'}}
    records = json.loads((D.parent/'共用'/'坏掉的东西.json').read_bytes())['东西']
    return {(r['x'],r['y']):r for r in records if r['地方']==D.name and r['地图上的种类']=='lamp'}


def coconut(f):
    f.b(0,0,3.02,1.88,.119,.129,WOOD)
    for j in SIGNS:
        f.rod((0,0,2.61),(.56*j,0,3.02),.046,WOOD,n=5)
        f.rod((.89*j,0,3.03),(1.045*j,0,2.887),.016,IRON,n=4)
        f.rod((1.045*j,0,2.887),(1.01*j,0,2.726 if j<0 else 2.829),.014,IRON,n=4)
    for x,z in ((-.748,2.531),(-.357,2.323),(.469,2.449),(.797,2.655)):
        f.rod((x,0,3.06),(x,0,z),.015,'60472d',n=4)
        f.rod((x,0,z+.021),(x,0,z+.12),.151,'795138',.085,n=9)
        f.rod((x,0,z-.096),(x,0,z+.021),.083,'99613c',.152,n=9)
        f.rod((x,0,z-.113),(x,0,z-.09),.094,'ffc575',.097,n=8)
        for j in range(8):
            a = j*pi/4
            p = lambda r:(x+r*cos(a),r*sin(a),z-.007)
            f.rod(p(.117),p(.141),.024,'ffcf80',n=6)


def lantern(f,k,region,record,rng,stats):
    state,mode = WEAR[region] if record else ('ok','')
    wood = region in TROPIC+('森林小镇','茶坡','苔径口','雪山村庄','枫林城')
    tone = rng.choice(('725134','886142','76543d')) if wood else rng.choice(('324647','3f5658','37464c'))
    cap = CAP.get(region,tone)
    if region=='樱花小镇':
        cap,tone,wood='7aa59b','a87a58',True
    elif region=='白鹤城':
        cap,tone = '4f5c80','39405a'
    elif region=='枫林城':
        cap,tone = '66789a','6b4636'
    f.rod((0,0,-.44),(0,0,.208),.223,STONE,.175,n=8,solid=True)
    if state=='lean':
        f = coast.ShoreLamp(f.x,f.y,f.h,f.a,f.key)
    h = rng.uniform(3.23,3.55) if k=='lamp' else rng.uniform(2.68,3.07)
    f.rod((0,0,.157),(0,0,h-(.646 if mode=='bent' else .244)),.112 if wood else .099,tone,.074,n=6 if wood else 8,solid=True)
    for u in (.217,.467,h-.564):
        f.rod((0,0,u),(0,0,u+.069),.126,'a17f51' if not wood else 'cca76e',n=8)
    if mode=='coconut':
        coconut(f)
    elif mode=='bent':
        damage(f,mode,h,None)
        f = BentHead(f.x,f.y,f.h,f.a,f.key)
        f.pivot = h-.662
        f.rod((0,0,f.pivot),(0,0,h-.241),.074,tone,n=7)
    f.rod((0,0,h-.308),(0,0,h-.164),.101,tone,.189,n=8)
    if mode=='wind':
        f=copy(f)
        f.key='LooseShade'
    shell = copy(f)
    shell.key = coast.GLOW.get(state,'lampglass')
    c = '566161' if state=='out' else 'd3f6f4' if k=='glowlamp' else 'ffdb94' if k=='gaslamp' else 'ffe7ad'
    if mode in ('oil','warmup'):
        c = 'ffad60'
    n = 4 if k=='gaslamp' or region in ('旧城区','白鹤城') else 8
    if mode in ('nest','glass'):
        f.rod((0,0,h-.158),(0,0,h-.088),.13,'775837',.084,n=7)
        if mode=='nest':
            for i in range(17):
                a=i*.74
                r=.119+.0038*i
                def twig(b,z):
                    return r*cos(b),r*sin(b),h+z
                f.rod(twig(a,-.097+i*.006),twig(a+2.18,-.064+i*.006),.019,
                      ('966338','70412d','d3a358')[i%3],n=5)
            for a in (0,2.1,4.2):
                x,y=.063*cos(a),.063*sin(a)
                for i,(u,v) in enumerate(((.019,.048),(.048,.043),(.043,.016))):
                    f.rod((x,y,h-.022+.04*i),(x,y,h+.018+.04*i),u,'bed9cf',v,n=7)
        else:
            shell.rod((0,0,h-.09),(0,0,h+.011),.032,'524a42',n=6)
    elif k=='glowlamp':
        shell.ball(0,0,h,.252,c,rz=1.27,n=10)
    else:
        shell.rod((0,0,h-.181),(0,0,h+.231),.168,c,.243,n=n)
    for i in range(4):
        a = pi*i/2
        f.rod((.172*cos(a),.172*sin(a),h-.173),(.249*cos(a),.249*sin(a),h+.24),.019,tone,n=4)
    radius = .445 if region in TROPIC else .333
    f.rod((0,0,h+.217),(0,0,h+.269),radius,cap,radius,n=8)
    f.rod((0,0,h+.269),(0,0,h+.486),radius,shade(cap,1.13),.052,n=8)
    f.rod((0,0,h+.475),(0,0,h+.556),.047,'af8654',.027,n=6)
    if region=='雪山村庄':
        f.rod((0,0,h+.285),(0,0,h+.563),.372,'f5f7fa',.09,n=10)
    if mode and mode not in ('bent','nest','glass'):
        damage(f,mode,h,shell)
    x,y,z = f.at(0,0,h+.025)
    if record:
        info = dict(x=f.x,y=f.y,h=z,state=state,mode=mode,why=record['样子和原因'])
        stats['wear'].append(info)
        if state.startswith('weak'):
            stats['weak'].append(info)
    if state not in coast.GLOW:
        stats['lamps'].append([x,y,z])


def bicycle(f,paint):
    r = .331
    for s in SIGNS:
        x = .58*s
        for j in range(12):
            def p(i,t):
                return x+t*cos(i*pi/6),0,r+t*sin(i*pi/6)
            f.q(p(j,r),p(j+1,r),p(j+1,.283),p(j,.283),'2a3638')
            if not j%3:
                f.rod((x,0,r),p(j,.302),.009,STONE,n=3)
    a,b,c,d,e = (-.58,0,r),(-.171,0,.82),(.059,0,.279),(.437,0,.788),(.58,0,r)
    for u,v in ((a,b),(a,c),(b,c),(b,d),(c,d),(e,(.389,0,1.077))):
        f.rod(u,v,.028,paint,n=4)
    f.b(-.182,0,.852,.272,.164,.07,'654b37')
    f.b(.393,0,1.06,.065,.567,.044,IRON)


def cycles(f,k,z,rng):
    if k in ('bikerack','bikeshed'):
        for x in range(-2,3):
            for j in SIGNS:
                f.rod((x,j*.431,-.166),(x,j*.431,.804),.038,IRON,n=5)
            f.rod((x,-.44,.805),(x,.44,.805),.038,IRON,n=5)
        if k=='bikeshed':
            for j in SIGNS:
                f.b(j*2.889,-1.052,1.155,.14,.14,2.85,WOOD)
            f.b(0,0,2.624,6.379,2.71,.153,'57867b')
        return
    count = {'bik2':2,'bik3':3}.get(k,1)
    for j in range(count):
        q = f.sub((j-(count-1)*.5)*.78,0,0,pi/2 if count>1 else 0.)
        q.h = z(q.x,q.y)
        bicycle(q,rng.choice(('4c8082','ac5038','b78b37','526b47')))


def shelter(f,k,z,rng):
    if k=='bs_sak':
        from _reg_bridge_spring import copper
        copper(f,4.59,1.195,2.564,.648)
        for i in SIGNS:
            for j in SIGNS:
                low=z(*f.at(1.928*i,.769*j)[:2])-f.h-.238
                f.b(1.928*i,.769*j,(2.99+low)/2,.135,.139,2.99-low,'b08460',True)
            f.b(0,i*.769,2.923,4.37,.136,.18,'a87a58')
            f.b(i*1.286,-.523,.15,.16,.421,.678,STONE,True)
            f.b(i*.91,-.523,.528,1.779,.449,.086,'b4544b')
        f.b(0,-.523,.427,3.77,.491,.127,'ac7047')
        return town.shelter(f.sub(1.93,.769),True,'789e98')
    if k in ('bs_gas','bs_tram'):
        w,d=(2.56,.786) if k=='bs_tram' else (2.17,.992)
        for side in SIGNS:
            x=w*side*.87
            low=z(*f.at(x,-.6*d)[:2])-f.h-.276
            f.rod((x,-.6*d,low),(x,-.6*d,2.796),.087,'435052',n=6,solid=True)
            f.rod((x,-.6*d,1.976),(x,d*.834,2.647),.057,IRON,n=5)
            f.b(0,side*d,2.585,2*w,.102,.13,'414e50')
            f.q((-w,d*side,2.621),(w,d*side,2.621),(w,0,3.102),(-w,0,3.102),'5f7f8c')
            f.b(x*.611,-d*.413,.162,.172,.391,.617,STONE,True)
        f.b(0,-d*.413,.475,w*1.482,.393,.109,STONE)
        return town.shelter(f.sub(w*.87,d*.702),True,'80584c' if k=='bs_tram' else '385f62')
    if k=='bs_neo':
        return town.shelter(f,False,'49697d')
    if k=='bs_sea':
        return coast.bus_stop(f,z,rng)
    if k=='bs_pole':
        return town.shelter(f,True,'387477')
    cap = {'bs_trop':'a89d88','bs_snow':'efefee','bs_wood':'6f774c','bs_des':'c8a475','bs_old':'86513f'}.get(k,IRON)
    tone = shade('657495' if k=='bs_kyo' else cap,rng.uniform(.94,1.06))
    w = 2.22
    d = 1.58 if k=='bs_trop' else 1.07
    for s in SIGNS:
        for j in SIGNS:
            x,y = (w-.32)*s,j*(d-.357)
            base = z(*f.at(x,y)[:2])-f.h
            f.b(x,y,1.282+base/2,.135,.144,2.971-base,WOOD,True)
            f.rod((x,y,2.15),(x-.5*s,y,2.686),.057,WOOD,n=4)
        f.b(0,s*(d-.357),2.677,w*2,.15,.173,WOOD)
        peak = 3.657 if k=='bs_snow' else 3.242
        for i in range(12):
            u,v = (i-6)*w/6,(i-5)*w/6
            f.q((u,s*d,2.654),(v,s*d,2.654),(v,0,peak),(u,0,peak),shade(tone,rng.uniform(.943,1.041)))
        f.b(0,d*s,2.612,2*w,.074,.117,STRAW)
        f.b(s*1.414,-d*.48,.162,.128,.408,.669,WOOD,True)
    for j in range(4):
        f.b(0,-d*.48+j*.161-.235,.52,3.519,.142,.072,'b98a5d')
        f.b(0,-d+.365,.776+j*.173,w*2-.59,.092,.128,'bd965e')
    town.shelter(f.sub(1.91,d-.279),True,'46776b')



def damage(f,mode,h,glass):
    if mode=='fault':
        wire = [(-.065,0,h-.31),(-.269,0,h-.592),(-.228,.078,h-.845),(-.069,0,h-1.156)]
        for i,(p,q) in enumerate(zip(wire,wire[1:])):
            f.rod(p,q,.022,'d08642' if i==1 else IRON,n=5)
    elif mode=='cracked':
        for y in (-.155,.155):
            f.rod((-.072,y,h-.151),(.045,y,h+.054),.008,'fffcdb',n=4)
            f.rod((.045,y,h+.054),(-.043,y,h+.225),.008,'fffcdb',n=4)
        for i in range(4):
            a,b = pi*i/2,pi*(i+1)/2
            for z,r in ((h-.062,.207),(h+.143,.229)):
                f.rod((r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z+.014),.013,'af6936',n=5)
    elif mode in ('salt','sand'):
        for i in range(8 if mode=='salt' else 4):
            a,b = pi*i/4,pi*(i+1)/4
            def point(t,z):
                r = .178+(z+.181)*.186
                return r*cos(t),r*sin(t),h+z
            z1,z2 = (-.116+.043*sin(i),.086+.052*sin(i*2)) if mode=='salt' else (-.167,.214)
            f.q(point(a,z1),point(b,z1),point(b,z2),point(a,z2),'e9e3c9')
            if mode=='salt':
                x,y,z = point(a,z1)
                f.rod((x,y,z-.052),(x,y,z+.047),.029,'f4eed9',.052,n=5)
    elif mode=='vine':
        def node(i):
            return .141*cos(i*.69),.141*sin(i*.69),.081+i*.081
        for i in range(38):
            f.rod(node(i),node(i+1),.021,'65723a',n=4)
            if i%2:
                x,y,z = node(i)
                f.ball(1.44*x,1.44*y,z,.079,'719447' if i%3 else '53804b',ry=.64,rz=1.44,n=5)
    elif mode=='branch':
        for start,end,r in (((-.887,-.22,-.11),(-.571,0,2.79),.159),
             ((-.571,0,2.79),(.445,0,h+.138),.102),((.445,0,h+.138),(.74,.11,h+.459),.053),
             ((-.571,0,2.79),(-.922,-.22,h+.819),.083)):
            f.rod(start,end,r,'705437',r*.57,n=6)
        for x,z in ((.79,h+.495),(-.934,h+.889),(-1.08,h+.679)):
            f.ball(x,0,z,.419,'608248',ry=.76,rz=.657,n=6)
    elif mode=='guy':
        anchor = (-1.687,0,-.178)
        f.rod(anchor,(-.097,0,h-.731),.032,'9a7950',n=6)
        f.rod(anchor,(-1.687,0,.213),.063,WOOD,n=6)
    elif mode=='bent':
        f.rod((-1.92,0,-.541),(-1.92,0,2.439),.066,WOOD,n=6)
        f.rod((-1.92,0,2.364),(-.971,0,2.167),.016,STRAW,n=4)
        f.rod((-.971,0,2.167),(0,0,2.278),.016,STRAW,n=4)
        for x in (-1.515,-1.137,-.783):
            f.b(x,0,2.23,.04,.042,.124,WOOD)
    elif mode=='oil':
        f.rod((.032,.211,h-.179),(.062,.225,h-.052),.016,'542c1c',n=4)
        glass.rod((.061,.222,h-.062),(.107,.244,h+.096),.042,'ff9333',.006,n=7)
    elif mode=='wind':
        f.b(.241,0,h+.029,.052,.231,.363,'887644',rot=.36)
        f.rod((.162,0,h+.373),(.192,.026,h+.467),.024,'765335',n=6)


class BentHead(Frame):
    def at(self,x,y,z=0):
        # The failed joint folds the whole light down at the elbow.
        u = z-self.pivot
        return super().at(-.756*x+.655*u,y,self.pivot-.655*x-.756*u)


def canopies(f,k,z,rng):
    w,d = 2.176,2.46
    h = 2.914+max(z(*f.at(w*i,d*j)[:2])-f.h for i in SIGNS for j in SIGNS)
    steel = k=='snowcan'
    tile = k=='tilecan'
    roof = .943 if steel else .624
    for j in SIGNS:
        for i in SIGNS:
            x,y = (w-.154)*i,(d-.167)*j
            low = z(*f.at(x,y)[:2])-f.h
            f.b(x,y,(low+h)/2,.137,.152,h-low+.199,IRON if steel else WOOD,True)
            f.rod((x,y,h-.534),(x-.421*i,y,h+.071),.057,IRON if steel else WOOD,n=4)
        f.b(j*(w-.157),0,h,.171,2*d,.143,WOOD)
        def at(x,y,offset=0):
            return j*x,y,h+.089+roof*(1.-x/w)+offset
        for i in range(14):
            y = d*(i/7-1)
            tone = 'eeeef1' if steel else 'a85b3e' if tile else '88613d'
            f.q(at(0,y),at(0,y+d/7),at(w,y+d/7),at(w,y),shade(tone,rng.uniform(.91,1.062)))
        if not tile and (steel or j*f.s>=0):
            for i in range(4):
                y = -2.36+1.18*i
                for u in (.08,1.092):
                    f.q(at(u,y,.033),at(u+.99,y,.033),at(u+.99,y+1.151,.033),
                        at(u,y+1.151,.033),'405875')
        f.b(0,j*d,h+.031,2*w,.114,.152,STONE)
    f.rod((0,-d,h+roof+.103),(0,d,h+roof+.103),.084,'9a543b' if tile else STONE,n=6)


def groomer(f,z,s):
    f = town.Suspension(f,z,1.67*s,1.21*s)
    for j in SIGNS:
        f.b(0,j*1.314*s,.485,4.926*s,1.133*s,.862,'3d4546',True)
        for i in range(16):
            f.b((i-7.5)*.308*s,j*1.32*s,.494,.119,1.149*s,.914,'525956')
        f.rod((1.45,j*.691,.77),(2.996,j*1.184,.51),.093,IRON)
    f.b(0,0,1.109,4.801*s,2.351*s,.628,town.RED,True)
    f.b(.847,0,1.99,2.348*s,2.267*s,1.27,GLASS)
    f.b(.847,0,2.733,2.496*s,2.436*s,.224,STRAW)
    f.b(2.977*s,0,.541,.318,4.189*s,.959,town.RED)
    f.b(3.11*s,0,.189,.227,4.213*s,.156,STONE)


def queue(f):
    for i in range(4):
        y = (i-1.5)*1.364
        for x in (-2.85,0,2.85):
            f.rod((x,y,-.21),(x,y,1.076),.063,IRON,n=5)
        f.rod((-2.878,y,.958),(2.878,y,.958),.054,'ac7943',n=6)


# Small offsets within the same bay, keyed by surveyed owner and centre.
# The final car is checked against the baked surface at its adjusted position.
MOVES = {
    ('热带岛屿','car_g',6627.8,15110.5):[6627.96,15110.5],
    ('热带岛屿','car_b',7108.,15091.77):[7107.59,15091.81],
    ('旧城区','car_g',10324.7,10332.3):[10324.89,10332.46],
    ('旧城区','car_w',10082.9,10000.8):[10082.86,10000.56],
    ('枫林城','car_y',25794.36,6586.21):[25794.75,6586.26],
    ('枫脚村','car_y',25794.36,6586.21):[25794.75,6586.26],
}


def build(D,topo):
    D = Path(D)
    rng = random.Random(740)
    objects = features(D,'小物件')
    broken = defects(D)
    if D.name=='长桥镇':broken[21185.,7536.8]={'样子和原因':'西站台接触不良'}
    from reg_port import surface
    z = surface(D,topo)
    from vehicle_support import support, withheld
    tyre = support(D,z)
    lamps = []
    stats = dict(lamps=lamps,lights=lamps,weak=[],wear=[],profiles=0,platforms=0,bridges=0,station_parts=[])
    counts = Counter()
    routes = reg_track.tracks(D,topo,rng)
    stats['profiles'] = len(routes)
    stats['bridges'] = reg_track.bridges(D,topo)
    stats['aerial'] = reg_alpine.lines(D,topo,z)
    for p,g in features(D,'房子'):
        if p['kind']=='footbridge':
            if D.name=='鹿鸣原' and p['id']==342 and (D/'房子设计/公共房子').is_dir():
                __import__('antler_public').special(342,D)
            else:
                reg_track.walkway(p,topo,objects,D)
            stats['station_parts'].append(p['id'])
    platforms = reg_track.decks(D)
    if platforms:
        reg_track.platform(D,topo)
        stats['platforms'] = len(platforms)
    roads = [g for p,g in features(D,'道路') if p['kind'] not in ('path','trail','track','steps')]
    index = sh.STRtree(roads)
    if D.name=='灯河港':
        from _reg_bridge_spring import tram
        stats['tram_m']=tram(D,topo)
    if D.name in ('星川','枫林城','白鹤城','灯河港','樱花小镇','长桥镇','鹿鸣原','千层湾','雪笠村','雾泉乡'):
        import _reg_bridge_cities as city
        signals = json.loads((D/'地图/停车和过马路.json').read_bytes())['红绿灯']
        if D.name=='枫林城':
            city.bus_decks(D,topo)
            stats['bus_platforms']=4
        elif D.name=='长桥镇':
            from reg_transfer import boarding
            stats['bus_platforms']=boarding(features(D,'地块'),z)
    for p,g in objects:
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = g.coords[0]
        target=MOVES.get((D.name,k,x,y))
        if target:
            stats.setdefault('vehicle_adjustments',[]).append(dict(kind=k,source=[x,y],target=target))
            x,y=target
        h = reg_track.DATUM[D.name] if any(d.covers(g) for d in platforms) else z(x,y)
        # Two survey points sit just beyond the boarding platform boundary.
        # Support each fixture on a cantilever instead of down on the ballast.
        if D.name in ('灯河港','樱花小镇') and k in ('lamp','ticketm') and any(
                0.<d.distance(g)<.69 for d in platforms):
            h=reg_track.DATUM[D.name]
            ledge=Frame(x,y,h,0,'station')
            if k=='lamp':
                ledge.b(0,.173,-.112,.596,.662,.216,'b6ab97')
            else:
                ledge.b(-.173,0,-.134,1.227,1.379,.263,'b6ab97',True)
        f = Frame(x,y,h,p.get('angle',0.),'traffic')
        s = p.get('scale',1.)
        hold=withheld(D.name,k,x,y,s)
        if hold:
            stats.setdefault('withheld_vehicles',[]).append(hold)
            if k in town.CARS:rng.random()  # Preserve the colour draw for all following cars.
            continue
        counts[k]+=1
        # The survey depicts the same two lifts and stair runs as individual
        # plan symbols and as parts of the new footbridge. Use its real risers.
        if D.name=='鹿鸣原' and 342 in stats['station_parts'] and k in ('stairs','lift') and (D/'房子设计/公共房子').is_dir():
            continue
        if k in ('lamp','gaslamp','glowlamp'):
            # The maintenance register keeps decimetres after the map moved to cm.
            defect=broken.get((x,y)) or broken.get((round(x,1),round(y,1)))
            lantern(f,k,D.name,defect,rng,stats)
        elif k=='tramcar':
            from _reg_bridge_spring import tramcar
            tramcar(f)
        elif k in ('fw_c','fw_l'):
            from _reg_bridge_spring import goods
            goods(f,k,routes)
        elif k in ('fw_o','fw_b','fw_r'):
            from _reg_bridge_cities import freight
            freight(f,k,routes)
        elif k in ('subway','stairs'):
            city.entrance(f,k,s)
        elif k in ('signal','walksig'):
            row = min(signals,key=lambda r:hypot(x-r['x'],y-r['y']))
            a = atan2(y-row['y'],x-row['x'])
            a = round(a/(pi/2))*pi/2
            q = Frame(x,y,h,a+pi/2 if k=='signal' else a,'traffic')
            town.signal(q,k=='walksig',(abs(cos(a))>.707)==(k=='signal'))
        elif k in town.CARS:
            town.car(f,k,s,tyre,rng,trim=D.name in ("千层湾","雾泉乡","极光湾","雪口驿","雪山村庄"))
        elif D.name in ('长桥镇','鹿鸣原','千层湾','雪笠村','雾泉乡','极光湾','雪口驿') and (k in town.HEAVY or k in ('coach_g','coach_b')):
            from reg_coach import vehicle
            vehicle(f,k,tyre)
        elif k in town.HEAVY or k in ('coach_b','coach_g'):
            town.heavy(f,k if k in town.HEAVY else 'bus',tyre)
        elif k in ('forklift','digger'):
            town.machine(f,k)
        elif k=='railcar':
            reg_track.train(f,routes)
        elif k=='bufstop':
            route,chainage,levels = min(routes,key=lambda r:r[0].distance(g))
            f.h = np.interp(route.project(g),chainage,levels)
            town.equipment(f,k,s)
        elif k.startswith('bs_'):
            shelter(f,k,z,rng)
        elif k.startswith('bik') or k=='guardbike':
            cycles(f,k,z,rng)
        elif k=='clothcan':
            oasis.cloth(f,topo,rng)
        elif k in ('tilecan','snowcan','woodcan'):
            canopies(f,k,z,rng)
        elif k=='groomer':
            groomer(f,tyre,s)
        elif k=='queue':
            queue(f)
        elif k in reg_alpine.KINDS:
            reg_alpine.gear(f,k,s,z,rng)
        elif k in ('cport_w','cport_v','cport_g','solcan'):
            town.canopy(f,k,z,rng)
        elif k.startswith('sp_'):
            a = f.a
            if roads:
                road = roads[index.nearest(g)]
                t = road.project(g)
                u,v = road.interpolate(max(0,t-1.6)).coords[0]
                l,m = road.interpolate(t+1.6).coords[0]
                a = atan2(m-v,l-u)-pi/2
            q = Frame(x,y,f.h,a,'traffic')
            if k=='sp_60':
                from _reg_bridge_cities import speed60
                speed60(q)
            else:
                town.speed(q,k[-2:])
        elif k in ('oneway','noentry'):
            coast.traffic_sign(f,k)
        else:
            oasis.facilities(f,k,s)
    stats['counts'] = dict(counts)
    assert len(stats['wear'])==len(broken)
    return stats
