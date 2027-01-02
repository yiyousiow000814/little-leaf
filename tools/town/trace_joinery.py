"""Detailed joinery and furnishings left after static trace placement.

Only use a visually anchored support. Seat orientation is stated in local
metres with +V forward. For a window looking at a street or landmark the
chair will face out, without assuming the target is actually visible.
"""
from math import pi,sin,cos,atan2,hypot,tau
import shapely as sh
import numpy as np
from mesh import Frame, shade
from trace_models import INK, GOLD, CLOTH, ring, vessel
import trace_fit as fit
import trace_lived as tl
import trace_seat as seat

RULES="""
kite M/wall_c_kite 天花板上卡着一只
view open 一张椅子永远朝着窗 椅子朝着窗 窗边的椅子朝着铁轨 靠窗的位子要早来 窗边那格光最好 有一把椅子朝着外面的云 窗边一把椅子朝着雪山
view dent 靠窗的位子坐垫塌 靠窗的椅子坐垫塌
view armchair 窗边的椅子正对着灯塔
view potpair 两张椅子，一张对着花
view pair 两张椅子朝着街
view footpad 窗边的坐垫朝外
door sewing 椅子朝着门
storage stepchair 一张桌子少一把椅子
storage spare 会搬出自己家的
book slider 梯子只推到第三架
fixture satchel 腰带上的钉子袋挂在椅背
fixture flying 椅子腿上缠着各种绳结
fixture wool 椅子腿上缠着毛
fixture weave 椅背上搭着三条围巾
fixture care 最小那张椅子缝补过四次
fixture yarn 椅子下面永远滚着一颗毛线球
fixture emblem 每件卖出去的椅子 都在底下刻一片小叶子
fixture weather 只买了一把好椅子
fixture mismatch 每个人的凳子高度不一样
fixture side 两把椅子一样旧 两张椅子，中间那条界线
fixture feet 椅子前面的地板
fixture scratch 椅子两边扶手都给猫抓
fixture slippers 椅子旁边一块木板
fixture unfinished 椅背上搭着一条没有织完
fixture string 椅背搭着一条量
fixture kiln 炉边一张椅子的扶手
pass weather 走廊的椅子比屋里的
corner tooth 桌子的一角被猫咬过
corner down 桌面凹下去一点
corner shiny 桌角有一块磨圆了
corner coasters 木格子压出来的
corner carve 刻着一小片叶子
corner moon 刻了一个小小的月亮
corner shell 一只海螺放在柜台边
corner sticky 柜台黏黏
corner ruler 柜台上刻着一把尺
corner print 柜台上的灰里有一排小脚印
corner warmcup 柜台上永远多热着一杯
corner hand 吧台的边被手臂磨
corner photo 羊爬上过屋顶两次
hinge Z/grip_honey 门把手有一点黏
hinge Z/grip_fiber 门把手很冰
hinge Z/grip_scarf 门把手上系着一条布
hinge Z/grip_fiber 门把手上绕着毛线
hinge Z/grip_blue 门把手也有一点蓝
steps pack 十二只小垫子叠在楼梯底下
steps boots 鞋一年换三双
steps ware 提前半个月囤的货
tiles tile 屋顶漏了就从桌上拿一片
entry milk 门口的牛奶桶倒过来
entry broken 接雨的桶下面木板发黑
entry cats 猫窝有三个
fridge Z/fridge_day 冰箱上写着今天星期几
fridge Z/fridge_plate 冰箱上夹着明天的菜单
fridge Z/fridge_view 冰箱门上贴着客人寄回来的画
fridge Z/fridge_train 冰箱上贴着时刻表
misc Z/button 纽扣滚到柜子下面
bath M/floor_water 浴室门口有水脚印
thread Z/rope 一根细线从窗口拉到晒衣竿
thread Z/thread 一条细线从窗口拉到屋顶
"""
RULES=[(t,s,k if '/' in k else 'K/'+k)
       for s,k,*words in (line.split() for line in RULES.strip().splitlines()) for t in words]
