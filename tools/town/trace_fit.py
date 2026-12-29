"""Fit visible details to the measured house, its doors and its furnishings."""
from math import sin,cos,pi,hypot
import numpy as np
import shapely as sh
from mesh import Frame,shade
from trace_models import CLOTH,GOLD,INK,vessel,ring
import trace_lived as tl
import trace_seat
import trace_mount
district=''
RULES="""
door grip_flour 门把手上永远有一点白 门把手上总有一点面粉
door grip_dark 门把手黑亮黑亮
door grip_knot 门把手换成了一个绳结
door grip_copper 门把手是一段剩下的铜箍
kitchen fridge_day 冰箱上写着今天星期几
kitchen fridge_view 冰箱门上贴着客人寄回来的画
kitchen fridge_plate 冰箱上夹着明天的菜单
kitchen fridge_train 冰箱上贴着时刻表
window thread 一条细线从窗口拉到屋顶
window rope 一根细线从窗口拉到晒衣竿
window pale 窗边的地板给浇花
window M/wall_g_curtain 窗帘白天拉着
window M/wall_g_strings 弦挂在窗边
doorbell bell 铃装在厨房门口
rug mat_darn 地垫边上缝过
rug mat_fade 圆毯中间颜色最浅
rug mat_ring 茶杯底在毯子边
guard ladder 梯子有一级换过
guard backrest 椅子的背都缺中间 椅背是缺一块
guard cutladder 梯子比去年短了一格
guard mixed 这把凳子比较矮 凳子高矮不一样
guard perch 凳子是船头剩下的那一截
guard stool 柜台边的椅子
guard week 桌边一格一格的小抽屉
guard tee 凳子一边比较矮
guard arm 窗边的椅子没有坐垫
guard scuff 柜台前面的地有点黏
guard patch 石磨旁边的地板换过
seat cat 琴盖上放着猫爪印
seat mark 吧台的边被手肘磨圆
seat ring 桌子不用上漆
seat fur 每张椅子上都有毛 猫坐过的椅子上有一圈毛
near M/floor_water 浴室门口有水脚印
sky pin 屋顶地上钉着一颗铜钉
stair M/floor_glove 一只手套掉在楼梯上
stair M/floor_tea 楼梯中间有一只小茶盘
stair M/floor_bowl 台阶边放着一碗
stair M/floor_gloss 楼梯第三级的漆磨掉
stair M/floor_pair 楼梯最下一级磨出
cabinet button 纽扣滚到柜子下面
w paper 蒸汽把墙角的纸
w hammer 梳草的木耙
w petals 制服的口袋翻出来
w vests 四件背心挂一排
w sprout 围裙口袋里都是种子
w apron 围裙口袋里总有面粉
w blank 墙上空着一格
w holes 线头塞进墙洞里
w colors 墙刷到一半
t tea 茶渣晒干
t shoes 屐带的布头
t bronze 杯垫、鞋底、地板，都是软木

e steps 门前坡上垫着三角木
e pail 听得见水滴进桶
"""
RULES=[(t,s,k if '/' in k else 'Z/'+k)
       for s,k,*words in (line.split() for line in RULES.strip().splitlines() if line) for t in words]

def door(h,key):
    # The first index denotes the real interior door, not a world point.
    # Keep the handle offset in the rotating leaf frame.
    if not district:return
    head,_=trace_mount.room(district,str(h['编号']))
    if not head[3]:return
    i=min(range(len(head[3])),key=lambda n:(head[3][n][1],abs(head[3][n][2])))
    *_,width,height,style=head[3][i]
    return [key,i,round(min(1.,(height-.018)*.52),6),round(width-.138,6),0]

