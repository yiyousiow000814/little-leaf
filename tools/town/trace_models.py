"""Small household objects specified by the district's 痕迹 notes, in u,v,z metres."""
from math import cos, sin, pi, tau
from random import Random
from mesh import Frame, shade

CLOTH = ('a44532','477275','ecb34b','6a8946','b75e50','6384a0','977194','da8650')
GOLD = 'c18c43'
INK = '483633'


def ring(f,x,y,z,r,c,vertical=False,wire=.004,ratio=1):
    def point(i):
        a=i*tau/20
        return (x+r*cos(a),y,z+ratio*r*sin(a)) if vertical else (x+r*cos(a),y+ratio*r*sin(a),z)
    for i in range(20):
        f.rod(point(i),point(i+1),wire,c,n=4)


def vessel(f,x,y,c,s=.06,full=False):
    f.rod((x,y,0),(x,y,s*.92),s*.54,c,s,n=12)
    ring(f,x,y,s*.92,s,c,wire=s*.062)
    f.rod((x,y,s*.91),(x,y,s*.93),s*.89,'dfca8b' if full else shade(c,.71),n=12)


def paper(f,n):
    for j in range(n):
        f.b(0,0,.009+j*.018,.146,.202,.018,'e1cb96',rot=.038*sin(j*2.1))
        f.b(0,0,.017+j*.018,.148,.204,.003,CLOTH[j%8],rot=.038*sin(j*2.1))