WOOD='925236'
LAC='683b2a'
CREAM='f4daad'


def levels(h):
    levels=h.get('外观',{}).get('层',[])
    base={r.get('层',i):r['底'] for i,r in enumerate(levels,1) if isinstance(r,dict) and '底' in r}
    z=0.
    for i,level in enumerate(h['里面']):
        if not i:
            yield h
            continue
        flights=(h.get('楼梯') or {}).get('每层',[])
        if i<=len(flights):z+=flights[i-1].get('升',0)
        n=level.get('层',i+1)
        bottom=level.get('地板高',level.get('底',base.get(n,z)))
        if not bottom:continue
        info=dict(level,底=bottom)
        for kind in ('门','窗'):
            ops=level.get(kind,h.get('外观',{}).get(kind,[]))
            if isinstance(ops,list):info[kind]=[dict(d,层=1) for d in ops if isinstance(d,dict) and d.get('层',n)==n]
        yield dict(h,里面=[info])


def free(h,r,key,x,y,a,rows):
    if any(t in r.get('名','') for t in ('厕所','浴室','洗澡','阳台','楼梯')):return
    z=fit.lift(h,r,x,y)
    if not fit.valid(h,r,key,x,y,z,a,rows,clear=.065):return
    rect=tl._rect(x,y,a,*tl.bounds(key))
    poly=tl._polygon(r)
    if poly.centroid.distance(rect)<.44:return
    if poly.buffer(-.021).covers(rect):
        # Never narrow the first metre in front of a door, including
        # an open jamb. Existing furniture is left where it was.
        for u,v,b,d in tl._openings(h):
            if tl._rect(u,v,b,(-d['宽']/2-.13,-1.08),(d['宽']/2+.13,1.08)).intersects(rect):return
        return tl._row(key,x,y,z,a)


def view(h,site,key,rows):
    # Place facing the opening. Keep doors clear by sitting to one side.
    for plan in levels(h):
        for x,y,a,w in tl._openings(plan,site=='view'):
            if w.get('底',0)>1.38:continue
            for r in tl._rooms(plan):
                poly=tl._polygon(r)
                if poly.distance(sh.Point(x,y))>.19:continue
                if any(t in r.get('名','') for t in ('厨房','仓库','柴房','过道')):continue
                if poly.area<4.7:continue
                for sign in ((1,) if site=='view' else (1,-1)):
                    for offset in ((0.,.18,-.18,.37,-.37,.58,-.58) if site=='view' else (1.19,-1.19)):
                        for depth in (.53,.79,1.03,1.41):
                            if site=='door' and depth<1.03:continue
                            u=x-sign*depth*sin(a)+offset*cos(a)
                            v=y+sign*depth*cos(a)+offset*sin(a)
                            angle=atan2(y-v,x-u)-pi/2 if site=='door' else a+pi-atan2(offset*.35,depth)
                            if not poly.contains(sh.Point(u,v)):continue
                            if not poly.covers(sh.LineString([(u,v),(x-sign*.14*sin(a),y+sign*.14*cos(a))])):continue
                            answer=free(plan,r,key,u,v,angle,rows)
                            if answer:return answer