def valid(h,room,key,u,v,z,a,rows,clear=.02,exclude=None):
    lo,hi=tl.bounds(key)
    rect=tl._rect(u,v,a,lo,hi)
    if not tl._polygon(room).buffer(.002).covers(rect):return False
    if not tl._fit_frame(key,u,v,z,a,rows):return False
    if any(q is not exclude and tl._item(q).distance(rect)<clear for q in tl._furniture(h,room)):return False
    if hi[2]>.024:
        if any(sh.Point(x,y).distance(rect)<d['宽']/2+.39 for x,y,_,d in tl._openings(h)):return False
        stair=(h.get('楼梯') or {}).get('范围')
        if stair and sh.box(*stair).distance(rect)<.35:return False
    return True

def lift(h,r,x,y):
    z=tl._base(h,r)
    rug=r.get('地毯')
    if isinstance(rug,dict) and rug.get('范围') and sh.box(*rug['范围']).contains(sh.Point(x,y)):return z+.02
    return z+.005

def plinth(h,site,key,rows):
    # Back against a clear wall length, facing the inside of a room.
    lo,hi=tl.bounds(key)
    span=hi[0]-lo[0]
    short=key[2:]
    windows=list(tl._openings(h,True))
    for r,p,x,y,a,length in tl._walls(h,.5*span+.05):
        if length<span+.09:continue
        names=' '.join(q.get('东西','') for q in tl._furniture(h,r))
        if site=='kitchen' and ('冰箱' in names or not any(t in names for t in ('灶','备菜','水槽','锅'))):continue
        if site=='guard':
            tokens={'ladder':'架 货柜','cutladder':'架 椅','mixed':'桌 凳',
                    'perch':'桌','tee':'纺','backrest':'桌',
                    'arm':'桌 椅'}.get(short,'')
            if tokens and not any(t in names+r.get('名','') for t in tokens.split()):continue
            if short=='backrest' and '开背椅' in names:continue
        for j in (.5,.04,.96,.22,.78):
            dist=span*.5+.042+(length-span-.084)*j
            t=dist-(lo[0]+hi[0])*.5
            u=x+t*cos(a)-(.009-lo[1])*sin(a)
            v=y+t*sin(a)+(.009-lo[1])*cos(a)
            z=lift(h,r,u,v)
            if (hi[2]>1.12 and any(hypot(u-wx,v-wy)<(d['宽']+span)*.5+.122 for wx,wy,_,d in windows)):continue
            if short=='arm' and not any(hypot(u-wx,v-wy)<1.04 for wx,wy,_,d in windows):continue
            if not valid(h,r,key,u,v,z,a,rows,clear=.065):continue
            # A fridge or stool must leave the centre of the room accessible.
            if hi[2]>.3 and p.centroid.distance(tl._rect(u,v,a,lo,hi))<.43:continue
            if site=='kitchen':
                front=tl._rect(u-.27*sin(a),v+.27*cos(a),a,lo,hi)
                if any(tl._item(q).intersects(front) for q in tl._furniture(h,r)):continue
            return tl._row(key,u,v,z,a)

def near_piece(h,key,rows):
    target={'Z/scuff':'柜台','Z/patch':'石磨','Z/week':'桌','Z/stool':'柜台'}[key]
    for r in tl._rooms(h):
        for q in tl._furniture(h,r):
            if target not in q.get('东西',''):continue
            x,y,u,v=tl._item(q).bounds
            for cx,cy,a in (((x+u)*.5,y-.271,pi),((x+u)*.5,v+.271,0),(x-.271,(y+v)*.5,pi/2),(u+.271,(y+v)*.5,-pi/2)):
                z=lift(h,r,cx,cy)
                if valid(h,r,key,cx,cy,z,a,rows):return tl._row(key,cx,cy,z,a)

