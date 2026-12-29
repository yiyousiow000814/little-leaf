"""Static household traces in the dispersed houses. Run with DESIGN to audit.

add(home) does not touch the surveyed furniture, openings or colliders. Keep
unresolved observations in the report, even where some scenery looks similar.
"""
from functools import lru_cache
from math import cos, sin, pi, hypot, ceil
from random import Random

import shapely as sh

WOOD='925735'
INK='483933'
BRASS='d59547'
CREAM='f8e6bd'
RED='b64835'
BLUE='397880'
PAINT=[RED,'e4b642',BLUE,'a65174','6c9358','ead6a5']


class NoPlace(Exception):
    pass


def rect(x,y,u,v):
    return min(x,u),min(y,v),max(x,u),max(y,v)


def blocked(a,b):
    x,y,z,u,v,t=a
    i,j,k,p,q,r=b
    return x<p+.035 and u>i-.035 and y<q+.035 and v>j-.035 and z<r+.01 and t>k-.01


class Marks:
    def __init__(self,home):
        self.home=home
        self.h=h=home.h
        self.rng=Random(h['编号'])
        self.f=f=h['里面'][0]
        self.u=self.v=self.angle=self.z=0.
        self.place=''
        self.scale=1.
        self.obstacles=[]
        self.doors=[]
        self.bands=None
        self.used_posts=[]
        for d in f['门']:
            x,y=(d['中'],d['在']) if d['向']=='u' else (d['在'],d['中'])
            self.doors.append((x,y,d))
            w=d['宽']/2+.12
            depth=(w if '双' in d['式'] else w*2)+.12
            dx,dy=(w,depth) if d['向']=='u' else (depth,w)
            self.obstacles.append((x-dx,y-dy,0,x+dx,y+dy,d['高']))
        for x,y,u,v in f.get('地板开口',[])+[s['范围'] for s in f.get('楼梯',[])]:
            self.obstacles.append((x,y,0,u,v,10))
        for p in f.get('柱',[]):
            x,y,r=p['u'],p['v'],p['半径']
            self.obstacles.append((x-r,y-r,0,x+r,y+r,p['高']))
        for t in h['里面的东西']:
            if t['层']!=1:continue
            if t['东西']=='方块':
                x,y,u,v=t['范围']
                self.obstacles.append((x,y,t['底'],u,v,t['底']+t['高']))
            elif t['东西'] in ('杆','栏杆'):
                x,y,u,v=rect(*t['起点'][:2],*t['终点'][:2])
                self.obstacles.append((x-.1,y-.1,0,u+.1,v+.1,10))
        self.volumes=None

    def check(self,volume):
        if self.volumes is None:
            self.volumes=getattr(self.home,'mark_obstacles',None)
            if self.volumes is None:
                from outland_rooms import Contacts, STORE, furnish, json, register
                if not hasattr(Marks,'contacts'):
                    Marks.contacts=Contacts(json.loads((STORE/'catalog.json').read_bytes()))
                self.home.mark_layout=furnish.items(self.h)[0]
                self.volumes=register(self.h,self.home.mark_layout,Marks.contacts)
            self.obstacles.extend(map(tuple,self.volumes))
        return not any(blocked(volume,q) for q in self.obstacles)

    def frame(self,x,y,a,z,place):
        self.u,self.v,self.angle,self.z,self.place=x,y,a,z,place

    def p(self,x,y,z):
        c,s=cos(self.angle),sin(self.angle)
        return self.u+(c*x-s*y)*self.scale,self.v+(s*x+c*y)*self.scale,self.z+z*self.scale

    def box(self,x,y,z,w,d,h,color,kind=0,angle=0,style=0):
        self.home.box(*self.p(x,y,z),w*self.scale,d*self.scale,h*self.scale,color,style,ang=self.angle+angle,kind=kind)

    def rod(self,a,b,r,col):
        self.home.rod(self.p(*a),self.p(*b),r*self.scale,col)

    def ring(self,x,y,z,r,c,vertical=False):
        for j in range(12):
            def pt(t):
                a=t*pi/6
                return x+r*cos(a),y+(not vertical)*r*sin(a),z+vertical*r*sin(a)
            self.rod(pt(j),pt(j+1),.005,c)

    def projection(self,side,x,y,z):
        """Project from the surveyed room to the innermost rendered skin.

        outland.rectangular extrudes 26 cm by default or the last matching
        opening depth (usually 30 cm). Rooms are often drawn at 25 cm.
        """
        face='SENW'[side]
        axis=0 if side%2==0 else 1
        offset=(x,y)[axis]
        normal=(x,y)[1-axis]
        step=1 if face in 'SW' else -1
        extra=0.
        for part in self.h['体量']:
            if part.get('四面敞开') or '圆，几条边' in part:continue
            if not part['底']<=z<part['顶']:continue
            limits=part['范围']
            plane=limits['WSEN'.index(face)]
            dist=(normal-plane)*step
            if not .135<=dist<.40:continue
            lo,hi=limits[axis],limits[axis+2]
            if not lo<=offset<=hi:continue
            depth=.26
            for f in self.h['里面']:
                for item in f['窗']+[d for d in f['门'] if d.get('大门')]:
                    if item['面']==face and abs(item['在']-plane)<=.16 and lo<=item['中']<=hi:
                        depth=item.get('墙厚',depth)
            extra=max(extra,depth-dist)
        # Strokes penetrate the support slightly and have at least 5 mm
        # of relief, even with the 2 mm horizontal ULP near the east coast.
        return extra+.002



    def perimeter(self,w,d,z,high,near=False,room='',floor=False,back=False):
        # Walk along real room edges, checking the cut wall bands behind a
        # hanging piece. Reject openings, staircase footprints and door sweeps.
        gates=[q for q in self.doors if q[2].get('大门')]
        if near and not gates:raise NoPlace
        opts=[]
        for r in self.f['房间']:
            if any(word in r['名']+r['类'] for word in ('厕所','洗澡','淋浴','洗手间')):continue
            stoves=[o for o in r['家具'] if '灶' in o['型号']]
            if room and room not in r['名']+r['类'] and not (room=='厨' and stoves):continue
            if '形状' in r or r['类'] in ('楼梯','露天院子','挑空'):continue
            l,f,u,v=r['范围']
            if min(u-l,v-f)<d+1.:continue
            for side,(x,y,L) in enumerate(((l,f,u-l),(u,f,v-f),(u,v,u-l),(l,v,v-f))):
                if back and side!=2:continue
                if L<w+.12:continue
                a=side*pi/2
                c,s=round(cos(a)),round(sin(a))
                n=max(1,ceil((L-w-.12)/.12))
                for j in range(n+1):
                    t=w/2+.06+(L-w-.12)*j/n
                    px,py=x+c*t,y+s*t
                    if near:
                        dist=min(hypot(px-i,py-k)-e['宽']/2 for i,k,e in gates)
                        if dist>1.15:continue
                    else:dist=min(t,L-t) if floor else abs(t-L/2)
                    opts.append((dist,px,py,a,r['名']))
        for _,x,y,a,name in sorted(opts):
            shift=self.projection(round(a*2/pi),x,y,z)
            self.frame(x-shift*sin(a),y+shift*cos(a),a,z,name+('墙脚' if floor else '墙面'))
            l,f,u,v=rect(*self.p(-w/2,0,0)[:2],*self.p(w/2,d,0)[:2])
            volume=(l,f,z,u,v,z+high)
            if not self.check(volume):continue
            if self.bands is None:
                from large_plan import polygon
                self.bands=[(b['底'],b['顶'],sh.union_all([polygon(q['形']) for q in b['块']])) for b in self.f['墙']]
            support=sh.LineString([self.p(i*w/2,-shift-.02,0)[:2] for i in (-1,1)])
            bands=[q for low,top,q in self.bands if low<z+high and top>z]
            if not bands or not all(q.covers(support) for q in bands):continue
            self.obstacles.append(volume)
            return
        from outland_supports import around
        try:around(self,w,d,z,high,near,room,floor,back,NoPlace)
        except NoPlace:
            # One flat facet of the small circular granaries and towers.
            if self.h['编号'] not in (13188,13196,13190,2505):raise
            scale=min(.82,.63/w)
            around(self,w*scale,d*scale,z,high*scale,near,room,floor,back,NoPlace)
            self.scale=scale

    def sill(self,w,depth=.19):
        for q in self.f['窗']:
            if q['宽']<w+.06 or q['高']<.35:continue
            a={'S':0,'N':pi,'W':-pi/2,'E':pi/2}.get(q['面'])
            if a is None:continue
            m=q['中']
            side=q['面'] in 'SN'
            x,y=(m,q['在']) if side else (q['在'],m)
            z=q['底']
            self.frame(x,y,a,z,'窗台')
            x,y,_=self.p(0,q['墙厚']-.035,0)
            self.frame(x,y,a,z,'窗台')
            l,f,u,v=rect(*self.p(-w/2,0,0)[:2],*self.p(w/2,depth,0)[:2])
            rect3=(l,f,z-.04,u,v,z+.34)
            if not self.check(rect3):continue
            self.obstacles.append(rect3)
            self.box(0,depth/2-.015,-.012,w,depth+.03,.036,'b58057')
            self.frame(*self.p(0,depth/2,0)[:2],a,z+.006,'窗台')
            return
        raise NoPlace

    def post(self):
        for p in sorted(self.f.get('柱',[]),key=lambda k:abs(k['u'])):
            if p in self.used_posts or p['高']<1.9:continue
            self.used_posts.append(p)
            self.frame(p['u'],p['v']-p['半径'],pi,0,'柱身')
            return p['半径']
        raise NoPlace

    def draw(self,s):
        b,r=self.box,self.rod
        wall=self.perimeter
        rnd=self.rng
        def spot(w,d,h,near=False):
            wall(w,d,.004,h,near=near,floor=True)
        def board(w,z,h,tone=WOOD):
            b(0,.016,z,w,.035,h,tone)
        def screw(x,y,z):
            r((x,y-.007,z),(x,y+.009,z),.018,'cc784c')
            b(x,y+.011,z,.024,.005,.004,'844532')
        def fish(x,y,z,sx):
            b(x,y,z,.18*sx,.082*sx,.003,'bac2b6',3)
            for i in (-1,1):
                r((x+.065*sx,y,z),(x+.146*sx,y+i*.053*sx,z),.006,'bac2b6')
            b(x-.05*sx,y,z+.002,.012,.012,.003,INK,1)
        def shelf(w,z,d):
            b(0,d/2,z-.017,w,d,.034,WOOD)
            for x in (-w*.35,w*.35):
                r((x,0,z-.145),(x,d*.9,z-.034),.013,INK)
        def bottle(x,y,z,c,h=.14):
            b(x,y,z+h*.34,.081,.081,.68*h,c,1)
            b(x,y,z+.68*h,.08,.08,.22*h,c,3)
            b(x,y,z+.83*h,.036,.036,.34*h,c,1)
            b(x,y,z+h,.044,.044,.012,BRASS,1)
        def clock(x,z,time):
            for y,rad,tone in ((.01,.164,WOOD),(.034,.15,BRASS),(.039,.134,CREAM)):
                r((x,y-.015,z),(x,y+.016,z),rad,tone)
            for i in range(12):
                a=i*pi/6
                b(x+.119*sin(a),.058,z+.119*cos(a),.009,.007,.012,INK)
            for angle,L in [(time*pi/6,.078),((time%1)*2*pi,.107)]:
                r((x,.061,z),(x+L*sin(angle),.061,z+L*cos(angle)),.006,INK)
        def jug(y,z):
            b(0,y,z+.132,.276,.276,.26,'ab6547',3)
            b(0,y,z+.235,.206,.206,.049,'894a36',1)
            b(0,y,z+.26,.17,.17,.006,INK,1)
            for i in (-1,1):
                r((i*.085,y-.016,z+.23),(i*.139,y-.033,z+.16),.011,BRASS)
        if '门后刻着每一年第一天割麦' in s:
            wall(.21,.022,1.12,.49,near=True)
            # A sun and a short run of strokes mark each year on the inner wall.
            for j in range(6):
                z=.039+j*.075
                r((-.076,-.002,z),(-.076,.006,z),.014,'b57939')
                for k in range(3+j%4):
                    x=-.038+k*.023
                    r((x,.004,z-.017),(x+.006,.004,z+.017),.0045,'785a3e')
            return '门后麦收刻痕（未标具体日期）'
        if '照着每样工具画了影子' in s:
            wall(1.03,.025,.88,.87)
            # Chalk silhouettes on a recessed timber backboard with a
            # cleat and a pair of hooks for each handle.
            b(0,.012,.464,1.024,.019,.805,'bf8f5e')
            for h in (.062,.865):b(0,.026,h,1.028,.034,.028,'865630')
            for a in (-.5,.5):
                b(a,.024,.465,.023,.031,.777,'83522f')
                for z in (.111,.812):screw(a,.046,z)
            for j,x in enumerate((-.415,-.21,0,.21,.415)):
                b(x,.025,.415,.029,.007,.56,INK,style=5)
                if j==0:
                    b(x,.025,.682,.143,.011,.134,INK,style=5)
                    for k in range(4):
                        b(x,.025,.752+k*.011,.135-.005*k*k,.011,.012,INK,style=5)
                elif j==1:
                    b(x,.025,.675,.151,.01,.023,INK,style=5)
                    for t in range(4):b(x-.069+t*.046,.026,.73,.016,.01,.115,INK,style=5)
                elif j==2:
                    b(x+.036,.025,.66,.124,.01,.067,INK,style=5)
                    b(x+.081,.026,.66,.041,.01,.108,INK,style=5)
                elif j==3:
                    b(x,.025,.67,.154,.01,.053,INK,style=5)
                    b(x-.062,.025,.67,.031,.012,.083,INK,style=5)
                else:
                    b(x,.025,.63,.087,.012,.262,INK,style=5)
                    for k in range(7):b(x+.046,.025,.521+.035*k,.024,.01,.014,INK,style=5)
                for dx in (-.031,.031):
                    r((x+dx,.023,.49),(x+dx,.078,.502),.008,INK)
                    b(x+dx,.078,.504,.023,.021,.023,BRASS,3,style=10)
            return '墙面农具影形'
        if '钉子都是铜' in s:
            wall(.11,.035,.39,1.49,near=True)
            for i in range(5):screw(0,.006,.05+.34*i)
            return '门边铜钉'
        if '架子是桥上换下来的' in s:
            wall(.82,.16,1.15,.58)
            for x in (-.338,.338):
                b(x,.019,.28,.055,.04,.56,'665b50')
                for z in (.13,.5):
                    b(x,.079,z-.024,.046,.152,.036,'465357')
                    r((x,.026,z-.118),(x,.142,z-.024),.013,'a77a50')
                    screw(x,.04,z-.094)
            for z in (.13,.5):
                b(0,.078,z,.795,.155,.025,'677575')
                b(0,.152,z,.797,.016,.051,'394e50')
            return '旧桥钢架与铆钉'
        if '锁是从城里旧门' in s or '门闩特别长' in s:
            latch='门闩' in s
            wall(.46 if latch else .15,.08,1.05,.21,near=True)
            if latch:
                for x in (-.159,.159):b(x,.017,.11,.047,.04,.09,INK)
                r((-.224,.047,.11),(.225,.047,.11),.019,'816242')
                r((.13,.047,.11),(.13,.074,.17),.013,BRASS)
            else:
                r((0,0,.179),(0,.06,.179),.011,INK)
                self.ring(0,.048,.141,.039,BRASS,True)
                b(0,.049,.079,.123,.052,.101,'936237')
                screw(0,.073,.083)
                b(0,.084,.073,.008,.005,.022,INK)
            return '门后收起的长闩' if latch else '门侧挂锁'
        if '地板的铁盖上刻着一条鱼' in s:
            spot(.76,.76,.022)
            b(0,.38,.004,.728,.729,.008,'4b575d')
            b(0,.38,.008,.686,.69,.005,'798687')
            fish(-.032,.379,.012,1.7)
            for x in (-.295,.295):
                for y in (.08,.68):b(x,y,.013,.025,.025,.006,INK,1)
            return '地面鱼纹铁盖'
        if '小瓷碟' in s or '门口一只大碗' in s:
            spot(.24,.24,.115,True)
            large='大碗' in s
            b(0,.12,.017,.184,.184,.034,'f5edde',1)
            b(0,.12,.036,.213,.213,.012,BLUE,1)
            if large:b(0,.12,.062,.215,.215,.052,CREAM,1)
            b(0,.12,.09 if large else .045,.196,.196,.009,'faf9ed',1)
            self.ring(0,.12,.093 if large else .049,.093,'6291a1')
            return '门边瓷器（静态空碟或碗）'
        if ('门口' in s and '桶' in s and '水' in s) or '门口的水罐' in s:
            spot(.353,.35,.415,True)
            b(0,.18,.156,.298,.298,.312,'a3754d',1)
            for z in (.056,.256,.311):b(0,.18,z,.309,.309,.026,'626461',1)
            b(0,.18,.326,.27,.27,.009,'78a9b4',1)
            for i in (-1,1):r((i*.151,.18,.25),(i*.075,.18,.395),.009,INK)
            r((-.077,.18,.395),(.077,.18,.395),.017,WOOD)
            return '门边水桶'
        if '柱子' in s and any(k in s for k in ('身高','分钟数','水位','数字','日子','雪深')):
            radius=self.post()
            if '雪深' in s:
                b(0,-radius,.835,2*radius+.02,2*radius+.02,.082,RED,1)
                b(0,.022,.812,.076,.052,.056,'d86446',3)
                for x in (-.023,.023):b(x,.024,.739,.032,.01,.115,RED)
                return '柱上红布'
            for j in range(11):
                z=.6+j*.106
                ink=('aa6236','755038','524039')[j%3]
                if '分钟' in s:
                    for k in range(4):b((k-1.5)*.014,0,z,.006,.018,.042,ink)
                    r((-.031,0,z-.019),(.031,0,z+.019),.005,ink)
                else:
                    b(0,-.006,z,min(radius*.93,.079)*rnd.uniform(.65,1.),.022,.011,ink)
                    if j%2:b(-.021,-.006,z+.011,.009,.022,.028,ink)
            return '柱身计数刻线'
        if '柱脚长了一圈小蘑菇' in s:
            radius=self.post()
            for i in range(7):
                a=i*2*pi/7
                x,y=(radius+.047)*cos(a),(radius+.047)*sin(a)-radius
                h=rnd.uniform(.047,.089)
                b(x,y,h/2,.025,.025,h,CREAM,1)
                b(x,y,h,.064,.064,.042,RED if i%3 else 'b17746',3)
                b(x,y,h+.02,.019,.019,.007,CREAM,3)
            return '柱脚蘑菇'
        if any(k in s for k in ('小瓶野花','窗台上一排没有珍珠','窗台上九只贝壳','鸟蛋','翻出来的漂亮石头','一排颜色试过的小木片','窗台上排着孩子捡的浮木','三只玻璃瓶排在窗','窗台上放着一只指南针','窗台上一排没有人来认的钥匙','窗边一只杯子','铁屑卷成小花','后窗的窗台磨','窗台边缘被鸟踩')):
            self.sill(.39)
            if '野花' in s or '铁屑' in s:
                bottle(0,0,0,'41909a',.131)
                for i in range(5):
                    x=.04*(i-2)
                    y=.032*sin(i*2.5)
                    z=.305-.017*abs(i-2)+rnd.uniform(-.018,.018)
                    r((0,0,.127),(x,y,z),.003,'487150')
                    if i in (1,3):b(x*.86,y,.201,.047,.024,.017,'779348',3)
                    for j in range(5):
                        a=j*2*pi/5
                        b(x+.017*cos(a),y,z+.017*sin(a),.025,.021,.024,'cdd5d7' if '铁屑' in s else PAINT[(i+1)%6],3)
                    b(x,y-.008,z,.021,.021,.021,'ffc864',3)
                return '窗台小瓶与五枝花'
            if '鸟蛋' in s:
                b(0,0,.021,.182,.142,.045,WOOD,3)
                for j in range(14):
                    a=j*pi/7
                    b(.07*cos(a),.055*sin(a),.049,.021,.078,.017,'d5a05b' if j%3 else '926843',3,a)
                for x,y in ((-.041,0),(.007,.023),(.034,-.016)):
                    b(x,y,.062,.042,.036,.052,'dae4d6',3)
                return '枝窝与三枚鸟蛋'
            if '玻璃瓶' in s:
                for i,c in enumerate(('353c39','768476','b7d6d3')):bottle(.11*(i-1),0,0,c)
            elif '杯子' in s:
                b(0,0,.054,.102,.102,.107,CREAM,1)
                self.ring(.052,0,.062,.03,CREAM,True)
            elif '指南针' in s:
                b(0,0,.012,.131,.131,.024,BRASS,1)
                b(0,0,.025,.112,.112,.005,CREAM,1)
                b(.008,.014,.029,.014,.06,.006,RED,angle=-.45)
            elif '钥匙' in s:
                for i in range(5):
                    x=(i-2)*.07
                    self.ring(x,.03,.007,.018,BRASS)
                    b(x,-.018,.007,.011,.071,.01,BRASS)
                    b(x+.008,-.047,.007,.022,.009,.012,BRASS)
            elif '磨' in s or '发白' in s:b(0,0,.002,.275,.088,.005,'d3b992',3)
            elif '贝壳' in s:
                for j in range(9):
                    x=(j-4)*.039
                    for k in (-1,0,1):b(x+.009*k,0,.009,.013,.044,.017,('ebc0a2',CREAM,'c3bbb9')[j%3],3,k*.23)
            else:
                for j in range(5):
                    stone='石头' in s
                    b((j-2)*.074,0,.013,.056,.073,.026,WOOD if '浮木' in s else PAINT[j],3 if stone else 0,rnd.uniform(-.16,.16))
            return '窗台小物'
        if '皮带' in s and '挂' in s:
            n=12 if '十二' in s else 2
            w=.088*n+.075
            wall(w,.083,1.,.537,True)
            board(w,.446,.071)
            for i in range(n):
                x=(i-(n-1)/2)*.088
                screw(x,.047,.452)
                self.ring(x,.059,.427,.024,BRASS,True)
                b(x,.055,.236,.025,.012,.346,PAINT[i%4])
                b(x,.055,.071,.034,.017,.032,BRASS)
            return '门边挂带'
        if '螺栓装在三十个小罐' in s or '油罐按高矮排' in s or '油漆一罐一罐排' in s or '一排小瓶，每种车漆' in s:
            bolts='螺栓' in s
            w=1.18 if bolts else .79
            wall(w,.17,.955,.893)
            for j in range(3 if bolts else 1):
                z=.164+j*.255
                shelf(w,z,.148)
                for k in range(10 if bolts else 6):
                    x=(k-(4.5 if bolts else 2.5))*.112
                    t=.129 if bolts else .12+.023*k
                    b(x,.08,z+t/2,.093,.093,t,'567572' if bolts else PAINT[k],1)
                    b(x,.08,z+t,.099,.099,.019,BRASS if k%2 else INK,1)
                    if bolts:b(x,.127,z+.065,.024+j*.011,.007,.042,CREAM)
            return '三层三十只螺栓罐' if bolts else '分色油罐'
        if '三点十分' in s or '墙上两只钟' in s:
            pair='两只' in s
            wall(.77 if pair else .35,.08,1.57,.39,room='' if pair else '厨')
            clock(-.2 if pair else 0,.2,3+1/6)
            if pair:clock(.2,.2,8.5)
            return '双钟（无文字）' if pair else '三点十分的厨房钟'

        def on_model(prefix):
            # These specific assets have symmetric horizontal bounds on the
            # relevant axes. Use registered bounds, including the fitted scale.
            from furnish import BACK
            self.check((0,0,-99,0,0,-98))
            for j,obj in enumerate(o for room in self.f['房间'] for o in room['家具']):
                if not obj['型号'].startswith(prefix):continue
                x,y,z,u,v,t=self.volumes[j]
                a=BACK[obj['背靠']]
                self.frame((x+u)/2,(y+v)/2,a,z,obj['型号'])
                return (u-x,v-y,t-z) if abs(cos(a))>.5 else (v-y,u-x,t-z)
            raise NoPlace
        if '毯子箱里夹着' in s:
            w,d,t=on_model('箱凳_')
            y=-d/2
            b(.19,y-.003,t-.111,.169,.007,.151,CREAM)
            b(.19,y-.009,t-.11,.099,.006,.077,RED,3)
            for x in (.165,.215):b(x,y-.01,t-.091,.055,.006,.055,RED,3)
            b(.19,y-.014,t-.163,.11,.004,.005,BLUE)
            return '箱盖夹着的心形谢卡'
        if '长椅中间那一块' in s or '鱼放在长椅下' in s or '长椅底下常常有一颗蛋' in s or '长椅底下扫出来的沙' in s:
            try:w,d,t=on_model('候车长椅_')
            except NoPlace:
                if '长椅中间' not in s:raise
                w,d,t=on_model('木长凳_')
                b(0,.01,t+.001,.45,.19,.005,'d0a069',3)
                return '木长凳中段的磨亮处'
            if '一颗蛋' in s:
                b(.26,-.284,.03,.055,.074,.056,'eed4b5',3)
                return '候车椅下的一颗蛋'
            if '长椅底下扫出来的沙' in s:
                for j in range(26):
                    b(rnd.uniform(-.53,.52),rnd.uniform(-.44,-.14),.005,.025,.016,.005,'c7ab88',3)
                return '候车椅下散沙'
            if '长椅下' in s:
                fish(0,-.284,.012,1.8)
                b(0,-.284,.015,.314,.124,.031,'93abac',3)
                b(-.1,-.283,.03,.014,.014,.005,INK,1)
                return '候车椅下的鱼'
            for j in range(4):
                b(.01,-(.15+j*.115)*d/1.085,.456,.46-.038*j,.066,.004,'c9955c',3)
            return '长椅四条座板的磨痕'
        if '磨亮的那一把' in s or '工具的把手都用' in s:
            try:w,d,t=on_model('工具墙_')
            except NoPlace:
                if '油漆' not in s:raise
                from outland_details import draw
                return draw(self,s,NoPlace)
            full='油漆' in s
            for j in range(-2,3) if full else [1]:
                for y in (.73,1.23) if full else [1.23]:
                    b(j*w*.21,d*.22,y,.033,.033,.131,PAINT[j+2] if full else 'dbb173',1)
            return '工具柄漆层' if full else '工具柄抛光段'
        if '缸盖上放着' in s:
            on_model('酱缸排_')
            for i in (-1,0,1):
                x=i*.78+.166
                b(x,0,.811,.114,.153,.022,'d79e60')
                for j in range(i+3):
                    b(x-.027+j*.016,0,.824,.006,.047,.004,INK)
            return '缸盖的刻线木片'
        if '冬天的苹果用纸' in s:
            w,d,t=on_model('木箱_')
            # The crate is open. The paper tray rests on an inset pack.
            b(0,0,(t-.068)/2,.453,.31,t-.068,'b08a61')
            b(0,0,t-.069,.486,.346,.009,CREAM)
            for j in (-1,0,1):
                for k in (-1,1):
                    x,y=.148*j,.078*k
                    b(x,y,t-.013,.125,.119,.116,'ecd5a7' if j*k<=0 else 'faf2d4',3)
                    b(x,y,t+.043,.042,.037,.034,CREAM,angle=.69)
                    b(x,y,t+.054,.059,.036,.02,'d5b996',angle=-.44)
            return '箱内纸包苹果'
        if '每样东西下面压一张纸' in s:
            self.check((0,0,-99,0,0,-98))
            n=0
            for j,obj in enumerate(o for room in self.f['房间'] for o in room['家具']):
                x,y,z,u,v,t=self.volumes[j]
                if z>.04 or max(u-x,v-y)>1.85 or min(u-x,v-y)<.25:continue
                from furnish import BACK
                a=BACK[obj['背靠']]
                self.frame((x+u)/2,(y+v)/2,a,.004,'家具前沿')
                dist=(v-y if abs(cos(a))>.5 else u-x)/2
                b(0,-dist,.002,.217,.173,.003,CREAM)
                for m in (-1,1):
                    b(.069*m,-dist-.042,.005,.004,.05,.002,INK)
                    b(0,-dist-.042-.024*m,.005,.143,.004,.002,INK)
                b(0,-dist-.047,.005,.081,.013,.003,RED)
                n+=1
            if not n:raise NoPlace
            return f'物件下方的定位纸（{n}处）'
        if '扫帚有六把' in s or '扫把，磨' in s or '竹扫帚靠在门边' in s:
            n=6 if '六把' in s else 1 if '竹' in s else 4
            n-=sum(1 for o in self.f['家具'] if '竹扫帚' in o['型号'])
            if n<=0:return ''
            wall(n*.146,.13,.004,1.508,near='门边' in s)
            board(n*.146,1.04,.077)
            for i in range(n):
                x=.146*(i-(n-1)/2)
                h=.202 if not i else .282
                r((x,.057,h),(x,.057,h+1.153),.017,'b88450')
                b(x,.057,1.04,.061,.055,.039,INK)
                for j in range(-3,4):
                    r((x+j*.018,.067,.008),(x+j*.004,.057,h),.011,'ceb169' if j%2 else 'c39346')
                b(x,.065,h*.81,.062,.042,.029,RED,1)
            return f'墙边竹扫帚（另补{n}把）'
        if '斧头插在' in s:
            spot(.554,.416,.704)
            b(0,.213,.157,.35,.35,.314,'70402a',1)
            b(0,.213,.314,.333,.333,.012,'cea16c',1)
            for radius in (.138,.094,.057):self.ring(0,.213,.322,radius,'ac704b')
            for j in range(7):
                a=j*2*pi/7
                b(.163*cos(a),.213+.163*sin(a),.143,.04,.054,.279,WOOD,3,a)
            b(-.047,.219,.373,.16,.071,.118,'697577')
            b(-.111,.219,.341,.058,.085,.079,'a6b3ad')
            r((-.04,.219,.393),(.229,.211,.653),.023,'a97038')
            return '树桩与嵌入的斧头'
        if '剪下来的好看枝子' in s or '门口的水缸裂了' in s or '门口的破罐子种' in s:
            spot(.354,.342,.753,'门口' in s)
            jug(.17,0)
            r((.05,.092,.248),(.066,.068,.186),.005,INK)
            r((.066,.068,.186),(.043,.042,.15),.005,INK)
            if '仙人掌' in s:
                for x,z,h in ((0,.427,.369),(-.063,.418,.157),(.068,.39,.174)):
                    b(x,.17,z,.083,.088,h,'518452',3)
            else:
                for i in (-1,0,1):
                    x=i*.124
                    z=.712-.106*abs(i)
                    r((0,.17,.251),(x,.17,z),.009,WOOD)
                    for j in (-1,1):
                        r((x*.72,.17,z-.115),(x+.044*j,.17,z-.067),.004,WOOD)
                        b(x+.036*j,.17,z-.062,.067,.036,.027,'7b9843',3,j*.47)
                    b(x,.17,z,.041,.046,.061,'d47274',3)
            return '裂罐与绿植'
        if '最里面藏着一瓶' in s:
            wall(.133,.133,.004,.31,floor=True,back=True)
            bottle(0,.067,0,'427057',.289)
            b(0,.067,.114,.083,.083,.071,CREAM,1)
            return '后墙酒瓶'
        if '挂两双长靴' in s or '两双一样的靴子' in s or '一排雪鞋' in s:
            hung='挂' in s
            wall(.69,.295,.71 if hung else .004,.529,True)
            if hung:board(.69,.466,.069)
            for j in range(4):
                x=(j-1.5)*.163
                b(x,.114,.241,.126,.129,.346,'674538',1)
                b(x,.152,.088,.129,.261,.131,'755138',3)
                b(x,.15,.033,.131,.266,.036,INK,3)
                b(x,.112,.411,.129,.134,.029,RED if j<2 else BLUE,1)
                b(x,.112,.429,.104,.105,.009,INK,1)
                if hung:r((x,.02,.468),(x,.081,.414),.01,BRASS)
            return '两双靴子'
        if '门边的椰壳' in s or '木屑扫成一堆' in s or '屋角的花瓣' in s:
            spot(.438,.338,.327,'门边' in s)
            if '椰壳' in s:
                for j in range(3):
                    for i in range(3-j):
                        b((i-1+.5*j)*.127,.156,.067+.086*j,.146,.153,.128,WOOD,3)
            else:
                for i in range(26):
                    b(rnd.uniform(-.17,.17),rnd.uniform(.04,.294),.006+.003*(i%4),.043,.023,.009,
                      'd8a669' if '木屑' in s else ('fba7ad' if i%2 else 'ffced6'),3,rnd.uniform(-pi,pi))
            return '墙脚椰壳' if '椰' in s else '木屑堆' if '木屑' in s else '零落花瓣'
        if '墙上一排帽子' in s or '墙上还挂着修桥' in s or '墙上的安全帽' in s:
            wall(1.22,.237,1.26,.839)
            for j in range(4):
                x=(j-1.5)*.3
                z=.154+j*.144
                r((x,0,z),(x,.125,z),.015,WOOD)
                b(x,.117,z,.21,.202,.155,PAINT[j] if '安全' not in s else BRASS,3)
                b(x,.117,z-.044,.264,.219,.017,INK,1)
            return '不同挂高的帽子'
        if '墙上一排钩子' in s or '墙上挂着一排掉下来的铃' in s or '墙上挂着一只旧羊铃' in s or '门边有一只小小的铃' in s:
            n=1 if '一只' in s else 5
            wall(.143*n,.104,.91 if n==1 else 1.36,.265,near='门边' in s)
            board(.143*n,.228,.055)
            for j in range(n):
                x=(j-(n-1)/2)*.143
                r((x,.02,.227),(x,.077,.227),.011,INK)
                self.ring(x,.063,.202,.026,INK,True)
                b(x,.063,.123,.086,.083,.112,BRASS,3)
                b(x,.063,.083,.11,.099,.037,'c28231',1)
                b(x,.063,.057,.039,.039,.043,INK,3)
            return '墙钩与铃铛'
        if '墙上画着一条船' in s:
            wall(.812,.023,1.24,.627)
            for paths in [[(-.376,.196),(-.287,.073),(.253,.073),(.362,.196),(-.376,.196)],
                          [(0,.196),(0,.579),(-.261,.247),(0,.247)],[(.04,.487),(.213,.247),(.04,.247),(.04,.487)]]:
                for p,q in zip(paths,paths[1:]):r((p[0],.003,p[1]),(q[0],.003,q[1]),.009,BLUE)
            return '墙面帆船线稿'
        if '墙角叠着十条厚毯子' in s:
            spot(.47,.383,.68)
            for j in range(10):
                b(0,.196,.031+.062*j,.446,.337,.062,PAINT[j%5],angle=.026*sin(j))
            return '十条叠毯'
        if '墙上钉着一张画的地图' in s or '墙上的地图插着小旗' in s or '墙上的海图' in s:
            wall(.688,.069,1.22,.475)
            b(0,.007,.236,.671,.016,.467,CREAM)
            for j in range(4):
                b(.21*cos(j*2.7),.016,.24+.106*sin(j*2.7),.18,.009,.131,BLUE if '海图' in s else '889f63',3)
            for j in range(6):
                p=(-.264+j*.091,.024,.214+.121*cos(j*1.56))
                q=(p[0]+.091,.024,.214+.121*cos((j+1)*1.56))
                r(p,q,.005,INK)
                if j%2:
                    if '小旗' in s:
                        b(p[0],.036,p[2],.006,.007,.087,WOOD)
                        b(p[0]+.024,.036,p[2]+.03,.04,.007,.023,RED)
                    else:
                        for k in (-1,1):r((p[0]-.019,.034,p[2]-.019*k),(p[0]+.019,.034,p[2]+.019*k),.006,RED)
            return '手绘地图'
        if '晾着的毛巾' in s or '狗的毛巾' in s or '橙色的背心挂' in s:
            vest='背心' in s
            wall(.682,.147,.894,.912,near=vest)
            for j in (-1,1):
                z=.824 if j==1 or vest else .558
                x=j*(.113 if vest else .171)
                r((x,0,z),(x,.088,z),.012,BRASS)
                b(x,.079,z-.224,.211,.048,.482,'e97c30' if vest else CREAM if j==1 else BLUE)
                b(x,.109,z-.396,.211,.014,.038,'ffe4ab' if vest else RED)
                if vest:b(x,.081,z-.218,.078,.061,.081,'b05737')
            return '挂起的工作背心' if vest else '高低毛巾'
        if '小碟子一排' in s:
            wall(.713,.154,1.18,.314)
            shelf(.707,.236,.148)
            for j in range(5):
                x=(j-2)*.134
                b(x,.076,.251,.116,.116,.027,BLUE,1)
                b(x,.076,.27,.101,.101,.025,CREAM if j%2 else 'eee8d8',3)
            return '盐碟'

        if '食槽边缘' in s:
            # The three cattle pen variants share the trough top at .49
            # and an asymmetric origin (the hanging ring extends to 1.356).
            w,d,t=on_model('牛栏和食槽_')
            for j in range(3):
                b((j-1)*.462,.89*d/2.646,t-.808,.495,.049,.006,'cca370',3)
            return '食槽内沿磨痕'
        if '羊毛毯叠在床脚' in s:
            w,d,t=on_model('单人床_')
            for i in range(3):
                b(0,-.364*d,.585+.041*i,w*.84,.269,.044,'ae4b3c' if i%2 else 'cf7053')
            for x in (-.306,.292):
                b(x,-.364*d,.691,.025,.263,.005,CREAM)
            return '单人床脚叠毯'
        if '后墙有一块松掉' in s:
            wall(.258,.047,.36,1.77,back=True)
            b(0,.019,.877,.22,.041,1.729,'926848')
            for i in (-1,1):screw(i*.079,.042,1.69)
            b(0,.028,.062,.212,.032,.042,'70472a')
            return '后墙突出木板'
        if '小篮子' in s or '门边的篮子' in s:
            n=3 if '一排' in s else 1
            spot(.236*n,.236,.323,True)
            for i in range(n):
                x=(i-(n-1)/2)*.23
                b(x,.119,.082,.195,.195,.164,'bb864b',1)
                for z in (.032,.083,.161):
                    b(x,.119,z,.205,.205,.015,'865432',1)
                b(x,.119,.169,.178,.178,.005,'583628',1)
                self.ring(x,.112,.177,.098,'b27c44',True)
            if n==1:
                b(0,.147,.194,.104,.011,.079,CREAM)
                b(.027,.154,.21,.018,.005,.023,RED)
            return '篮中的信' if n==1 else '门边提篮'
        if '一排小瓶' in s or '一列小瓶' in s or '放着一瓶薄荷油' in s or '门口的石头杯子' in s:
            n=1 if '门口' in s else 6
            wall(.118*n+.054,.162,1.,.384,near=n==1)
            shelf(.118*n+.046,.146,.156)
            if '杯子' in s:
                b(0,.08,.207,.097,.097,.122,'8b9080',1)
                b(0,.08,.269,.076,.076,.004,'50483b',1)
            else:
                for j in range(n):
                    bottle((j-(n-1)/2)*.116,.079,.146,'4e936e' if n==1 else '7f9ca8',.184)
            return '门侧石杯' if '杯子' in s else '薄荷油瓶' if n==1 else '墙边雨水瓶列'
        if '一排手杖' in s:
            wall(.52,.138,.004,1.24,near=True)
            board(.51,.72,.078)
            for j in range(5):
                x=(j-2)*.097
                z=1.025+.051*cos(j*2.)
                r((x,.071,0),(x,.071,z),.016,WOOD)
                r((x-.026,.071,z),(x+.039,.071,z),.024,INK)
                b(x,.064,.72,.056,.077,.039,BRASS)
            return '门边手杖与夹架'
        if '门边的哨子' in s or '耳塞挂在门边' in s or '六把钥匙' in s or '钉子下面画了一张笑脸' in s:
            n=4 if '耳塞' in s else 3 if '哨子' in s else 6 if '六把' in s else 1
            wall(.117*n+.08,.104,1.19,.395,near='门边' in s)
            board(.117*n+.078,.336,.069)
            for j in range(n):
                x=(j-(n-1)/2)*.117
                screw(x,.044,.339)
                for k in (-1,1):
                    r((x,.054,.335),(x+k*.018,.059,.188),.004,INK)
                    if n==4:b(x+k*.018,.059,.177,.026,.023,.039,PAINT[j],3)
                if n==3:
                    b(x,.059,.169,.056,.042,.047,PAINT[j],3)
                    b(x,.059,.133,.034,.031,.066,PAINT[j])
                    b(x,.077,.142,.024,.005,.01,INK)
                elif n in (1,6):
                    self.ring(x,.06,.172,.023,BRASS,True)
                    b(x,.06,.116,.013,.015,.064,BRASS)
                    b(x+.012,.06,.089,.027,.016,.013,BRASS)
                    if n==6:
                        for k in (-1,0,1):b(x+k*.014,.073,.208,.023,.024,.046,PAINT[j],3)
            if n==1:
                for k in (-1,1):
                    b(k*.022,.003,.061,.01,.008,.011,INK)
                    r((0,.004,.019),(k*.031,.004,.036),.004,INK)
            return {1:'挂钥匙的笑脸钉',3:'三种哨子',4:'四副耳塞',6:'六把贝壳钥匙'}[n]
        if '门口的苹果' in s or '门口的草药' in s or '门口的石头被' in s:
            spot(.42,.273,.362,True)
            if '石头' in s:
                b(0,.136,.128,.405,.266,.256,'8c8d85',3)
                b(0,.136,.248,.176,.156,.028,'bcb6a4',3)
                return '门边磨光的石头'
            b(0,.132,.054,.39,.24,.108,WOOD)
            for i in range(3):
                x=(i-1)*.116
                if '苹果' in s:
                    b(x,.13,.145,.101,.098,.091,RED,3)
                    r((x,.13,.182),(x+.015,.13,.217),.005,INK)
                else:
                    for k in (-1,0,1):
                        r((x,.13,.106),(x+.041*k,.13,.302),.006,'758240')
                        b(x+.041*k,.13,.294,.035,.039,.075,'698b45',3)
            return '门边苹果盒' if '苹果' in s else '门口草药'
        if '窗边的本子' in s or '那扇窗下垫了一张旧报纸' in s or '笛子放在窗边' in s or '铁做的小鸟' in s or '修好的收音机' in s:
            self.sill(.43)
            if '小鸟' in s:
                b(0,0,.013,.129,.079,.026,INK,1)
                r((0,0,.026),(0,0,.116),.009,BRASS)
                b(0,0,.139,.187,.079,.103,'536573',3)
                b(.061,0,.194,.079,.079,.079,'485664',3)
                b(.076,.037,.205,.014,.014,.014,INK,3)
                r((.089,0,.192),(.131,0,.184),.011,BRASS)
                return '铁鸟（静态）'
            if '笛子' in s:
                r((-.198,0,.015),(.198,0,.015),.015,'b98a52')
                for i in range(6):b(-.123+i*.038,0,.031,.013,.013,.004,INK,1)
                return '窗台竹笛'
            if '收音机' in s:
                b(0,0,.088,.252,.115,.176,WOOD)
                r((-.048,.05,.088),(-.048,.064,.088),.064,INK)
                for x in (.045,.089):r((x,.05,.051),(x,.066,.051),.016,BRASS)
                b(.07,.059,.122,.087,.01,.047,CREAM)
                return '窗边收音机'
            b(0,0,.009,.265,.149,.018,CREAM)
            for i in (-1,1):
                for j in range(4):b(i*.064,-.046+j*.03,.019,.091,.005,.003,'766354')
            return '窗台报纸' if '报纸' in s else '窗边记录本'
        if '地板上的颜料' in s or '油漆溅在地上' in s or '锯屑扫成一堆' in s or '轮子里倒出来的沙' in s:
            sand='沙' in s
            spot(.57,.32,.045,sand)
            for i in range(23):
                b(rnd.uniform(-.212,.212),rnd.uniform(.078,.247),.003+.0007*i,
                  rnd.uniform(.023,.093),rnd.uniform(.02,.084),.006,
                  'd4bc8c' if sand else 'cca16d' if '锯屑' in s else PAINT[i%6],3,.576*i)
            return '墙脚砂粒' if sand else '墙脚锯末' if '锯屑' in s else '落地漆斑'
        if '柱子上的铁环' in s or '大厅的柱子上还钉着' in s or '木柱被盐' in s or '柱子两边的地' in s or '柱子上绑着一只' in s:
            radius=self.post()
            if '盐' in s:
                for k in range(6):
                    h=.234+k*.063
                    b(0,-radius,h,2*radius+.011,2*radius+.011,.016,'ccc2a3',1)
                return '柱脚盐纹'
            if '地磨' in s:
                for k in (-1,1):b(k*(radius+.142),-radius,.007,.238,.289,.006,'ada38f',3)
                return '柱脚磨痕'
            if '手套' in s:
                b(0,-radius,1.37,2*radius+.012,2*radius+.012,.021,WOOD,1)
                b(0,.017,1.303,.099,.043,.169,BLUE,3)
                b(.051,.018,1.32,.04,.035,.08,BLUE,3)
                return '遗落的手套'
            r((0,-.016,1.11),(0,.058,1.11),.023,'665f52')
            self.ring(0,.043,1.06,.064,'b3b2a5',True)
            return '拴马的铁环' if '拴马' in s else '铁环亮边'
        if '一排洗靴子的水龙头' in s:
            wall(.93,.193,.355,.332,True)
            board(.897,.23,.104)
            for j in range(4):
                x=(j-1.5)*.22
                r((x,.03,.224),(x,.16,.224),.022,'697c77')
                r((x,.16,.224),(x,.16,.146),.022,'697c77')
                b(x,.093,.267,.069,.019,.033,RED)
            return '洗靴水龙头'
        if '太阳' in s or '墙上画一个笑脸' in s or '墙上画着一只被电到的猫' in s:
            if '太阳' in s and '画了一个太阳' not in s:return ''
            wall(.41,.033,1.31,.435)
            sun='太阳' in s
            tone='cc761f' if sun else INK
            self.ring(0,.004,.215,.119,tone,True)
            if sun:
                for i in range(10):
                    a=i*pi/5
                    r((.143*cos(a),.004,.215+.143*sin(a)),(.187*cos(a),.004,.215+.187*sin(a)),.007,tone)
            else:
                for k in (-1,1):
                    b(.047*k,.004,.234,.021,.012,.031,tone)
                    r((0,.004,.15),(.058*k,.004,.182),.007,tone)
                    if '猫' in s:
                        r((.097*k,.004,.276),(.098*k,.004,.36),.008,tone)
                        r((.098*k,.004,.36),(.038*k,.004,.327),.008,tone)
                        for j in range(2):r((.083*k,.004,.198-j*.019),(.161*k,.004,.199-.04*j),.006,tone)
            return '墙面太阳' if sun else '墙面猫脸' if '猫' in s else '墙面笑脸'
        if any(k in s for k in ('墙上贴着每年的纪录','墙上贴着晚点','门口贴着今天烧','墙上的木片记着','走的人会在门后写','墙上每天画一次山','每一根羽毛下面','第一百根羽毛','今天扫了几块板','墙上有两排横线')):
            wall(.601,.04,1.27,.433,near='门' in s)
            feather='羽毛' in s
            n=1 if '第一百' in s else 4
            for i in range(n):
                x=(i-(n-1)/2)*.144
                if feather:
                    r((x,.021,.143),(x+.036,.021,.386),.004,INK)
                    for j in range(7):
                        for k in (-1,1):
                            r((x+.01+.003*j,.019,.174+.023*j),(x+.01+.003*j+.021*k,.019,.211+.023*j),.006,'8e826b')
                elif '横线' in s:
                    for z in (.054,.314):b(x,.004,z+.012*i,.107,.01,.011,INK)
                    continue
                else:
                    b(x,.006,.216,.132,.014,.36,'b6885a' if '木片' in s else CREAM)
                    screw(x,.017,.35)
                for j in range(i+2):b(x-.036+j*.016,.017,.097,.006,.009,.043,INK)
            return '墙面羽毛和刻线' if feather else '高低两排横线' if '横线' in s else '挂签与记数线（无可读内容）'
        if '墙上画着鱼的大小' in s or '在墙上画一条自己家的鱼' in s:
            wall(.729,.048,1.02,.81)
            for j in range(3):
                c=PAINT[j]
                z=.154+j*.242
                size=.141+.032*j
                b(.017,.005,z,2*size,.015,.136,c,3)
                for k in (-1,1):r((-.73*size,.009,z),(-1.38*size,.009,z+k*.083),.014,c)
                b(.6*size,.018,z+.021,.021,.021,.021,INK,3)
            return '三条彩鱼'

        from outland_details import draw
        return draw(self,s,NoPlace)