def along_wall(h,site,key,rows):
    lo,hi=tl.bounds(key)
    half=.5*(hi[0]-lo[0])
    for plan in levels(h):
        for r,p,x,y,a,length in tl._walls(plan,half+.065):
            if length<2*half+.14:continue
            name=r.get('名','')
            role=r.get('类','')
            if site=='storage':
                if role not in ('store','work','laundry') and not any(t in name for t in ('柴房','仓','储','后房','后间')):continue
                if not any('桌' in q.get('东西','') for rr in tl._rooms(h) for q in tl._furniture(h,rr)):continue
            if site=='pass' and not any(t in name for t in ('过道','廊')):continue
            if site=='fixture':
                if role in ('pass','pass+','land','wash','laundry','bath','store'):continue
                if key in ('K/emblem','K/rock') and not role=='shop':continue
            for t in (.09,.91,.34,.66,.5):
                u=half+.07+(length-half*2-.14)*t-(lo[0]+hi[0])*.5
                v=.084-lo[1]
                px=x+cos(a)*u-sin(a)*v
                py=y+sin(a)*u+cos(a)*v
                trial=free(plan,r,key,px,py,a,rows)
                # The rear work-bag projects past the chair. Keep away
                # from the lower sloping panel inside vaulted rooms.
                if trial and key=='K/satchel':
                    for offset in (.55,.4,.24):
                        clear=free(plan,r,key,px-offset*sin(a),py+offset*cos(a),a,rows)
                        if clear:return clear
                if trial:return trial


def shelf(h,key,rows):
    # The third bookcase, never a generic wall. Ladder wheels on floor.
    for plan in levels(h):
        for room in tl._rooms(plan):
            books=[q for q in tl._furniture(plan,room) if '书架' in q.get('东西','')]
            if len(books)<3:continue
            q=books[2]
            l,b,r,t=tl._item(q).bounds
            for a in ([0,pi] if r-l>t-b else [pi/2,-pi/2]):
                dx=-(r-l)*.5*sin(a)
                dy=(t-b)*.5*cos(a)
                for off in (0.,.16,-.16):
                    x=(r+l)*.5+dx-.222*sin(a)+off*cos(a)
                    y=(b+t)*.5+dy+.222*cos(a)+off*sin(a)
                    if not tl._polygon(room).covers(sh.Point(x,y)):continue
                    if fit.valid(plan,room,key,x,y,fit.lift(plan,room,x,y),a,rows,clear=.004):
                        return tl._row(key,x,y,fit.lift(plan,room,x,y),a)


def surface(h,key,rows,api):
    target=key[2:]
    for q,model,x,z,neg,a,*_ in seat.items(h,api):
        names='桌'
        if target in ('shell','sticky','ruler','print','warmcup','hand','moon'):names='柜台 吧台'
        if target=='photo':names='柜'
        if not any(t in q['东西'] for t in names.split()):continue
        if target=='tooth' and any(t in q['东西'] for t in ('圆桌','茶几')):continue
        if target in ('tooth','shiny','hand'):
            table=api.table_mesh(model)
            if not table:continue
            top,p,blocked=table
            l,b,r,t=p.bounds
            choices=[]
            for px in (l+.034,r-.034):
                for py in (t-.036,b+.036):
                    part=sh.box(px-.029,py-.029,px+.029,py+.029)
                    if p.covers(part) and not blocked.intersects(part):
                        choices.append((px,py,top,0))
        else:choices=tl._clear_areas(api,model,key)
        for i,j,top,turn in choices:
            if not .48<top<1.37:continue
            u=x+cos(a)*i+sin(a)*j
            v=-neg+sin(a)*i-cos(a)*j
            height=z+top+.002
            if tl._fit_frame(key,u,v,height,a+turn,rows):return tl._row(key,u,v,height,a+turn)


def toe(h,key,rows,api):
    for q,model,x,z,neg,a,*_ in seat.items(h,api):
        if '柜' not in q['东西']:continue
        tris=api.table_triangles(model)
        ground=tris[tris[:,:,1].min(1)<.017][:,:,[0,2]]
        span=tris[tris[:,:,1].max(1)<1.12][:,:,[0,2]]
        if not len(span):continue
        solid=sh.union_all(sh.polygons(ground)).buffer(.013)
        outline=sh.union_all(sh.polygons(span))
        l,b,r,t=outline.bounds
        for du in np.arange(l+.02,r-.02,.031):
            for dv in (t-.017,b+.017):
                if not outline.contains(sh.Point(du,dv)) or solid.intersects(sh.Point(du,dv)):continue
                u=x+cos(a)*du+sin(a)*dv
                v=-neg+sin(a)*du-cos(a)*dv
                if tl._fit_frame(key,u,v,z+.006,a,rows):
                    return tl._row(key,u,v,z+.006,a)