def panes(h,key,rows,across=False):
    fl=h['里面'][0]
    for op in fl.get('内窗',[]):
        if key!='M/wall_g_strings' or op['宽']<.64 or op['高']<.71:continue
        if op['向']=='u':x,y,a=op['中'],op['在'],0
        else:x,y,a=op['在'],op['中'],pi/2
        z=op['底']+op['高']-.616
        if tl._fit_frame(key,x,y,z,a,rows):return tl._row(key,x,y,z,a)
    for x,y,a,d in tl._openings(h,True):
        if d.get('面')=='圆' or d['宽']<.71:continue
        h0=d.get('底',.94)
        if key=='Z/pale':
            u=x-.218*sin(a)
            v=y+.218*cos(a)
            for r in tl._rooms(h):
                z=lift(h,r,u,v)
                if valid(h,r,key,u,v,z,a,rows):return tl._row(key,u,v,z,a)
        elif key=='M/wall_g_curtain':
            z=h0+d.get('高',1.1)-.655
            u,v=x-.032*sin(a),y+.032*cos(a)
            if tl._fit_frame(key,u,v,z,a,rows):return tl._row(key,u,v,z,a)
        elif key in ('Z/thread','Z/rope'):
            roof=h.get('外观',{}).get('屋顶')
            if not isinstance(roof,dict) or not isinstance(roof.get('檐口'),(float,int)):continue
            if d.get('块') or d.get('面') not in (('W','E') if across else ('S','N')):continue
            if not across and roof.get('脊')!='跟街平行':continue
            height=roof['檐口']-.138-h0
            if not .9<height<7.4:continue
            thickness=d.get('墙厚',h.get('外墙厚',.4))
            u,v=x+(thickness+.003)*sin(a),y-(thickness+.003)*cos(a)
            kind=key+'_'+str(round(height*100))
            if tl._fit_frame(kind,u,v,h0,a,rows):return tl._row(kind,u,v,h0,a)

def material(h,site,key,rows):
    for r in h['里面'][0]['房间']:
        if site=='near' and r.get('类') not in ('bath','wc'):continue
        if site=='doorbell' and not any(t in ' '.join(q.get('东西','') for q in tl._furniture(h,r)) for t in ('灶','水槽')):continue
        poly=tl._polygon(r)
        for x,y,a,d in tl._openings(h):
            if poly.distance(sh.Point(x,y))>.2:continue
            if site=='near':
                for sign in (1,-1):
                    u,v=x-sign*.36*sin(a),y+sign*.36*cos(a)
                    z=lift(h,r,u,v)
                    if valid(h,r,key,u,v,z,a,rows):return tl._row(key,u,v,z,a)
            else:
                for s in (-1,1):
                    for t in (-1,1):
                        u=x+cos(a)*(d['宽']/2+.118)*s-sin(a)*t*.069
                        v=y+sin(a)*(d['宽']/2+.118)*s+cos(a)*t*.069
                        yaw=a if t>0 else a+pi
                        if valid(h,r,key,u,v,1.81,yaw,rows,clear=.002):return tl._row(key,u,v,1.81,yaw)