@lru_cache(maxsize=1)
def exterior_marks():
    # Read the bake receipt so a door detail is counted only when attached
    # to the actual moving panel, and is never duplicated on the wall.
    from pathlib import Path
    import json
    path=Path(__file__).resolve().parents[2]/'game/terrain/outland/index.json'
    return json.loads(path.read_bytes()).get('details',{})


def add(home,report=None):
    from outland_fixtures import INTERIOR
    marks=Marks(home)
    total=0
    hardware=exterior_marks().get(str(home.h['编号']),{})
    for i,s in enumerate(home.h['痕迹']):
        if str(i) in hardware:
            total+=1
            if report is not None:
                report.append([home.h['编号'],i+1,s,'外观细节',hardware[str(i)],0,'房屋外观','','',''])
            continue
        if home.h['编号'] not in INTERIOR.get(s,()):
            if report is not None:
                report.append([home.h['编号'],i+1,s,'仅作背景','',0,'','','',''])
            continue
        marks.place=''
        marks.scale=1.
        before=sum(map(len,home.mesh))
        try:
            detail=marks.draw(s)
            state='静态细节' if detail else '未还原'
        except NoPlace:
            detail=''
            state='缺少可用位置'
        count=(sum(map(len,home.mesh))-before)//80
        assert bool(count)==bool(detail),(home.h['编号'],s,detail,count)
        total+=int(bool(detail))
        if report is not None:
            report.append([home.h['编号'],i+1,s,state,detail,count]+(
                [marks.place,round(marks.u,3),round(marks.v,3),round(marks.z,3)] if count else ['']*4))
    return total


def audit():
    from outland_rooms import source,adapt,join_flights,Interior,verify,large_plan,DIRT,WOOD as timber
    from collections import Counter
    import csv,sys
    from pathlib import Path
    large_plan.PAVING.update(earth=('a98f68',DIRT),pale=('d2ae7c',timber))
    rows=[]
    plans=source(Path(sys.argv[1]))
    for raw in plans.values():
        h=adapt(raw)
        join_flights(h)
        home=Interior(h,'outland')
        if not h['里面']:continue
        add(home,rows)
        assert not home.collider
        if '--export' in sys.argv:verify(home.export()[0])
    print('houses',len(plans),'observations',len(rows),'phrases',len(set(q[2] for q in rows)),Counter(q[3] for q in rows))
    print('placements',sum(q[5] for q in rows), 'interior houses',len(set(q[0] for q in rows if q[5])))
    done=[q for q in rows if q[4]]
    print('including exteriors',len(done),'houses',len({q[0] for q in done}),'phrases',len({q[2] for q in done}))
    with open(sys.argv[2],'w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow('编号 序号 设计原文 状态 实现部分 实例数 位置 u v z'.split())
        writer.writerows(rows)


if __name__=='__main__':audit()