def tabletop(f,k,R):
    if k=='mini_breakfast':
        for j in range(2):
            for i in range(10):
                vessel(f.sub((j-.5)*.148,0,i*.024),0,0,shade(CLOTH[i%8],.81+.009*i+.1*j),.056+.001*i)
        return
    if k=='mini_frame_lamps':
        for j in range(2):
            q=f.sub((j-.5)*.105,0,0)
            q.rod((0,0,0),(0,0,.02),.045,'875d3d')
            if j:q.rod((0,0,.017),(0,0,.192),.04,'ffdfa0')
            ring(q,0,0,.19,.043,'976643')
            for i in range(6):
                x,y=.043*cos(i*tau/6),.043*sin(i*tau/6)
                q.rod((x,y,.012),(x,y,.19),.003,'be8a55',n=4)
        return
    if k in ('mini_crusts','mini_hoofcake'):
        f.b(0,0,.006,.184,.098,.012,'9d6543')
        for j in (-1,1):
            if k=='mini_crusts':
                for i in range(3+(j==1)):
                    z=.012+i*.013
                    f.rod((j*.043,0,z),(j*.043,0,z+.013),.037,'be8040',.036,n=12)
            else:
                for side in (-1,1):
                    q=f.sub(j*.043+side*.016,0,0,side*.21)
                    q.ball(0,0,.022,.015,'e4ac5c',1.93,.72)
        return
    if k=='breakfast':
        # Four stacks of five. Every rim has a different glaze or lip.
        for j in range(4):
            for i in range(5):
                r=.064+.002*i
                c=shade(CLOTH[(i+2*j)%8],.83+.043*j)
                vessel(f.sub((j%2-.5)*.157,(j//2-.5)*.155,i*.024),0,0,c,r)
        return
    if k in ('crusts','hoofcake','clayhoof','first_batch'):
        if k=='clayhoof':
            f.b(0,0,.012,.268,.213,.024,'b67854')
        else:
            f.rod((0,0,0),(0,0,.016),.15,'b88247',.156,n=22)
            ring(f,0,0,.018,.148,'d4ab64',wire=.007)
        for j in range(6):
            x=.083*(j%3-1)
            y=.083*(j//3-.5)
            q=f.sub(x,y,0,R.uniform(-.16,.16))
            if k in ('crusts','first_batch'):
                z=.017
                for i in range(1+(j%3 if k=='crusts' else 2)):
                    q.rod((0,0,z),(0,0,z+.012),.037,'bf7936',.035,n=10)
                    z+=.012
                for i in range(5):q.ball(R.uniform(-.021,.021),R.uniform(-.021,.021),z,.002,'f0ce8a',1,.5)
            else:
                for side in (-1,1):
                    p=q.sub(.017*side,0,0,.24*side)
                    if k=='clayhoof':p.ball(0,0,.024,.013,'925437',1.84,.21)
                    else:p.ball(0,0,.025,.016,'e0aa62',1.96,.63,n=9)
        return
    if k=='frame_lamps':
        for j in range(3):
            q=f.sub((j-1)*.099,.065 if j==1 else -.034,0)
            h=.17+.026*j
            q.rod((0,0,0),(0,0,.021),.046,'936343')
            if j==1:q.rod((0,0,.015),(0,0,h),.04,'efd197')
            ring(q,0,0,h,.044,'9c723f')
            for i in range(6):
                x,y=.044*cos(i*tau/6),.044*sin(i*tau/6)
                q.rod((x,y,.012),(x,y,h),.003,'b68d57',n=4)
        return
    if k in ('spare_pot','oldpot'):
        tabletop(f,'tea_lid' if k=='oldpot' else 'teapot',R)
        if k=='spare_pot':vessel(f,-.084,-.082,'769999',.047)
        return
    if k in ('wrappedpaper','parcel','seedpack','sealedbag','pouch'):
        if k=='pouch':
            f.ball(0,0,.036,.064,'ad5037',1.16,.58,n=9)
            ring(f,0,.066,.053,.026,GOLD,wire=.003,ratio=.55)
            f.b(0,.047,.044,.081,.017,.019,'b8874e')
            return
        f.b(0,0,.016,.152,.121,.032,'d6b273')
        f.tri((-.076,.06,.034),(.076,.06,.034),(0,-.042,.034),'eccb90')
        if k=='seedpack':
            for i in range(8):f.ball(R.uniform(-.06,.06),R.uniform(-.099,-.068),.005,.006,'846442',1.5,.77)
        elif k=='sealedbag':
            for col in (-1,1):
                f.ball(col*.012,.018,.035,.007,'905d37',2.,.24)
                f.ball(col*.012,-.019,.035,.007,'905d37',2.,.24)
            ring(f,0,0,.035,.039,'905d37',wire=.0018)
        else:
            f.b(0,0,.035,.008,.13,.004,'97553a')
            f.b(0,0,.036,.154,.008,.004,'97553a')
        return
    if k=='leafbook':
        paper(f,2)
        for i in range(5):
            q=f.sub(.068*(-1)**i,(i-2)*.043,.036,i*.21)
            q.ball(0,0,.002,.035,CLOTH[(i*3+2)%8],.37,.085,n=9)
            q.rod((-.04,0,.004),(.04,0,.005),.001,'f5d47a')
        paper(f.sub(0,0,.04,.055),1)
        return
    if k in ('felt','doublehole'):
        for i in range(1 if k=='felt' else 2):
            q=f.sub(0 if k=='felt' else (i-.5)*.161,0,0,.07*i)
            q.ball(0,0,.008,.079,'aa6944',1.05,.103,n=12)
            q.rod((0,0,.011),(0,0,.089),.064,'b87c58',.052,n=13)
            ring(q,0,0,.023,.061,'705249',wire=.009)
            if i:
                for j in (-1,1):q.ball(.026*j,0,.09,.014,INK,1.15,.13)
        return
    if k in ('scorched','cracked'):
        f.rod((-.143,0,.009),(.066,0,.009),.011,'8b593d',.008,n=8)
        f.ball(.088,0,.008,.058,'bb844c',.65,.16,n=10)
        if k=='scorched':f.ball(.105,.017,.015,.033,'563827',.49,.12,n=9)
        else:f.rod((.13,.022,.016),(.069,-.013,.018),.002,INK)
        return
    if k in ('incense','needleroll','flourpot'):
        if k=='flourpot':
            vessel(f,0,0,'ba8148',.077,True)
            f.ball(0,0,.07,.057,'f9e5bf',1,.39)
        elif k=='needleroll':
            f.b(0,0,.002,.164,.119,.004,'688281')
            for j in range(5):ring(f,(j-2)*.029,.027,.007,.009,CLOTH[j],wire=.004)
            for j in range(9):f.b((j-4)*.009,-.023,.01,.005,.036,.006,'cd9d5c')
            f.b(0,-.041,.011,.092,.009,.011,'946649')
            f.rod((-.06,-.03,.009),(-.055,.029,.01),.0015,'ece5cf')
        else:
            f.rod((0,0,0),(0,0,.012),.095,'76928c',n=13)
            for i in range(8):f.rod((-.045,i*.012-.05,.014),(.035*sin(1.24*i),i*.012-.05,.014),.003,'663938')
        return
    if k=='luncheon':
        for j in range(3):
            for i in range(3):
                y=(j%2)*.042-.02
                x=(j-1)*.095
                z=i*.046
                f.b(x,y,z+.023,.09,.121,.046,'814833')
                if (j,i)!=(2,2):
                    f.b(x,y,z+.041,.092,.123,.01,'b9503a')
                    f.b(x,y,z+.046,.091,.12,.001,'d79759')
                else:
                    f.b(x,y,z+.046,.077,.113,.002,'532c27')
            if j!=2:f.b((j-1)*.095,y,.14,.012,.122,.004,INK)
        return
    if k in ('bowlpair','jars_spice','milk'):
        if k=='bowlpair':
            vessel(f,-.077,.009,'6c9895',.069)
            vessel(f,.075,-.012,'f1d6a7',.065)
        elif k=='jars_spice':
            for j in range(3):
                x=(j-1)*.107
                vessel(f,x,0,('b36332','8d6741','a36d32')[j],.047)
                f.rod((x,0,.043),(x,0,.046),.042,'a44124')
                f.rod((x+.028*(j==2),0,.046),(x+.028*(j==2),0,.057),.048,'72402a',n=12)
        else:
            vessel(f,0,0,'609799',.048)
            f.rod((0,0,.045),(0,0,.047),.042,'fff5d7',n=14)
            ring(f,.042,0,.026,.017,'609799',True)
        return
    if k in ('coaster','wrist','crumb','redspice'):
        if k=='coaster':
            f.rod((0,0,0),(0,0,.008),.058,'859599',n=20)
            ring(f,0,0,.008,.055,'b4ad93',wire=.002)
            vessel(f,0,0,'876d49',.043)
        elif k=='wrist': f.ball(0,0,0,.076,'945f3d',.49,.029,n=12)
        else:
            if k=='crumb':
                f.b(-.026,.014,.04,.069,.066,.08,'bc884f')
                f.b(-.026,.014,.08,.064,.061,.003,'6a4925')
            for i in range(22):
                x,y=R.uniform(-.08,.08),R.uniform(-.058,.058)
                if k=='crumb':
                    f.ball(x,.01+y,.004,.006,'dab678',.57,.72)
                else:f.ball(x,y*.2,.002,.005,'b44926' if i%3 else 'dba944',1,.45)
        return
    if k=='patchpin':
        f.ball(0,0,.039,.068,'b9744f',.74,.64,n=12)
        for i in range(12):
            x,y=R.uniform(-.039,.039),R.uniform(-.033,.033)
            f.rod((x*.6,y*.6,.043),(x,y,.113),.001,'c0c1bc')
            f.ball(x,y,.113,.004,CLOTH[i%8])
        ring(f,.06,0,.029,.018,'9b5034',True)
        return
    if k in ('homework','stone_book','clipped_book','letter','old_stack','wrapped'):
        n={'homework':6,'old_stack':14,'wrapped':4}.get(k,1)
        paper(f.sub(-.09 if k=='homework' else 0,0,0,.09),n)
        if k=='homework':
            paper(f.sub(.09,.032,0,-.08),2)
        if k in ('stone_book','old_stack'):
            f.ball(.034,.032,n*.018+.016,.035,'888273',1.18,.56,n=9)
        if k in ('clipped_book','letter'):
            f.b(.025,.071,n*.018+.005,.042,.018,.011,GOLD)
        if k=='wrapped':
            f.b(0,0,.084,.166,.227,.024,'88a09c')
            f.b(0,0,.095,.17,.012,.006,INK)
            f.b(0,0,.095,.012,.23,.006,INK)
            for x in [-1,1]:ring(f,.015*x,0,.102,.015,INK,wire=.002,ratio=.42)
    elif k=='chess':
        f.b(0,0,.011,.33,.33,.022,'c99b54')
        for i in range(13):
            s=(i-6)*.024
            f.b(s,0,.023,.0015,.29,.0015,INK)
            f.b(0,s,.023,.29,.0015,.0015,INK)
        for i,p in enumerate(R.sample(range(169),26)):
            f.ball((p%13-6)*.024,(p//13-6)*.024,.0275,.011,'332924' if i%2 else 'f8eacd',1,.52,n=8)
    elif k in ('teacup','tea_lid','teapot','ink','tea_tie'):
        if k in ('teapot','ink'):
            for i in range(7):
                f.ball(-.14+.019*i,R.uniform(-.015,.015),.002,R.uniform(.004,.011),'413843',1,.17)
        if k=='teacup':
            f.b(0,0,.002,.09,.073,.003,'e8d7b7',rot=.13)
            vessel(f,.015,.006,'7ba9a6',.043)
            return
        q=f.sub(.05,0,0)
        q.ball(0,0,.058,.072,'719598',1,.82,n=11)
        q.rod((-.051,0,.06),(-.112,0,.105),.021,'719598',.011,n=8)
        q.ball(0,0,.105,.043,'bd6038' if k=='tea_lid' else '719598',1,.33,n=10)
        q.ball(0,0,.126,.012,GOLD)
        ring(q,.067,0,.066,.038,'587175',True,.007)
        if k=='tea_tie':q.rod((0,0,.125),(.08,0,.103),.0026,'976546')
    elif k in ('pin_cork','pin_persimmon','pin_wool'):
        f.ball(0,0,.036,.054,{'pin_cork':'b08e57','pin_persimmon':'db6d29','pin_wool':'9782bf'}[k],1,.75,n=11)
        if k=='pin_persimmon':
            for i in range(5):f.sub(0,0,0,i*tau/5).ball(.018,0,.073,.019,'6d853d',.4,.2)
        for i in range(13):
            x,y=R.uniform(-.042,.042),R.uniform(-.042,.042)
            tip=(x,y,R.uniform(.09,.118))
            f.rod((x*.6,y*.6,.044),tip,.0011,'cec6ac',n=4)
            f.ball(*tip,.004,CLOTH[i%8])
    elif k in ('cups','loose_change','candies','ash','cookies','threadbox','screws','candy'):
        if k=='cups':
            for i in range(3):vessel(f,(i-1)*.098,i%2*.016,CLOTH[i],.042,i!=1)
            return
        if k in ('ash','cookies','threadbox','screws'):
            f.b(0,0,.006,.145,.093,.012,'78716b' if k!='screws' else '78445c')
            for i in range(15):
                x,y=R.uniform(-.062,.062),R.uniform(-.04,.04)
                if k=='threadbox':ring(f,x*.85,y*.6,.009+i*.001,.02,CLOTH[i%8],wire=.0015,ratio=.29)
                elif k=='cookies':f.ball(x,y,.015,.009,GOLD)
                else:f.rod((x,y,.015),(x+.007,y+.006,.015),.002,INK if k=='ash' else 'a8a297',n=5)
            return
        vessel(f,0,0,'739499',.075)
        for i in range(18):
            x,y=R.uniform(-.039,.039),R.uniform(-.039,.039)
            f.ball(x,y,.073+.005*(i%3),.012,GOLD if k=='loose_change' else CLOTH[i%8],1,.13 if k=='loose_change' else .84)
    elif k in ('wax','sand','purple','bowl','indent','clay','scrape'):
        if k in ('purple','clay'):ring(f,0,0,.002,.076,'986380' if k=='purple' else 'ab7656',wire=.002)
        elif k=='bowl':vessel(f,0,0,'ac7f56',.071)
        elif k=='scrape':f.b(0,0,.001,.22,.006,.002,'96794d')
        else:
            for i in range(22):
                x,y=R.uniform(-.065,.065),R.uniform(-.03,.03)
                r=R.uniform(.006,.019)
                f.ball(x,y,.001+.026*(1-abs(x/.065))*(k=='wax'),r,{'wax':'ecdaae','sand':'d7b275','indent':'754c36'}[k],1,.81 if k=='wax' else .13)
    elif k=='chisel':
        f.ball(0,0,.03,.12,'999987',.65,.35,n=9)
        for j in range(13):
            x=(j-6)*.012
            f.b(x,0,.071-abs(x)*.14,.003,.036,.002,'6d685e')
    else:raise KeyError(k)


def ledge(f,k,R):
    if k=='nuzzle':
        f.ball(.13,0,.003,.147,'e9c796',.47,.032,n=16)
        return
    if k in ('honey','hooves'):
        for j in range(6):
            x=(j-2.5)*.089
            if k=='hooves':
                f.ball(x,0,.023,.036,('af7b46','ba9156','966e50')[j//2],1.61,.69)
                ring(f,x,.023,.045,.026,'daba7a',wire=.006)
            else:
                vessel(f,x,0,('f6cb54','edb445','e5a239','d48930','c46b24','965320')[j],.039)
                f.rod((x,0,.037),(x,0,.051),.036,'bcbe90',n=9)
        return
    if k=='elbows':
        for x in (-.203,.203):
            f.ball(x,0,0,.064,'937149',.63,.041,n=12)
            f.ball(x,.002,.001,.058,'b79566',.61,.04,n=12)
        return
    if k=='salt_leaf':
        for i in range(8):
            q=f.sub((i-3.5)*.073,0,0,.16)
            q.ball(0,0,.003,.027,'8f9856' if i%2 else '8d8749',1.78,.14,n=10)
            q.rod((0,-.054,.006),(0,.032,.007),.0014,'bdab72')
        return
    if k in ('ends','fry'):
        vessel(f,0,0,'669093',.079)
        for i in range(7):
            x,y=R.uniform(-.035,.035),R.uniform(-.03,.03)
            if k=='ends':ring(f,x,y,.076+i*.001,.019,CLOTH[i],wire=.0017,ratio=.42)
            else:
                f.ball(x,y,.075,.004,INK)
                f.rod((x,y,.075),(x+.011,y+.003,.075),.002,INK,.0004,n=4)
        return
    if k=='tape':
        for j in range(5):
            x=.071*cos(j*tau/5)
            y=.071*sin(j*tau/5)
            f.rod((0,.004,.223),(x,.004,.223+y),.006,'f0daad',.003,n=4)
        return
    if k in ('glass','sun','patch','feather','strip','samples','seed','orange','lamp'):
        if k=='lamp':
            vessel(f,0,0,'b86a3c',.061)
            f.ball(0,0,.107,.038,'fce698',1,1.56)
        elif k=='patch':leaf(f,0,.006,.138,.095,'c6522b')
        elif k=='feather':feather(f,True)
        elif k=='strip':f.b(-.17,0,.18,.104,.012,.28,'9486ad')
        elif k in ('orange','seed'):
            f.rod((-.26,0,.207),(.26,0,.207),.003,INK)
            for j in range(5):
                x=(j-2)*.1
                if k=='orange':f.rod((x,0,.175),(x,.01,.175),.043,'d98c27',n=12)
                else:f.b(x,0,.178,.069,.024,.084,'c7a269')
        else:
            for i in range(5):
                c='786355' if k=='sun' else CLOTH[i]
                f.b((i-2)*.057,0,.166,.003 if k=='sun' else .045,.004,.11+.031*i,c)
        return
    n=3 if k in ('rocks','kettles') else 5
    for i in range(n):
        x=(i-(n-1)*.5)*.111
        if k in ('stones','rocks','shells'):
            if k=='shells' and i==4:continue
            f.ball(x,0,.018,.026+i*.005,('aba397','debd90','878782','b59174','788483')[i],.89,.68,n=9)
        elif k=='bread':
            if i>0:break
            f.ball(0,0,.043,.147,'d9903b',.42,.38,n=12)
            for j in range(4):f.b((j-1.5)*.046,0,.098-abs(j-1.5)*.008,.009,.049,.005,'c3792e',rot=-.29)
        elif k=='spools':
            f.rod((x,0,0),(x,0,.059+.021*i),.032,CLOTH[i])
        elif k=='kettles':
            vessel(f,x,0,'8ca2a2',.062)
            f.rod((x-.03,0,.023),(x-.075,0,.065),.016,'8ca2a2',.009)
        elif k=='bottles':
            vessel(f,x,0,('749cba','678698','9aafad','7caaaf','6a8c99')[i],.039)
            f.rod((x,0,.034),(x,0,.082+i*.009),.013,'719998')
        else:
            vessel(f,x,0,CLOTH[i],.047)
            if k in ('flowers','beans'):
                for j in range(3):
                    top=(x+R.uniform(-.04,.04),R.uniform(-.03,.03),R.uniform(.10,.21))
                    f.rod((x,0,.038),top,.003,'639155')
                    f.ball(top[0]+.011,top[1],top[2]-.019,.018,'91ad5f',.52,.39)
                    if k=='flowers':
                        for a in range(5):
                            f.ball(top[0]+.011*cos(a*tau/5),top[1]+.011*sin(a*tau/5),top[2],.01,'fff2cc' if i%2 else 'dd866f')
                        f.ball(*top,.009,'e7a63e')


def leaf(f,x,y,z,r,c):
    f.rod((x,y,z-.32*r),(x,y,z+.66*r),.003,'9b6840',n=4)
    for j in range(5):
        a=(j-2)*.68
        end=(x+r*sin(a),y,z+r*cos(a))
        mid=(x+.5*r*sin(a),y+.008,z+.5*r*cos(a))
        for sign in (-1,1):
            side=(mid[0]+.17*sign*r*cos(a),y,mid[2]-.17*sign*r*sin(a))
            f.q((x,y,z),side,end,mid,shade(c,.91 if sign<0 else 1.))


def feather(f,vertical):
    def p(x,d):
        return (x+.47*d,0,d) if vertical else (x,d,.004)
    f.rod(p(0,0),p(0,.221),.003,'ba9862',n=5)
    for j in range(13):
        d=.037+.012*j
        for side in (-1,1):
            f.tri(p(0,d),p(side*.029*sin((j+1)*.22),d+.033),p(0,d+.019),'faf2d9')


def wall(f,k,R):
    if k=='short_ladder':
        for x in (-.208,.208):
            f.rod((x,.137,0),(x,.024,1.96),.024,'986b48',n=7)
            f.rod((x,.137,0),(x,.134,.063),.027,'7e5436',n=7)
        for j in range(7):
            h=.18+.261*j
            y=.137-.113*h/1.96
            f.rod((-.207,y,h),(.207,y,h),.018,'b68853',n=7)
        return
    if k=='shears':
        f.rod((0,0,0),(0,.056,.007),.006,INK)
        for j in (-1,1):
            ring(f,.021*j,.028,-.021,.021,GOLD,True)
            f.rod((.021*j,.028,-.038),(-.018*j,.028,-.126),.005,'6a6159')
        return
    if k in ('tags_deer','flutes','scarves','fails'):
        f.b(0,.015,0,.705,.03,.043,'926147')
        for j in range(7):
            x=(j-3)*.099
            f.rod((x,.025,0),(x,.067,.012),.007,'865636')
            if k=='flutes':
                if j==3:continue
                height=.57-.054*j
                f.rod((x,.041,.084-height),(x,.041,.084),.016,'c69256',n=8)
                for i in range(4):f.ball(x,.057,.021-.041*i,.004,INK)
                ring(f,x,.041,.046,.017,INK,wire=.002)
            elif k=='scarves':
                h=.17+.057*(j%3)
                f.b(x,.046,-h/2,.064,.019,h,CLOTH[j])
                for i in range(-3,4):f.b(x+.009*i,.046,-h-.013,.005,.005,.028,CLOTH[j])
            elif k=='fails':
                f.b(x,.046,-.069,.089,.002,.157,'efdaba')
                f.ball(x+.012,.048,-.073,.022,INK,.082,1.16)
            else:
                ring(f,x,.043,-.023,.023,'9d7155',True)
                f.b(x,.04,-.119,.075,.021,.154,'9b734c' if j%3 else 'b79060')
                for i in (-1,1):f.ball(x+.012*i,.052,-.116,.009,'633d32',.27,1.76)
        return
    if k=='mold_deer':
        f.b(0,.022,0,.423,.045,.401,'8b6247')
        f.ball(-.026,.046,0,.112,'624537',.074,.58,n=16)
        f.rod((.036,.046,.011),(.091,.046,.104),.033,'624537',.024)
        f.ball(.111,.046,.09,.047,'624537',.19,.67)
        for x in (-.104,-.068,.046):
            f.rod((x,.047,-.018),(x+.009,.047,-.143),.014,'624537',.009)
        for j in (-1,1):f.rod((.101,.046,.104),(.098+j*.034,.046,.169),.008,'624537',.003)
        return
    if k in ('hand','trials'):
        for j in range(1 if k=='hand' else 3):
            x=0 if k=='hand' else .19*(j-1)
            z=1.66 if k=='hand' else sin(j)*.096
            c='f6ecce' if k=='hand' else CLOTH[j]
            f.ball(x,.002,z,.039,c,.056,1.1)
            for i in range(5):f.ball(x+(i-2)*.016,.002,z+.06+.018*sin(i*.9),.007,c,.26,3.62)
        return
    if k=='drill':
        for i in range(8):f.ball(0,0,1.15+i*.051,.007,INK,.37,1)
        return
    if k=='pot_shadow':
        f.ball(0,0,0,.182,'967353',.017,1,n=18)
        f.b(0,.002,.236,.048,.003,.169,'967353')
        return
    if k=='flecks':
        for _ in range(34):f.ball(R.uniform(-.27,.27),0,R.uniform(-.19,.19),R.uniform(.004,.015),'a74b31',.19,1.22)
        return
    if k=='nick':
        f.rod((-.13,.002,-.07),(.13,.002,.07),.004,'936751',.002,n=4)
        return
    c='7b5741'
    if k=='growth':
        for i,h in enumerate((.76,.85,.92,1.01,1.14,1.23,1.26,1.31,1.47,1.77)):
            f.b(.005,0,h,.062 if i%3 else .084,.003,.005,INK)
    elif k in ('swatch','echo','chart','dots','calendar','rainbow'):
        if k in ('dots','calendar','chart'):f.b(0,.004,0,.64,.01,.39,'ddc798')
        if k=='dots':
            for _ in range(43):f.ball(R.uniform(-.28,.28),.012,R.uniform(-.16,.16),.007,'90673d',.2,1)
        if k=='swatch':
            for i,col in enumerate(('ceab80','84a698','cf8550')):
                for j in range(9):
                    f.b(.158*(i-1)+(j-4)*.017,0,.007*sin(j+i*4),.017,.004,.201+.022*cos(i+j*2),col)
        if k=='calendar':
            for j in range(4):
                for i in range(7):
                    f.b((i-3)*.068,.011,(j-1.5)*.081,.059,.002,.068,'f2dfbc')
                    if (j*7+i)%6==1:ring(f,(i-3)*.068,.014,(j-1.5)*.081,.028,'738d98',True,.003)
        if k in ('echo','chart','rainbow'):
            for j in range(14):
                h=.13*sin(j*.73)
                f.b(.04*(j-7),.012,h/2,.008,.006,.165+h,'76533e')
    elif k=='pin':
        f.rod((0,0,0),(0,.041,.012),.007,INK)
        f.rod((0,.04,.012),(0,.045,.014),.016,'8a7359')
    elif k=='leaves':
        for j,col in enumerate(('507945','79a742','c6b944','d88c30','b84830','882f25')):
            x=(j-2.5)*.131
            leaf(f,x,.008,0,.069,col)
            f.ball(x,.012,.01,.006,GOLD)
    elif k in ('prints','mud','wheel'):
        for j in range(5):
            x=(j-2)*.135
            z=(j-2)*.12 if k=='prints' else .065*sin(j*13)
            if k=='wheel':ring(f,x,.004,z,.219,'886c55',True,.009)
            else:
                f.ball(x,.003,z,.04,'996445',.07,1.15)
                for i in range(5):
                    f.ball(x+(i-2)*.019,.004,z+.06+.019*sin(i*.9),.009,'996445',.2,2.7)
    elif k in ('keys','float_keys','pair','hooks','bands','door_rings','belts','cups','nails','gloves','aprons','towels','coats','tags','tie'):
        n=dict(keys=5,pair=2,hooks=8,bands=12,cups=6,aprons=3,coats=2,towels=8).get(k,6)
        width=.97 if k in ('aprons','coats','towels') else .65
        if k in ('keys','float_keys'):f.b(0,.017,0,.73,.035,.088,'815639')
        if k in ('gloves','tie'):f.rod((-width/2,.021,0),(width/2,.021,0),.005,c)
        for i in range(n):
            x=(i-(n-1)*.5)*(width/n)
            h=x*.43 if k in ('hooks','towels') else 0
            f.rod((x,0,h),(x,.059,h+.019),.008,'795b39')
            col=CLOTH[i%8]
            if k in ('keys','float_keys','pair'):
                f.rod((x,.036,h),(x,.036,-.05),.008,col)
                if k=='float_keys':f.ball(x,.036,-.035,.028,col)
                ring(f,x,.036,-.066,.021,GOLD,True,.005)
                f.b(x,.036,-.115,.011,.012,.065,GOLD)
                f.b(x+.009,.036,-.143,.023,.011,.013,GOLD)
            if k in ('bands','door_rings'):ring(f,x,.035,-.022,.022 if k=='bands' else .039,GOLD,True,.004)
            if k=='belts':
                f.b(x,.035,-.26,.042,.019,.53,c)
                ring(f,x,.035,-.535,.012+i*.004,GOLD,True,.004)
            if k in ('towels','coats','aprons','gloves','tags','tie'):
                z=.23 if k=='tags' else .15 if k=='gloves' else .57
                if k=='aprons' and i==2:z=.38
                w=.87*width/n
                f.q((x-.21*w,.028,h),(x+.21*w,.028,h),(x+w*.5,.07,h-z),(x-w*.5,.07,h-z),col)
                for j in (-1,1):f.rod((x+j*.21*w,.028,h),(x+j*.5*w,.07,h-z),.007,shade(col,.75),n=4)
                if k=='aprons':f.b(x,.064,-z*.67,w*.61,.016,z*.24,shade(col,1.24))
                if k=='gloves':f.ball(x+.041,.048,-.098,.023,col,.7,1.47)
            if k=='cups' and i<5:
                ring(f,x,.035,-.02,.02,c,True,.005)
                f.rod((x,.041,-.133),(x,.041,-.038),.032,col,.044)
    elif k in ('pot','clock','dial','basket','hat'):
        if k=='hat':
            f.ball(0,.031,0,.24,'c18c51',.07,1)
            f.ball(0,.041,0,.15,'bb8344',.84,1)
        else:
            f.rod((0,0,0),(0,.065,0),.172,INK,n=22)
            if k=='pot':
                f.b(0,.041,.261,.047,.042,.23,c)
                f.b(.043,.067,-.036,.074,.009,.043,'957561')
            else:
                f.rod((0,.066,0),(0,.077,0),.148,'f0dec1',n=22)
                for j in range(12):
                    f.ball(.123*sin(j*pi/6),.08,.123*cos(j*pi/6),.006,INK)
                f.rod((0,.083,0),(.079,.083,.052),.008,INK)
                f.rod((0,.083,0),(-.045,.083,.11),.006,INK)
    elif k in ('bell','gong','chime','wind'):
        f.rod((0,0,0),(0,.094,0),.011,c)
        f.rod((0,.094,0),(0,.094,-.063),.004,c)
        f.rod((0,.094,-.131),(0,.094,-.055),.062,GOLD,.025,n=12)
        if k in ('wind','chime'):
            for i in range(3):f.rod(((i-1)*.025,.094,-.137),((i-1)*.025,.094,-.25+.024*i),.006,GOLD)
        else:f.ball(0,.094,-.143,.015,INK)
    elif k=='rope':
        f.rod((-.26,.012,.027),(0,.023,-.047),.014,c)
        f.rod((.26,.012,.027),(0,.023,-.047),.014,c)
    else:raise KeyError(k)


def floor(f,k,R):
    if k in ('rye','biscuit'):
        for j in range(32):
            f.ball(R.uniform(-.19,.19),R.uniform(-.14,.14),.003,.005 if k=='rye' else .008,'d9ae56' if j%3 else 'ba7d39',1.62,.69)
        return
    if k=='testgrass':
        for i in range(3):
            y=.066 if i==1 else -.036
            x=(i-1)*.126
            vessel(f,x,y,'ab6945',.068)
            for j in range(21):
                dx,dy=R.uniform(-.04,.04),R.uniform(-.04,.04)
                f.rod((x+dx,y+dy,.06),(x+dx*1.52,y+dy*1.56,.073+R.uniform(.021,.061)*(i+1)),.006,'809e51' if j%3 else 'abc458',.0004,n=3)
        return
    if k in ('darned','strawpair','clogs'):
        for j in range(8 if k=='clogs' else 1):
            q=f.sub((j%4-1.5)*.176 if k=='clogs' else 0,(j//4-.5)*.19 if k=='clogs' else 0,0)
            for side in (-1,1):
                x=side*.039
                c='bd9752' if k=='strawpair' else '935f3b' if j!=7 or side<0 else 'c39b7b'
                q.ball(x,0,.017,.037,c,2.34,.44,n=10)
                for i in (-1,1):q.rod((x+.031*i,0,.025),(x,-.045,.056),.006,'624532')
                if k=='darned':
                    for i in range(4):q.b(x+.015*i-.022,.035,.031,.009,.021,.005,'ceaa77')
        return
    if k in ('gloss','notch'):
        f.ball(0,0,0,.174,'e5c9a1' if k=='gloss' else 'af8d67',.71,.019,n=16)
        return
    if k=='ribbon':
        for i in range(11):
            f.b((i-5)*.034,.028*sin(i*.75),.003,.042,.028,.005,'ae5d4e',rot=.47*cos(i*.75))
        return
    if k=='anchor':
        ring(f,0,0,.007,.061,'6e635d',wire=.008)
        f.b(.041,0,.007,.07,.042,.011,'786252')
        return
    if k=='copperrow':
        for i in range(7):f.ball((i-3)*.061,0,0,.009,'b97242',1,.5)
        return
    if k in ('boots','shoes','moss','slippers','rainboots','three','tall'):
        count={'slippers':2,'three':3}.get(k,1)
        for j in range(count):
            for side in (-1,1):
                x=(j-(count-1)*.5)*.251+side*.057
                c='724632' if k!='slippers' else CLOTH[5+j]
                f.ball(x,0,.024,.045,'6b874a' if k=='moss' else '543e36',2.73,.51,n=10)
                f.ball(x,-.033,.052,.047,c,1.76,.56,n=10)
                if k in ('boots','rainboots','tall'):
                    h=.21 if k=='boots' else .32
                    f.rod((x,.04,.034),(x,.04,h),.042,c,.055,n=10)
                    f.rod((x,.04,h),(x,.04,h+.003),.041,INK,n=10)
                    if k=='rainboots' and side==1:ring(f,x,.04,.16,.051,'d6ceb9')
    elif k in ('prints','blue','multi','paws','worn'):
        for i in range(6 if k in ('blue','multi','paws') else 2):
            x=.079*(-1)**i
            y=i*.173
            col={'blue':'587e95','multi':CLOTH[i],'paws':'997044','worn':'937551','prints':'f5dfc2'}[k]
            if k=='paws':
                f.ball(x,y,0,.029,col,1,.08)
                for j in range(3):f.ball(x+(j-1)*.018,y-.036,.002,.007,col,1,.24)
            else:
                f.ball(x,y,0,.042,col,1.51,.05)
                f.ball(x,y+.096,0,.033,col,1.11,.06)
    elif k in ('water','chalk','wheels','leaks','rings','mirror'):
        for j in range(dict(leaks=3,rings=6,wheels=4,chalk=2).get(k,1)):
            c='4e4640' if k=='leaks' else 'efdebb' if k in ('chalk','mirror') else '796452'
            ring(f,0 if k in ('water','mirror') else (j-1)*.196,.083*sin(j*13),0,.17 if k!='rings' else .074,c,wire=.004,ratio=.82)
    elif k=='feather':feather(f,False)
    elif k in ('poles','brooms','canes'):
        for i in range(2 if k=='canes' else 5):
            x=.068*i-.106
            h=1.04-.08*i if k=='canes' else 1.5-.135*i
            f.rod((x,.081,.004),(x,-.023,h),.017,'b68a4b',n=8)
            if k=='brooms':f.rod((x,.081,.004),(x,.071,.24),.048,'c49a4b',.017)
            if k=='canes':f.rod((x-.039,-.023,h),(x+.035,-.023,h),.021,'684336')
    elif k in ('bluepaint','sand','paper','copper','shavings','spots','straw','fibres','fine','star','chips','mud'):
        for j in range(32):
            x,y=R.uniform(-.193,.193),R.uniform(-.16,.16)
            if k=='bluepaint':f.ball(x,y,0,R.uniform(.008,.034),'486d91' if j%4 else CLOTH[j%7],.82,.14)
            elif k in ('straw','shavings','chips','fibres'):
                if k=='chips':x,y=.205*sin(j*.4),.205*cos(j*.4)
                f.b(x,y,.003,.046,.006,.005,CLOTH[j%8] if k=='fibres' else 'cea664',rot=j*1.67)
            elif k=='paper':f.b(x,y,.001+j*.0003,.043,.027,.002,'f0dfb8',rot=j*1.29)
            else:
                c=dict(sand='d4ae6d',copper='bd7039',spots='594936',fine='efd4a1',star='ffd879',mud='95634c')[k]
                f.ball(x,y,0,.014,c,.8,.21 if k!='sand' else .61,n=5)
    elif k in ('line','chalkline','black','rails'):
        for i in range(2 if k=='rails' else 1):
            f.b(0,i*.133,.001,.91,.014,.002,'e0d3be' if k=='chalkline' else '543e32')
    elif k in ('bucket','leaves','rivet','cloth','basin','bundle','beans','pack','stool','board'):
        if k=='pack':
            f.ball(0,0,.131,.15,'8f6745',.68,1.15)
            f.b(0,-.1,.124,.186,.055,.103,'776148')
            f.b(0,-.134,.164,.038,.014,.031,GOLD)
        elif k=='beans':vessel(f,0,0,'6e613d',.095,True)
        elif k=='board':
            f.b(0,.04,.82,.56,.074,1.64,'8c643d')
            for i in range(5):f.b(.103*(i-2),.081,.812,.098,.013,1.47,'976e42')
        elif k=='stool':f.b(0,0,.097,.38,.28,.194,'9e7546')
        else:
            c='948b79' if k=='rivet' else '977145'
            vessel(f,0,0,c,.145)
            if k=='basin':return
            for i in range(16):
                x,y=R.uniform(-.09,.09),R.uniform(-.08,.08)
                if k in ('leaves','cloth','rivet'):
                    f.ball(x,y,.14+.002*i,.019 if k=='rivet' else .036,{'leaves':'799956','cloth':CLOTH[i%8],'rivet':'656266'}[k],.64,.47)
                else:f.rod((x,y,.129),(x+i*.002,y,.152+R.random()*.15),.008,'ceab75',n=5)
    elif k in ('dark','puddle','wet','clothline'):
        if k=='dark':f.b(0,0,0,.27,.27,.002,'ae895c')
        elif k=='clothline':f.b(0,0,0,.45,.18,.008,'78848a')
        else:
            for i in range(5):f.ball(.072*sin(3*i),.042*cos(i),0,.084,'839290',1.2,.021)
    else:raise KeyError(k)


def extras(f,k,R):
    if k=='wheel_wear':
        for i in range(22):
            a=i*tau/22
            f.ball(.212*cos(a),.222*sin(a),.001,.042+R.uniform(-.015,.016),'998977',1.16,.035)
    elif k in ('apples','pine'):
        for i in range(4):
            x=(i-1.5)*.115
            if k=='apples':
                r=.046-.005*i
                f.ball(x,0,r,r,('b5482d','d85c34','ce712f','e59243')[i],.97,1.)
                f.rod((x,0,r*1.81),(x+.01,0,r*2.31),.003,INK)
                f.ball(x-.009,0,r*2.04,.016,'768544',.48,.31)
            else:
                for l in range(4):
                    for j in range(5):
                        a=(j+l*.5)*tau/5
                        d=.018-l*.003
                        f.ball(x+cos(a)*d,sin(a)*d,.014+l*.019,.014,shade('944e2f',.95+.118*l),1,1.18,n=4)
    elif k=='flag':
        f.rod((0,0,0),(0,0,.049),.059,'886044',.022)
        f.rod((0,0,.03),(0,0,.38),.007,'af8544')
        for i in range(9):
            f.b(.01+i*.02,0,.29-.003*i+.012*sin(i*.73),.021,.007,.11,'dc7d45')
    elif k=='egg':
        vessel(f,0,0,'f2e4cc',.057)
        for i in range(10):
            p=(R.uniform(-.08,.08),R.uniform(-.045,.045),R.uniform(.138,.264))
            f.rod((0,0,.045),p,.006,('7ab248','93c15a','628b53')[i%3],.002)
    elif k in ('pens','screw'):
        f.rod((0,0,0),(0,0,.023),.047,'bdd1ca',.072,n=16)
        ring(f,0,0,.023,.072,'557689',wire=.004)
        for i in range(5 if k=='pens' else 1):
            x=(i-2)*.016 if k=='pens' else 0
            f.rod((x,-.02,.028),(x+.012,.03,.028),.006,'917148' if k=='pens' else '65554f',.001)
            if k=='screw':f.rod((0,-.022,.028),(0,-.014,.028),.013,'897252')
    elif k in ('inkletter','tickets','oldmap'):
        for i in range(9 if k=='tickets' else 1):
            f.b(0,0,.002+.003*i,.094 if k=='tickets' else .196,.17,.003,'ecd8ad',rot=.027*i)
        if k=='inkletter':
            f.rod((.013,0,0),(.013,0,.046),.029,'3f555c')
            ring(f,.013,0,.052,.027,'b5834d')
        elif k=='oldmap':
            for j in range(7):
                f.rod((-.078+j*.021,.04*sin(j),.004),(-.057+j*.021,.04*sin(j+1),.004),.003,'62868a')
    elif k=='cupstain':
        for x,y,r in ((0,.031,.049),(-.024,0,.053),(.042,-.039,.043)):
            ring(f,x,y,.002,r,'925731',wire=.002)
    elif k=='wool':
        for i in range(3):
            x=.083*(i-1)
            f.rod((x,0,0),(x,0,.14),.016,'b28549')
            for z in (.009,.123):f.rod((x,0,z-.006),(x,0,z+.006),.041,'c2a16e')
            for j in range(12):ring(f,x,0,.019+.008*j,.032,CLOTH[(i+2)%8],wire=.005)
    elif k=='bucket':
        f.rod((0,0,0),(0,0,.294),.119,'af7950',.149,n=14)
        for z in (.049,.246):ring(f,0,0,z,.119+z*.11,'725b40',wire=.009)
        f.rod((0,0,.293),(0,0,.297),.135,'678685',n=14)
        for i in range(10):
            a,b=i*pi/10,(i+1)*pi/10
            f.rod((.15*cos(a),0,.26+.18*sin(a)),(.15*cos(b),0,.26+.18*sin(b)),.008,'ab884e')
    elif k=='bookbin':
        extras(f,'box',R)
        for j in range(9):
            f.b(.032*(j-4),0,.256,.029,.16,.076+R.uniform(0,.07),CLOTH[j%8])
    elif k in ('oilmark','daubs','pressed'):
        if k=='pressed':ring(f,0,0,0,.175,'b4835b',wire=.012)
        else:
            for i in range(7 if k=='oilmark' else 3):
                f.ball(.11*sin(i*3.7),.063*cos(i)+(.048*i if k=='oilmark' else 0),.001,.051,'694731',1.6,.036)
    elif k in ('route','wornboard'):
        f.b(0,.015,0,.63,.026,.34 if k=='route' else .16,'d9bd83' if k=='route' else '9d6745')
        for x in (-.28,.28):f.ball(x,.03,0,.014,'664524')
        if k=='route':
            for i in range(7):
                f.rod((-.24+i*.071,.031,.081*sin(i)),(-.169+i*.071,.031,.081*sin(i+1)),.005,'668884')
                f.ball(-.24+i*.071,.036,.081*sin(i),.011,'b1543f')
            ring(f,.193,.031,-.048,.068,'805d37',True)
    elif k in ('wheels','wheelsling'):
        for i in range(3 if k=='wheels' else 1):
            x=(i-1)*.24 if k=='wheels' else 0
            r=.124-.024*i
            ring(f,x,.028,0,r,'715336',True,.011)
            for j in range(6):
                f.rod((x,.028,0),(x+r*sin(j*pi/3),.028,r*cos(j*pi/3)),.007,'ac7c45')
            f.rod((x,0,0),(x,.045,0),.026,'986442')
        if k=='wheelsling':
            for j in range(6):f.b(.024*(j-2.5),.048,-.242+.012*cos(j),.026,.012,.29,'759997')
    elif k=='powder':
        for i in range(5):
            x,z=.128*(i-2),.073*sin(i*4)
            r=.023+.0045*i
            f.ball(x,.002,z,r,'e7dbc1',.09,1.13)
            for j in range(-2,3):
                f.ball(x+r*j*.475,.002,z+r*(1.6-j*j*.16),r*.205,'e8d8bc',.39,2.21)
    elif k=='brasslamp':
        f.rod((0,0,.12),(0,.11,.12),.015,INK)
        f.rod((0,.11,-.093),(0,.11,.076),.065,'ffd180',.045)
        for z in (-.121,.066):
            f.rod((0,.11,z),(0,.11,z+.047),.083,GOLD,.049)
    elif k in ('molds','pins','knots','linen','uniform','cloak','blocks','fork'):
        if k=='fork':
            for s in (-1,1):f.rod((s*.048,.01,.16),(s*.048,.01,-.08),.012,GOLD)
            f.rod((-.048,.01,-.08),(.048,.01,-.08),.012,GOLD)
            f.rod((0,.01,-.08),(0,.01,-.27),.017,GOLD)
            return
        f.rod((-.43,.016,.16),(.43,.016,.16),.016,'936940')
        for x in (-.4,.4):f.rod((x,.001,.16),(x,.043,.16),.009,GOLD)
        if k in ('uniform','cloak'):
            f.rod((0,0,.16),(0,.05,.16),.009,GOLD)
            f.b(0,.027,-.153,.268,.04,.63,'3b6a73')
            for s in (-1,1):
                f.rod((s*.116,.027,.112),(s*.208,.04,-.284),.069,'49677d',.044)
                f.b(s*.067,.051,-.172,.09,.013,.089,'58778d')
            for j in range(5):f.ball(0,.049,.069-j*.064,.009,GOLD)
        if k in ('pins','knots','linen'):
            for j in range(12):
                if j in (3,8) and k!='knots':continue
                x=(j-5.5)*.069
                if k=='knots':
                    ring(f,x,.025,.139,.026,'9c784c',True,.005,.8+j*.047)
                else:
                    f.b(x,.019,.141,.022,.022,.078,'c69253')
                    if k=='linen':f.b(x,.022,.016,.067,.004,.211,CLOTH[j%8])
        if k in ('molds','blocks'):
            for j in range(8):
                x=(j%4-1.5)*.194
                z=-.22*(j//4)
                f.b(x,.018,z,.165,.04,.187,'79614c' if k=='molds' else '5d915f')
                f.rod((x,0,.095+z),(x,.064,.097+z),.007,GOLD)
                if k=='molds':leaf(f,x,.041,z,.068,'bf8951')
    elif k=='smoke':
        for j in range(60):
            x=R.uniform(-.22,.22)
            f.ball(x,0,R.uniform(-.19,.21),.064,'745e4e' if j%2 else '634f41',.06,1.6)
    elif k in ('turned','drum','coil','glass_jar','shards','rods','cans','radio','gear','covered','ear','sugar','scales','sweets','jars','paste'):
        if k=='radio':
            f.b(0,0,.055,.193,.109,.109,'895d46')
            f.b(0,0,.114,.184,.099,.014,'617354')
            for j in range(7):f.b(.023*(j-3),0,.129,.013,.074,.024,'bd9264')
            for i in (-1,1):f.rod((i*.041,.051,.053),(i*.041,.071,.053),.017,'4a3d33')
        elif k in ('gear','shards'):
            f.b(0,0,.003,.19,.17,.006,'734b57' if k!='shards' else 'bfb0a2')
            for i in range(4):ring(f,(i%2-.5)*.085,(i//2-.5)*.074,.011,.028,GOLD if k!='shards' else INK,wire=.005)
        elif k=='rods':
            vessel(f,0,0,'b6743f',.074,True)
            for i in range(7):
                f.rod(((i-3)*.014,0,.05),((i-3)*.038,0,.23+i*.04),.009,'c5ac62')
        elif k=='glass_jar':
            vessel(f,0,0,'b8a789',.077)
            for i in range(10):ring(f,0,0,.074+i*.006,.052,CLOTH[i%8],wire=.005)
        elif k=='coil':
            f.ball(0,0,.08,.086,'b27485')
            for i in range(6):ring(f,0,.009*(i-2),.08,.086,CLOTH[i],True,.003)
        elif k=='covered':
            vessel(f,0,0,'8d9b8e',.087)
            f.rod((0,0,.08),(0,0,.087),.093,'f4dfcd',n=14)
        elif k=='cans':
            for i in range(3):
                for j in range(3-i):
                    x=(j-.5*(2-i))*.078
                    f.rod((x,0,i*.068),(x,0,(i+1)*.068),.038,'aba797',n=12)
                    ring(f,x,0,(i+1)*.068,.037,'dfd2ab',wire=.002)
        elif k=='jars':
            for j in range(3):
                x=(j-1)*.081
                h=.084+j*.028
                f.rod((x,0,0),(x,0,h),.038,CLOTH[j+2],n=12)
                f.rod((x,0,h),(x,0,h+.01),.041,'bea26b',n=12)
        elif k=='turned':
            f.rod((0,0,0),(0,0,.063),.089,'d2bf9c',.05,n=14)
        else:
            vessel(f,0,0,'a78855',.08,True)
            if k=='paste':f.rod((0,0,.057),(.11,0,.114),.012,'795336')
            if k=='ear':
                for side in (-1,1):f.ball((side*.022),0,.085,.018,'d8b274',1,1.7)
            if k=='drum':f.rod((.035,0,.069),(-.073,0,.173),.016,'987658',.021)
            if k in ('sugar','sweets','coin','scales'):
                for j in range(12):f.ball(R.uniform(-.04,.04),R.uniform(-.04,.04),.078+j*.0013,.012,'9c9075' if k=='scales' else CLOTH[j%8])
    elif k in ('mitts','pegs','mugs','plates'):
        for i in range(4):
            u=(i-1.5)*.116
            if k=='mitts':
                f.ball(u,0,.014,.043,CLOTH[i],1.32,.34)
                for j in range(4):f.ball(u+(j-1.5)*.021,.061,.013,.011,CLOTH[i],3,.8)
            elif k=='mugs':vessel(f,u,0,'ad8a61',.048)
            elif k=='pegs':
                f.rod((u,0,.001),(u,0,.092),.043,'dcba83',.025,n=8)
            elif k=='plates':
                f.rod((u,0,.003),(u,0,.01),.049,'bdaea0',n=9)
    elif k in ('stair','folio','cushion','rice','box','steamer','packs','lanterns','talljar'):
        if k=='stair':
            f.ball(0,0,.002,.218,'c29966',.26,.013,n=14)
        elif k=='folio':paper(f,3)
        elif k=='cushion':
            for i in range(8):
                f.ball(.08*sin(i),0,.04+.07*i,.214,CLOTH[i],.86,.21,n=12)
        elif k in ('box','sample','lanterns','packs'):
            f.b(0,0,.125,.335,.255,.25,'9b7149')
            for x in [-.131,.131]:f.b(x,0,.125,.027,.264,.256,'5d5640')
            if k=='lanterns':
                for j in range(8):
                    x,y=(j%4-1.5)*.072,(j//4-.5)*.078
                    f.rod((x,y,.249),(x,y,.318),.018,'536354')
                    f.rod((x,y,.318),(x,y,.364),.023,'71786d',.031)
        elif k=='steamer':
            for i in range(3):
                f.rod((0,0,i*.081),(0,0,(i+1)*.081),.15,'ceb275',n=14)
                ring(f,0,0,(i+1)*.081,.151,'9e743b')
            f.b(0,0,.257,.094,.018,.027,'956b3e')
        elif k=='talljar':
            vessel(f,0,0,'977341',.19)
            ring(f,0,0,.147,.18,'e9dcbc',wire=.009)
        elif k=='rice':
            f.rod((0,0,.004),(0,0,.047),.154,'8e6a4c',.19,n=14)
    elif k=='herbs':
        for i in range(7):
            x=(i-3)*.113
            f.rod((x,0,.004),(x,0,-.095),.006,INK)
            for j in range(6):f.rod((x,0,-.084),(x+.043*cos(j),.045*sin(j),R.uniform(-.35,-.27)),.006,'728453',.016,n=5)
    else:raise KeyError(k)

def draw(key):
    family,k=key.split('/')
    painter=dict(T=tabletop,W=wall,L=ledge,F=floor,A=extras)[family]
    painter(Frame(key=key),k,Random(337))