def stair(h,key,rows):
    from timber_rooms import stairs
    level=h['里面'][0]
    flight=level.get('上楼') or {}
    if '段' not in flight:return
    n=flight['级数']
    target={'M/floor_tea':n//2,'M/floor_glove':1,'M/floor_gloss':2}.get(key,0)
    for i,x,y,d,a,platform in stairs(flight):
        if i!=target or d<.192 or flight['宽']<.77:continue
        offset=0. if key.endswith(('pair','gloss')) else flight['宽']/2-.172
        z=level['底']+(i+1)*level['层高']/n+.003
        u,v=x+sin(a)*offset,y-cos(a)*offset
        if tl._fit_frame(key,u,v,z,a-pi/2,rows):return tl._row(key,u,v,z,a-pi/2)

def cabinet(h,key,rows,api):
    # Hide the button just under the cabinet edge, but only where there is
    # space under a raised plinth and no overlapping foot.
    for q,model,x,z,neg,a,*rest in trace_seat.items(h,api):
        if '柜' not in q.get('东西',''):continue
        tris=api.table_triangles(model)
        ground=tris[tris[:,:,1].min(1)<.029]
        reach=tris[tris[:,:,1].max(1)<.82]
        if not len(reach):continue
        front=reach[:,:,2].max()-.024
        for dx in (0,.099,-.099):
            if len(ground) and np.any((ground[:,:,2].max(1)>front-.023)&(ground[:,:,0].min(1)<dx+.023)&(ground[:,:,0].max(1)>dx-.023)):continue
            u=x+cos(a)*dx+sin(a)*front
            v=-neg+sin(a)*dx-cos(a)*front
            if tl._fit_frame(key,u,v,z+.005,a,rows):return tl._row(key,u,v,z+.005,a)

def surface(h,key,rows,api):
    words={'cat':'琴','ring':'桌','mark':'吧台','fur':'椅 凳'}
    name=key[2:]
    for q,model,x,z,neg,a,*_ in trace_seat.items(h,api):
        if not any(t in q.get('东西','') for t in words[name].split()):continue
        for i,j,top,turn in tl._clear_areas(api,model,key):
            if name=='fur' and top>.61:continue
            if name=='mark' and top<.78:continue
            if name=='cat' and top<.68:continue
            u=x+cos(a)*i+sin(a)*j
            v=-neg+sin(a)*i-cos(a)*j
            b=z+top+.0025
            if tl._fit_frame(key,u,v,b,a+turn,rows):return tl._row(key,u,v,b,a+turn)

def supplement(h,rows,notes,counters,api):
    for line in notes:
        if line[3] not in ('待处理','待定位'):continue
        rule=next(((s,k) for t,s,k in RULES if t in line[2]),None)
        if not rule:continue
        site,key=rule
        result=None
        if site=='door':result=door(h,key)
        elif site=='stair':result=stair(h,key,rows)
        elif site in ('guard','kitchen'):
            if key in ('Z/scuff','Z/week','Z/stool','Z/patch'):result=near_piece(h,key,rows)
            else:result=plinth(h,site,key,rows)
        elif site=='window':result=panes(h,key,rows)
        elif site in ('near','doorbell'):result=material(h,site,key,rows)
        elif site=='sky':
            for i,f in enumerate(h['里面']):
                for r in f['房间']:
                    if r.get('类')!='roof':continue
                    p=tl._polygon(r).representative_point()
                    z=f.get('底',0)
                    if tl._fit_frame(key,p.x,p.y,z+.003,0,rows):result=tl._row(key,p.x,p.y,z+.003,0)
        elif site=='cabinet':result=cabinet(h,key,rows,api)
        elif site=='seat':result=surface(h,key,rows,api)
        else:
            found=tl.recover(h,'f' if site=='rug' else site,key,set(),rows,api)
            if found:result=found[0]
        if result:
            counters[result[0]]+=1
            rows.append(result)
            line[3]='已放置局部细节'
        elif site=='door':
            line[3]='待定位'


def draw(key):
    f=Frame(key=key)
    k=key[2:]
    oak='975831'
    sand='f3dfb2'
    if k.startswith('grip'):
        for s in [-1,1]:
            y=s*.078
            if k.endswith(('flour','honey','blue')):
                color={'grip_flour':'fff6da','grip_honey':'bf701f','grip_blue':'376aa1'}[k]
                # Fine smudges overlap the upper plane by a fraction of a
                # millimetre. Keep the silhouette soft instead of sugar cubes.
                for j in range(49):
                    x=.026*sin(j*2.39)+.009*sin(j*4.71)
                    v=.009*cos(j*4.18)+.004*cos(j*.53)
                    f.ball(x,y+v,.01956,.00083+.0032*(j%9==0),shade(color,.88+.1*sin(j)),.68,.21,n=8)
            elif k.endswith(('fiber','scarf')):
                for j in range(14):
                    x=.007*(j-8)
                    for i in range(12):
                        def spot(angle):
                            return (x+.007*angle/12,y+.026*cos(angle*pi/6),.026*sin(angle*pi/6))
                        f.rod(spot(i),spot(i+1),.0036,'c8a368' if k.endswith('fiber') else CLOTH[0],n=4)
                if k.endswith('scarf'):f.b(-.049,y+s*.025,-.047,.029,.009,.116,CLOTH[0])
            elif k.endswith('dark'):
                f.rod((-.058,y,0),(.062,y,0),.022,'423133')
            elif k.endswith('knot'):
                for i in range(6):ring(f,0,y+s*.008*i,0,.023,'d9ae78',True,.006)
                for i in [-1,1]:
                    f.rod((0,y+s*.042,0),(i*.012,y+s*.048,-.086+i*.01),.006,'c29767')
            else:
                f.rod((-.071,y,0),(.072,y,0),.022,'b4653b',n=12)
                for i in [-1,1]:
                    f.rod((i*.061,y,0),(i*.068,y,0),.024,'e2a765')
    elif k.startswith('fridge'):
        from trace_joinery import cold
        cold(f,k.split('_')[1])
    elif k.startswith(('rope','thread')):
        z=int(k.split('_')[1])*.01
        f.rod((0,0,0),(0,-.09,0),.014,oak)
        f.rod((0,-.09,0),(.21,-.18,z),.003,'755238')
        f.rod((.21,0,z),(.21,-.22,z),.018,oak)
        if k.startswith('rope'):
            f.rod((-.24,-.18,z),(.32,-.18,z),.013,oak)
    elif k in ('pale','scuff','mark','ring','fur','cat'):
        if k=='ring':
            ring(f,0,0,.002,.044,'986438',wire=.002)
        elif k=='cat':
            f.ball(0,0,.002,.015,'c5a680',rz=.12)
            for i in range(4):
                f.ball(.012*(i-1.5),.023-.005*abs(i-1.5),.002,.005,'c5a680',rz=.28)
        elif k=='fur':
            for i in range(15):
                x,y=.07*cos(i),.065*sin(i)
                f.rod((x,y,.0015),(x-.025*y/.07,y+.024*x/.07,.0015),.0013,'e8ceb0')
        else:
            r=.063 if k=='mark' else .155
            f.ball(0,0,.002,r,'d1a06c' if k!='scuff' else '8e5d3b',.47,.002/r,n=12)
    elif k=='patch':
        for i in range(4):f.b((i-1.5)*.089,0,.003,.087,.41,.006,shade(oak,1.13+.11*sin(i)))
    elif k=='bell':
        from trace_wall import bell
        f.b(0,.044,0,.022,.116,.024,GOLD)
        bell(f,0,.094,-.091,.064)
    elif k.startswith('mat'):
        if k=='mat_fade':
            f.rod((0,0,0),(0,0,.012),.32,CLOTH[6],n=24)
            for j in range(4):
                f.rod((0,0,.012+j*.002),(0,0,.014+j*.002),.26-.05*j,shade(CLOTH[6],1.1+j*.1),n=24)
        else:
            f.b(0,0,.006,.655,.466,.012,CLOTH[1])
            for s in [-1,1]:f.b(.303*s,0,.013,.015,.461,.004,sand)
            if k=='mat_ring':ring(f,-.238,.145,.014,.041,INK,wire=.002)
            else:
                for i in range(12):
                    f.b(.304,.017*i,.016,.045,.007,.005,CLOTH[7],rot=.24*sin(i))
    elif k.endswith('ladder'):
        h=1.51 if k=='ladder' else 1.24
        for s in [-1,1]:
            f.rod((.187*s,.13,0),(.187*s,-.127,h),.024,oak)
        for i in range(1,6 if k=='ladder' else 5):
            f.b(0,.13-.257*(i*.254/h),i*.254,.381,.046,.038,'ceb27d' if i==3 else oak)
    elif k=='week':
        f.b(0,0,.293,.41,.36,.586,oak)
        for j in range(4):
            for i in [-1,1]:
                f.b(i*.096,.19,.092+j*.134,.181,.026,.128,'c68752')
                f.ball(i*.096,.215,.092+j*.134,.016,GOLD)
    elif k in ('mixed','perch','stool','tee','arm','backrest'):
        h=.304 if k in ('tee','mixed') else .432
        for s in [-1,1]:
            for t in [-1,1]:f.rod((s*.16,t*.16,0),(s*.133,t*.133,h),.021,oak,.026)
            if k in ('arm','backrest'):
                f.rod((s*.144,-.125,h),(s*.165,-.19,h+.38),.022,oak)
                f.b(s*.115,-.184,h+.327,.124,.036,.098,'b87648')
        if k in ('arm','backrest'):
            f.b(0,0,h,.391,.373,.042,'be8054')
            if k=='arm':f.b(0,-.18,h+.327,.133,.036,.098,'b87648')
        else:
            f.rod((0,0,h-.016),(0,0,h+.03),.211,oak,n=16)
            if k=='perch':
                ring(f,0,0,h+.03,.165,'d5aa72')
    elif k in ('pin','button'):
        f.rod((0,0,0),(0,0,.007),.014,GOLD if k=='pin' else CLOTH[0])
        if k=='button':
            for i in [-1,1]:f.ball(i*.004,0,.007,.002,INK)

    elif k in ('sprout','apron','vests','petals'):
        n=4 if k=='vests' else 1
        f.b(0,.017,.34,n*.343,.033,.042,oak)
        for i in range(n):
            q=f.sub((i-(n-1)/2)*.344,.039)
            q.rod((0,0,.35),(0,.047,.348),.009,GOLD)
            for s in [-1,1]:
                q.rod((0,.026,.346),(.08*s,0,.235),.009,sand)
            q.b(0,0,.006,.261,.026,.496,CLOTH[(i+1)%8])
            q.b(0,.021,-.10,.19,.018,.14,CLOTH[5])
            for j in range(11):
                if k in ('sprout','apron'):
                    q.ball(.071*sin(2.4*j),.031,-.066+.029*sin(j),.008,oak if k=='sprout' else 'fffbde')
            if k=='petals':q.b(.077,.045,-.143,.115,.035,.152,sand,rot=.23)
    elif k=='hammer':
        f.rod((0,.043,-.46),(0,.043,.46),.014,oak)
        f.b(0,.043,.426,.37,.043,.051,oak)
        for j in range(11):f.b(.032*(j-5),.049,.477,.01,.012,.115,oak)
    elif k in ('colors','blank','paper','holes'):
        if k=='colors':
            for i in range(23):
                high=.26+.034*sin(i*.61)
                f.b(.046*(i-11),.006,high*.5-.13,.046,.009,high,CLOTH[1])
        elif k=='holes':
            f.ball(0,.008,0,.032,INK,.22)
            for j in range(6):f.rod((0,.019,0),(.044*sin(j),.023,-.067-.011*j),.003,CLOTH[j])
        else:
            f.b(0,.008,0,.27,.012,.326,'dfcca1')
            if k=='paper':
                f.rod((-.13,.015,-.16),(.13,.018,-.14),.016,sand)
            else:
                f.ball(.01,.021,.143,.006,INK)
    elif k=='pail':
        vessel(f,0,0,CLOTH[1],.139,True)
        ring(f,0,0,.071,.119,GOLD)
    elif k=='steps':
        for j in range(6):f.b(0,.042*(j-2.5),.009*(j+1),.381,.042,.018*(j+1),oak)
    elif k=='tea':
        f.b(0,0,.006,.231,.162,.012,'d2a980')
        for j in range(49):
            f.ball(.092*sin(j*3.42),.066*sin(j*1.3),.016,.008,'607343',.52,.53)
    elif k=='shoes':
        for j in range(6):
            f.b(0,0,j*.004+.002,.118,.024,.004,CLOTH[j],rot=.32*sin(j))
    elif k=='bronze':
        f.rod((0,0,0),(0,0,.011),.056,'ce9061',n=20)
        for j in range(14):
            f.ball(.042*cos(j),.044*sin(j),.011,.003,oak,rz=.47)
    else:raise ValueError(k)