def beside(h,key,rows):
    stair=(h.get('楼梯') or {}).get('范围')
    if not stair:return
    poly=sh.box(*stair)
    for r,p,x,y,a,length in tl._walls(h,.32):
        if length<.68:continue
        for t in [.34,.66,.5,.18,.82]:
            u=x+cos(a)*t*length-.31*sin(a)
            v=y+sin(a)*t*length+.31*cos(a)
            if poly.distance(sh.Point(u,v))>1.12:continue
            trial=free(h,r,key,u,v,a,rows)
            if trial:return trial


def apply(h,s,k,rows,api):
    if s=='kite':
        # The bare classifier “one” refers to this household's kite craft.
        owner=h.get('住的人') or {}
        if isinstance(owner,dict) and owner.get('谁')=='糊风筝的人':
            from trace_finish import ceiling
            return ceiling(h,k,rows,kite_owner=True)
    if s in ('view','door'):return view(h,s,k,rows)
    if s in ('storage','pass','fixture'):return along_wall(h,s,k,rows)
    if s=='book':return shelf(h,k,rows)
    if s=='hinge':return fit.door(h,k)
    if s in ('corner','tiles'):return surface(h,k,rows,api)
    if s=='entry':return tl._floor_site(h,'f' if k.endswith('cats') else 'e',k,rows)
    if s=='steps':return beside(h,k,rows)
    if s=='misc':return toe(h,k,rows,api)
    if s=='thread':
        roof=h.get('外观',{}).get('屋顶')
        if not isinstance(roof,dict):return
        info=dict(roof)
        if info.get('脊')=='山墙朝街':
            # When the ridge runs perpendicular to the street, use the
            # windows below the side eaves. A gable is not horizontal.
            return fit.panes(h,k,rows,across=True)
    if s=='bath':
        for plan in levels(h):
            pos=fit.material(plan,'near',k,rows)
            if pos:return pos
    if s=='fridge':
        for plan in levels(h):
            for w in [k,'K/small_'+k.split('_')[1]]:
                pos=fit.plinth(plan,'kitchen',w,rows)
                if pos:return pos


def supplement(h,rows,notes,counters,api):
    for line in notes:
        if line[3] not in ('待处理','待定位'):continue
        rule=next(((s,k) for t,s,k in RULES if t in line[2]),None)
        if not rule:continue
        s,k=rule
        item=apply(h,s,k,rows,api)
        if item:
            counters[item[0]]+=1
            rows.append(item)
            line[3]='已放置局部细节'
        elif s in ('view','door','storage','hinge','fridge','corner','book','pass','steps'):
            line[3]='待定位'


def roundbox(f,x,y,z,w,d,h,r,c):
    # Soft bevel on a lacquered plank, including the two narrow end faces.
    rim=[]
    for side,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(4):
            a=pi*.5*(side+j/3)
            rim.append((x+sx*(w*.5-r)+r*cos(a),y+sy*(d*.5-r)+r*sin(a)))
    for i,p in enumerate(rim):
        q=rim[(i+1)%len(rim)]
        f.q((*p,z-h*.5),(*q,z-h*.5),(*q,z+h*.5),(*p,z+h*.5),shade(c,.91))
        for sign in [-1,1]:
            a=z+sign*h*.5
            f.tri((x,y,a),(*p,a),(*q,a),c)


def cold(f,details,small=False):
    base=.042
    h=.912 if small else 1.444
    w=.41 if small else .51
    d=.34 if small else .39
    for i in [-1,1]:
        for j in [-1,1]:f.b((w/2-.06)*i,d*.36*j,base*.5,.049,.054,base+.006,INK)
    roundbox(f,0,0,(h+base)*.5,w,d,h-base,.032,'82aba2')
    n=1 if small else 2
    for j in range(n):
        low,high=([.059,h-.017] if small else [[.059,.98],[.992,h-.017]][j])
        roundbox(f,0,d*.5+.018,(low+high)*.5,w-.018,.042,high-low,.02,'d1ddbd')
        anchor=((low+high)*.5 if small else (.834 if j==0 else 1.124))
        x=w*.5-.056
        for i in [-1,1]:
            p=x,d*.5+.034,anchor+i*.074
            f.rod(p,(x,d*.5+.078,p[2]),.011,'b47c40')
            f.ball(x,d*.5+.078,p[2],.012,GOLD)
        f.rod((x,d*.5+.078,anchor-.074),(x,d*.5+.078,anchor+.074),.012,GOLD,n=10)
    for i in range(9):
        f.b((i-4)*.032,d*.5+.04,.109,.018,.004,.005,'859682')
    q=f.sub(-.039,d*.5+.045,.703 if small else 1.218)
    q.b(0,0,0,.247,.012,.172,'f7e6bc')
    q.ball(0,.013,.076,.015,CLOTH[0])
    if details=='day':
        for i in range(7):
            q.b((i-3)*.03,.009,0,.019,.006,.06,CLOTH[i])
        q.ball(-.03,.016,-.046,.011,INK)
    elif details=='view':
        q.b(0,.009,0,.222,.004,.143,'b2dbe1')
        q.ball(.062,.015,.034,.019,'ffe08c',.15,n=11)
        for j,c in enumerate(['8d9bb3','688c79','6b945b']):
            for i in range(17):
                x=(i+.5)*.013-.11
                height=.101-j*.025+.014*sin(i*.54+j*2.1)
                q.b(x,.013+.003*j,height*.5-.071,.0132,.0031,height,c)
        q.b(-.042,.023,-.016,.05,.005,.032,'fff0cc')
        q.tri((-.077,.027,-.002),(-.006,.027,-.002),(-.046,.027,.027),'bc5440')
        q.b(-.055,.028,-.023,.013,.004,.021,'865342')
        for i in [0,1]:
            q.b(-.034+.012*i,.028,-.012,.008,.004,.012,'7596bc')
    elif details=='plate':
        for j in range(3):
            x=(j-1)*.078
            ring(q,x,.011,-.01,.029,INK,True)
            q.ball(x,.014,-.01,.016,CLOTH[j],.32)
    else:
        for j in range(5):
            q.b(0,.011,-.058+j*.026,.186,.009,.006,INK)
        ring(q,-.039,.02,.038,.027,CLOTH[0],True)


def stool(f,h=.433,wood=WOOD):
    for i in [-1,1]:
        for j in [-1,1]:
            f.rod((.174*i,.16*j,0),(.141*i,.14*j,h-.02),.015,wood,.023)
            f.rod((.146*i,.141*j,.217*h),(.151*i,.146*j,.278*h),.022,LAC)
        f.rod((.159*i,-.145,.121),(.159*i,.145,.121),.009,wood)
        f.b(0,.139*i,h-.045,.314,.04,.04,wood)
    roundbox(f,0,0,h-.022,.391,.382,.044,.036,shade(wood,1.14))


def chair(f,kind,wood=WOOD):
    h=.433
    stool(f,h,wood)
    for s in [-1,1]:
        f.rod((.148*s,-.156,h-.03),(.174*s,-.219,h+.426),.019,wood,.016)
        f.ball(.174*s,-.219,h+.431,.018,wood,rz=1.31)
        if kind in ('armchair','scratch','kiln','weather','rock'):
            f.rod((.176*s,.129,h),(.186*s,.115,h+.183),.014,wood)
            roundbox(f,.178*s,-.023,h+.19,.048,.364,.034,.019,shade(wood,1.16))
            if kind=='scratch':
                for j in range(5):
                    q=f.sub(.178*s+.006*(j-2),.097,h+.207)
                    q.rod((0,0,0),(.006,-.043+.01*sin(j),.001),.002,LAC)
            if kind in ('armchair','kiln'):
                f.ball(.177*s,.064,h+.207,.013,'d09557',6,.096)
    for i in range(-2,3):
        x=.057*i
        f.rod((x,-.149,h+.01),(x,-.211,h+.363),.009,wood,.01)
    roundbox(f,0,-.212,h+.362,.361,.043,.082,.016,shade(wood,1.05))
    if kind not in ('stepchair','emblem','feet','spare','stool','slippers'):
        pad=f.sub(0,.009,h)
        seat.pad(pad,{'open':'728884','dent':'b68758','weather':'956c53','rock':'705447'}.get(kind,'b85c38'),
                 .066 if kind=='dent' else .025,r=.176)
        if kind=='care':
            for i in [-1,1]:
                for j in [-1,1]:
                    x,y=i*.068,j*.061
                    f.b(x,y,.023,.067,.054,.006,CLOTH[(i+2*j)%8])
                    for p in range(4):f.b(x+(p-1.5)*.014,y,.027,.003,.046,.002,CREAM)
    if kind=='stepchair':
        for i in [-1,1]:
            for j in range(9):
                f.ball(i*.083+.033*sin(j),.065*cos(j),h+.001,.026,shade(wood,1.25+.09*sin(j)),1.56,.052)
    elif kind in ('satchel','weave','string','unfinished'):
        if kind=='satchel':
            roundbox(f,0,-.291,.698,.22,.096,.164,.028,'976242')
            for i in [-1,1]:
                f.b(i*.079,-.245,.844,.031,.124,.013,LAC)
                f.b(i*.079,-.298,.809,.031,.012,.065,LAC)
                f.b(i*.079,-.191,.799,.031,.014,.084,LAC)
                f.ball(i*.079,-.179,.774,.009,GOLD)
            for j in range(5):
                x=(j-2)*.029
                f.rod((x,-.31,.752),(x-.006,-.302,.811+.016*sin(j)),.005,'71757e')
                f.ball(x-.006,-.302,.811+.016*sin(j),.011,'89938f',rz=.34)
        elif kind=='string':
            for i in range(10):
                f.ball(.028*(i-4.5),-.213,.848,.011,GOLD)
            f.rod((-.147,-.214,.844),(.147,-.214,.844),.005,CREAM)
        else:
            for i in range(3 if kind=='weave' else 1):
                x=(i-1)*.084 if kind=='weave' else 0.
                c=CLOTH[i+1]
                f.b(x,-.212,.844,.081,.108,.018,c)
                for j in [-1,1]:
                    d=.145+.046*i+.139*(j<0)
                    y=-.21+j*.051
                    f.b(x,y,.838-.5*d,.081,.014,d,c)
                    f.b(x,y,.862-d,.083,.017,.012,CREAM)
                    for n in range(7):
                        f.rod((x+(n-3)*.011,y,.841-d),(x+(n-3)*.011+.002,y,.81-d+.005*sin(n)),.003,c)

    elif kind in ('flying','wool'):
        for i in [-1,1]:
            q=f.sub(.164*i,.151,.118)
            for j in range(7):ring(q,0,0,.009*j,.019,CLOTH[2] if kind=='flying' else CREAM,wire=.005)
            for j in range(8):
                q.ball(.017*sin(j),.018*cos(j),.036*sin(j)+.039,.014,CREAM if kind=='wool' else CLOTH[j],.9,.86)
    elif kind=='emblem':
        # Inlay set into the underside of the overhang, above the front rail.
        q=f.sub(0,.176,h-.044)
        q.rod((-.033,0,-.001),(.033,0,-.001),.0015,'6f482c')
        for j in range(6):
            x=(j-2.5)*.009
            d=.01*(1-abs(x)/.035)
            for side in [-1,1]:q.rod((x,0,-.002),(x+.007,d*side,-.002),.0017,INK)
    elif kind=='yarn':
        f.ball(.026,-.04,.067,.068,CLOTH[0],1,.98,n=11)
        for j in range(6):
            a=j*.013-.037
            ring(f,.026,-.04,.066+a,(.067**2-a*a)**.5,'97352b',wire=.003)
    elif kind in ('feet','slippers'):
        for i in [-1,1]:
            if kind=='feet':f.ball(.088*i,.212,.002,.038,'885632',1.22,.048)
        if kind=='slippers':
            roundbox(f,.351,0,.032,.244,.316,.064,.014,'c2834b')
    elif kind=='bright':
        q=f.sub(-.381,0)
        q.rod((0,0,0),(0,0,.026),.128,LAC)
        q.rod((0,0,.022),(0,0,1.03),.014,GOLD)
        q.rod((0,0,.913),(0,0,1.117),.121,'ffe193',.078,n=10)
        ring(q,0,0,.915,.121,CREAM)
    elif kind=='sewing':
        q=f.sub(.271,0)
        q.rod((0,0,0),(0,0,.073),.062,'d46a57',.069,n=8)
        for i in range(3):
            q.rod(((i-1)*.038,0,.061),((i-1)*.038,0,.109),.016,CLOTH[i])


def draw(key):
    k=key[2:]
    f=Frame(key=key)
    if k.startswith('small_'):cold(f,k.split('_')[1],True)
    elif k in ('open','dent','armchair','sewing','stepchair','spare','satchel','flying','wool','weave','care',
               'yarn','emblem','rock','weather','bright','feet','scratch','slippers','unfinished','string','kiln'):
        chair(f,k)
    elif k in ('potpair','pair','side'):
        for i in [-1,1]:
            q=f.sub(.307*i,0,0,.07*i)
            chair(q,'open' if i==1 else 'weather')
        if k=='potpair':
            p=f.sub(-.34,.43)
            vessel(p,0,0,'a85838',.089,True)
            for n in range(5):
                x,y=.056*sin(n*4.2),.067*cos(n*4.2)
                z=.36+.045*sin(n*2.1)
                p.rod((.021*sin(n),0,.068),(x,y,z),.006,'60985d',.003)
                for m in range(5):
                    p.ball(x+.028*sin(m*tau/5),y+.028*cos(m*tau/5),z,.024,CLOTH[2] if n%2 else CREAM,1,.51)
                p.ball(x,y,z,.018,'d9893e')
        elif k=='side':
            f.b(0,0,.002,.008,.384,.004,LAC)
    elif k=='footpad':seat.pad(f,'928e62',.049,r=.193)
    elif k=='mismatch':
        for i in [-1,1]:stool(f.sub(i*.23,0),.363+i*.047)
    elif k=='milk':
        f.rod((0,0,.089),(0,0,.381),.145,'7c8c8d',.151,n=12)
        f.rod((0,0,0),(0,0,.09),.081,'91a7ad',.144,n=12)
        for z in [.095,.325,.384]:
            ring(f,0,0,z,.151,'bbb9a6',wire=.011)
        seat.pad(f.sub(0,0,.383),'af6a3a',.02,r=.146)
    elif k=='slider':
        for i in [-1,1]:
            x=.188*i
            f.rod((x-.018,.156,.044),(x+.018,.156,.044),.044,INK)
            f.rod((x,.159,.071),(x,-.19,1.812),.022,WOOD)
            f.ball(x,-.191,1.812,.022,GOLD)
        for j in range(7):
            z=.217+.244*j
            f.b(0,.159-.349*(z-.071)/1.741,z,.391,.07,.039,shade(WOOD,1.16+.06*sin(j)))
    elif k in ('tooth','shiny','hand'):
        for j in range(5):
            x=(j-2)*.008
            if k=='tooth':
                f.rod((x,-.012,.002),(x+.005,.015*sin(j)+.008,.002),.002,LAC,.001)
            else:f.ball(x,.004*sin(j),.002,.006,'da9c59',3.26,.22)
    elif k=='down':
        for j in range(3):ring(f,0,0,.002,.088-j*.004,'b97b45',wire=.002,ratio=.71)
        f.ball(0,0,.002,.079,'bc8151',.67,.018,n=11)
    elif k=='coasters':
        for j in range(7):
            f.b(0,(j-3)*.02,.002,.135,.002,.004,LAC)
            f.b((j-3)*.02,0,.003,.002,.135,.004,LAC)
    elif k=='carve':
        for i in [-1,1]:
            f.rod((-.028,0,.002),(.007,.014*i,.002),.002,LAC)
            f.rod((.007,.014*i,.002),(.026,0,.002),.002,LAC)
        f.rod((-.041,0,.002),(.026,0,.002),.002,LAC)
    elif k=='moon':
        for j in range(12):
            a=j*.293
            f.rod((.022*cos(a),.022*sin(a),.002),(.022*cos(a+.293),.022*sin(a+.293),.002),.002,LAC)
    elif k=='shell':
        f.rod((-.079,0,.044),(.07,0,.055),.012,'e4b081',.055)
        for j in range(5):
            f.ball(.009+j*.009,0,.048,.047,CREAM,1,.96)
        f.ball(.036,-.028,.054,.052,'f1c598',1.16,.57)
    elif k in ('print','sticky'):
        for j in range(6):
            f.ball(.031*(j-2.5),.011*(-1)**j,.002,.009,INK if k=='print' else 'b3703e',1.43,.16)
    elif k=='ruler':
        f.b(0,0,.002,.444,.015,.004,'be9056')
        for i in range(22):f.b((i-10.5)*.02,0,.005,.002,.012 if i%5==0 else .006,.002,INK)
    elif k in ('warmcup','plate'):
        vessel(f,0,0,'729aa1',.053,True)
        ring(f,.042,0,.026,.024,'729aa1',True)
    elif k=='photo':
        roundbox(f,0,0,.007,.167,.083,.014,.01,WOOD)
        f.b(0,0,.082,.16,.018,.144,WOOD)
        f.b(0,.01,.082,.146,.009,.131,'adc6be')
        f.tri((-.073,.016,.023),(.073,.016,.023),(.031,.016,.089),CLOTH[0])
        for j in range(7):
            f.ball(.018+.019*sin(j),.02,.101+.012*cos(j),.011,CREAM,.31,.92)
        f.ball(-.009,.022,.112,.013,LAC,.27)
    elif k=='tile':
        for i in range(3):f.b(0,0,.012+i*.026,.11,.188,.024,'bc6642',rot=.041*sin(i))
    elif k=='pack':
        for i in range(12):
            roundbox(f.sub(0,0,i*.052,.061*sin(i)),0,0,.026,.337,.308,.052,.044,CLOTH[i%8])
    elif k=='boots':
        for i in range(6):
            x=(i-2.5)*.088
            f.ball(x,0,.029,.041,shade(WOOD,1-.045*i),2.2,.73)
            f.rod((x,-.037,.028),(x,-.037,.119),.04,LAC)
            ring(f,x,-.037,.119,.04,GOLD)
    elif k=='ware':
        for i in range(3):roundbox(f,0,0,i*.19+.095,.39,.32,.19,.016,shade(WOOD,1+i*.09))
    elif k=='broken':
        f.b(0,0,.016,.329,.248,.032,INK)
        vessel(f.sub(0,0,.032),0,0,CLOTH[1],.11)
        f.rod((.122,.05,.031),(.123,.047,.075),.009,CREAM)
        f.ball(.123,.047,.075,.024,'b35d39',1,.67)
    elif k=='cats':
        for i in [-1,0,1]:
            q=f.sub(.298*i,.052*cos(i))
            q.ball(0,0,.035,.134,'bd9360',.89,.26)
            ring(q,0,0,.069,.118,CLOTH[2+i],wire=.025,ratio=.86)
    else:raise ValueError(key)
