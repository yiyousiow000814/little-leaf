"""Woven cane, fruit and shared meals on the tropical island."""
from math import atan2, cos, dist, pi, sin, tau
from collections import Counter
from mesh import Frame, shade
from trades_stock import box, disk, fish, jug, leaf, rim, rod, seat

reed='d3ab6c'
honey='c79a58'
woody='7a5b3c'
pale='e7d3aa'
clay='a8643f'
bark='563d30'
gold='efb645'
lime='92b764'
teal='3e8780'
milk='fff1ce'
coral='d97049'
iron='394544'
jade='528452'
tones=(teal,clay,milk,coral,'708d9f')


def rattan(t,r,h,k,unfinished=False):
    # Broad alternating courses under the standing warp. Loose ends are
    # deliberately left long where the weaver stopped.
    n=16
    def xy(i,u):
        a=i*tau/n
        rad=r*(.671+.34*u+.086*sin(u*pi))
        return rad*cos(a),rad*sin(a),u*h
    disk(t,0,0,0,.716*r,.022,woody,n)
    for j in range(6):
        for i in range(n):
            c=shade((reed if (i+j)%2 else honey),1+.11*cos(k*3+j*4+i*.27))
            t.q(xy(i,j/6),xy(i+1,j/6),xy(i+1,(j+1)/6),xy(i,(j+1)/6),c)
    for i in range(n):
        rod(t,xy(i,0),xy(i,1),.007,shade(honey,.831),4)
        if unfinished:
            x,y,z=xy(i,1)
            rod(t,(x,y,z),(x*1.18,y*1.18,h+.247+.079*cos(i*1.727)),.009,reed,4)
    if not unfinished:
        rim(t,0,0,h,r*1.018,woody,.014,16)
        if k%2:rim(t,0,0,h,r*.991,reed,.014,12,True,pi)


def bunch(t,seed):
    for i in range(6):
        q=t.sub(-.094+.039*i,0,0,.073*i+.04*sin(seed))
        def at(j):
            a=j*.478-1.173
            return .027*cos(i),.173*sin(a),.246-.173*cos(a)+.022*sin(3.44*i)
        for j in range(5):
            q.rod(at(j),at(j+1),(.018,.025,.032,.033,.025)[j],shade(gold,.92+.147*sin(i)),(.025,.032,.033,.025,.012)[j],6)
        rod(q,at(5),(.021*cos(i),.168,.229),.009,woody,5)


def coconut(t,c=lime,cut=False):
    t.ball(0,0,.149,.144,c,.974,1.096,9)
    if cut:
        disk(t,0,0,.258,.113,.05,milk,12)
        disk(t,0,0,.308,.058,.006,'975d38',12)
        rod(t,(0,0,.304),(.09,.036,.503),.011,pale)
    else:
        for i in range(3):
            a=i*tau/3
            t.ball(.027*cos(a),.026*sin(a),.302,.013,bark,1,.53,5)


def fruit(t,k):
    rattan(t,.231,.108,k)
    if k%4==1:bunch(t.sub(0,0,.039),k)
    else:
        for j in range(7):
            a=j*2.39
            d=.153*(j/7)**.5
            q=t.sub(d*cos(a),d*sin(a),.093-.058*d/.153,a)
            c=(coral,gold,'8faf56','e19c40')[k%4]
            q.ball(0,0,.083,.073,shade(c,.898+.151*cos(j)),.858,1.187 if k%2 else 1.,7)
            leaf(q,(0,0,.151),(.081,0,.172),.328,jade)


def light(t,h):
    rod(t,(0,0,h+.139),(0,0,h+.926),.013,bark)
    t.rod((0,0,h+.012),(0,0,h+.29),.253,reed,.074,13)
    for i in range(3):disk(t,0,0,h+.038+.077*i,.246-.051*i,.022,honey,13)
    t.sub(0,0,key='PorchLight').ball(0,0,h,.134,'ffeeaa',1,.905,9)
    disk(t,0,0,h+.247,.103,.055,bark)


def stand(t,w,d,h,c=woody,solid=False,ground=None):
    for j in range(5):
        t.b(0,(j-2)*d/5,h-.039,w,d/5-.005,.076,shade(c,.949+.085*cos(j*4.32)))
    for s in (-1,1):
        x=s*(w/2-.142)
        y=d/2-.113
        for v in (-1,1):
            foot=-.065 if ground is None else ground(*t.at(x,v*y)[:2])-t.h-.109
            top=h-.023
            t.b(x,v*y,(top+foot)/2,.089,.096,top-foot,woody)
        t.b(x,0,h-.133,.105,d-.111,.118,woody)
        t.b(0,s*y,h-.128,w-.166,.053,.119,shade(c,.851),solid)
    t.b(0,0,h*.375,w-.196,.063,.078,woody)


def bowl(t,k):
    c=tones[k%5]
    t.rod((0,0,.003),(0,0,.108),.066,c,.129,10)
    disk(t,0,0,.098,.134,.019,milk,11)
    disk(t,0,0,.117,.114,.007,'9b5e2c' if k%3==0 else milk,11)
    for i in range(4):t.ball(.061*cos(i*2.4),.059*sin(i*2.4),.131,.024,lime if k%3==0 else 'fff7e5',1,.492,4)
    for s in [-1,1]:rod(t,(.127+.021*s,-.125,.022),(.181+.02*s,.116,.019),.007,woody,5)


def platter(t,k):
    disk(t,0,0,0,.202,.032,tones[k%5],12)
    disk(t,0,0,.033,.181,.011,milk,12)
    leaf(t,(-.165,0,.049),(.165,.012,.055),.51,jade)
    fish(t.sub(-.014,0,.058,-.119),'d59454' if k%2 else 'ac6341',.44)
    for i in range(3):t.ball((i-1)*.05,.087,.079,.031,lime if i==1 else coral,1,.79,5)


def shared(t,w,d,h,k,full=True):
    c=('b9885f','d5a669','8c6745','bd8959')[k%4]
    stand(t,w,d,h,c,True)
    for s in [-1,1]:
        q=t.sub(0,s*(d/2+.311))
        seat(q,w-.298,.443+.021*cos(k*2),c)
        if k%2:q.b(0,0,.392,w-.426,.241,.084,c,True)
    n=max(2,round(w/.844))
    for j in range(n):
        x=(j-(n-1)/2)*(w-.11)/n
        q=t.sub(x,0,h)
        if full or (j+k)%3==1:
            for s in (-1,1):
                if (k+s*j)%4==0:continue
                bowl(q.sub(0,s*(d*.5-.168),0,pi if s>0 else 0),k+j+s)
            v=q.sub(.326 if w/n>.747 else .289,0)
            if j==0 and full:jug(v,.326,.121,teal if k%2 else clay)
            elif (j+k)%3==0:platter(v,k+j)
            elif full and j==1:bunch(v,k)
            else:
                v.rod((0,0,0),(0,0,.129),.049,tones[(k-j)%5],.063,8)
                disk(v,0,0,.128,.054,.006,'874828')
    if full and k==1:
        t.b(-w/2+.126,0,h+.007,.209,d+.03,.011,'729994')
        t.b(-w/2+.126,d/2+.011,h-.133,.209,.013,.269,'729994')


def drying(t,w,h,k):
    for s in [-1,1]:
        x=s*(w*.5-.133)
        for a in (-1,1):rod(t,(x,.192*a,-.194),(x,-.02*a,h),.041,woody)
        rod(t,(x,-.172,.223),(x,.172,.223),.034,woody)
    rod(t,(-w/2,0,h-.072),(w/2,0,h-.072),.053,bark)
    rod(t,(-w/2+.085,0,.627),(w/2-.085,0,.627),.036,woody)
    for bundle in range(5):
        if (k+3*bundle)%7==0:continue
        x=(bundle-2)*.508
        side=1 if (bundle+k)%3==1 else -1
        c=shade(reed,.851+.14*sin(bundle+k))
        for i in range(8):
            u=x+(i-3.5)*.046
            h1=h-.156+.132*cos(i+2.45*k)
            start=(u+.077*cos(i*.424+k),.218*side,-.05)
            mid=(u,.121*side,.716)
            rod(t,start,mid,.013,c,5)
            rod(t,mid,(u+.068*cos(k+bundle),.037*side,h1),.011,c,5)
        for j in range(2):rod(t,(x-.193,.119*side,.738+j*.029),(x+.192,.119*side,.738+j*.029),.012,woody,4)
    if k%3==1:rattan(t.sub(w*.5-.296,-.504),.216,.194,k,True)


def commons(layout,z):
    counts=Counter()
    for v in layout:
        name=v['名字']
        if name not in ('各家搬来的桌子','晒藤条的架子'):continue
        a,b,c,d=v['边'];k=counts[name]
        x,y=(a[0]+c[0])/2,(a[1]+c[1])/2
        f=Frame(x,y,z(x,y),atan2(b[1]-a[1],b[0]-a[0]),'Props')
        if name=='各家搬来的桌子':shared(f,dist(a,b)-.053,[.914,.852,.889][k],v['顶']+[.024,-.021,.002][k],k)
        else:drying(f,dist(a,b),v['顶'],k)
        counts[name]+=1
    return counts

def grill(t):
    stand(t,2.134,.734,.761,woody,True)
    t.b(0,0,.871,2.004,.72,.204,iron)
    t.b(0,0,.951,1.949,.631,.073,'622d24')
    for i in range(20):
        x=(i-9.5)*.091
        for j in [-1,1]:
            t.ball(x,.154*j,.994,.076,'ba4a28' if (i+j)%3 else '453538',1.522,.587,5)
        rod(t,(x,-.347,1.056),(x,.347,1.056),.011,iron)
    for j in range(5):
        q=t.sub((j-2)*.363,0,1.079,pi/2+.113*sin(j))
        fish(q,'cf8650' if j%2 else 'bd7040',.641)
        rod(q,(-.34,0,.047),(.48,0,.047),.009,reed,5)
        for a in [-1,0,1]:rod(q,(a*.061-.009,-.059,.099),(a*.061+.012,.033,.103),.007,'894323',4)


def kitchen(t,w):
    t.b(0,0,.424,w,.834,.847,'dcc5a2',True)
    t.b(0,0,.831,w+.071,.899,.114,pale)
    for i in range(max(1,int(w/1.248))):
        x=-w/2+.762+1.179*i
        t.b(x,.421,.421,.613,.021,.416,bark)
        for j in (-1,0,1):disk(t,x+.108*j,.438,.219,.034,.106,woody,6)
        disk(t,x,0,.886,.326,.074,iron,13)
        t.rod((x,0,.955),(x,0,1.24),.216,iron,.324,14)
        for j in [-1,1]:rim(t,x+.317*j,0,1.203,.084,iron,.018,9,True)
        if i%2:
            t.rod((x,0,1.237),(x,0,1.345),.331,clay,.191,13)
            disk(t,x,0,1.341,.052,.07,bark,9)
        else:
            disk(t,x,0,1.239,.297,.009,'d68745',12)
            for j in range(9):t.ball(x+.174*cos(j*2.4),.183*sin(j*2.4),1.248,.039,milk if j%3 else jade,1,.813,5)
            rod(t,(x+.092,.124,1.244),(x+.301,.278,1.489),.019,woody)
    for s in (-1,1):disk(t,s*w*.469,-.349,.883,.031,1.302,woody,7)
    t.b(0,-.348,2.169,w,.091,.074,woody)
    for j in range(7):
        x=(j-3)*w*.127
        rod(t,(x,-.326,2.156),(x,-.316,1.821+.071*sin(j)),.018,bark)
        t.ball(x,-.31,1.78+.071*sin(j),.083,wooden(j),.352,1.212,7)


def wooden(k):
    return (honey,iron,woody)[k%3]


def goods(t,w,k):
    stand(t,w,.746,.819,'bd8851',True)
    t.b(0,.292,.389,w-.339,.054,.547,woody)
    for j in range(13):
        x=(j-6)*(w-.33)/13
        t.b(x,.321,.389,(w-.341)/13-.014,.042,.508,shade(honey,.901+.11*cos(j*3.12+k)))
    n=max(2,int(w/.553))
    for i in range(n):
        q=t.sub((i-(n-1)*.5)*w/n,0,.822)
        if k==117:
            for j in [-1,1]:coconut(q.sub(.068*j,.151*j),[lime,'779347','aec766'][i%3],j>0)
        elif k==118:
            rattan(q,.212,.177+.073*cos(i*2.4),i,i==0)
        elif k==9788:fruit(q,i)
        elif k==3633:
            if i%2:jug(q,.483,.142,tones[i%5])
            else:
                for s in (-1,1):jug(q.sub(.117*s,.08*s),.384,.102,tones[(i+s)%5],8)
        else:platter(q,i)


def pantry(t,w,k):
    for j in range(3):
        h=.372+.592*j
        t.b(0,0,h-.042,w,.561,.084,woody)
        n=max(1,int(w/.642))
        for i in range(n):
            q=t.sub((i-(n-1)/2)*w/n,0,h)
            if k==118:rattan(q,.218,.261,i+j)
            elif k==117:
                for s in [-1,1]:coconut(q.sub(.151*s,0),[clay,lime,reed][j])
            elif k==9788:
                if j==0:box(q,'fruit',i)
                else:fruit(q,i+j)
            elif (i+j)%2:jug(q,.398,.171,tones[(i+j)%5])
            else:box(q,'veg',j)
    for s in (-1,1):
        for a in (-1,1):t.b(s*(w/2-.036),.229*a,1.094,.071,.071,2.2,woody)
        t.b(0,.221*s,2.142,w,.059,.096,honey)


def hall(info,k):
    f=info['f'].sub(0,0,key='Props')
    left,right=info['left']+.426,info['right']-.426
    if k in (119,2075,9753):
        back={119:-9.912,2075:-5.168,9753:-8.39}[k]
        kitchen(f.sub(.044,back),min(6.1,right-left-2.311))
        for x in [-3.943,3.994]:
            pantry(f.sub(x,back),1.421,k)
        for j,y in enumerate({119:[-1.646,-4.627,-7.335],2075:[-1.859],9753:[-4.687]}[k]):
            for a,b in [(left,-.971),(.971,right)]:
                x=(a+b)/2
                q=f.sub(x,y)
                shared(q,b-a-.136,.85,.745,j+(1 if x>0 else 0),j==0 and k==119)
                light(f.sub(x,y),2.184)
        if k==9753:
            grill(f.sub(-2.663,-1.467))
            goods(f.sub(2.891,-1.278),2.883,k)
            light(f.sub(2.89,-1.27),2.207)
        if k==2075:
            stand(f.sub(3.618,-7.392),3.829,.913,.872,woody)
            for i in range(4):jug(f.sub(2.265+.816*i,-7.391,.875),.437,.164,tones[i])
        return
    for a,b in [(left,-.951),(.951,right)]:
        if b-a<1.287:continue
        x=.5*(a+b)
        goods(f.sub(x,-1.131),b-a-.138,k)
        light(f.sub(x,-1.118),2.22)
    back={117:-7.663,118:-9.521,9788:-7.024,3633:-7.393}[k]
    for x in ((-2.613,.289) if k==9788 else (-1.937,1.939)):
        pantry(f.sub(x,back),2.7,k)
    if k==118:
        drying(f.sub(-4.929,-5.866,0,pi/2),3.317,1.49,3)
        stand(f.sub(2.517,-5.12),3.239,1.056,.614,reed)
        for j in range(4):rattan(f.sub(1.447+.697*j,-5.122,.62),.236,.199,j,j%2==0)
        for j in range(3):seat(f.sub(1.373+.991*j,-4.141),.619,.318,woody)
        for j in range(4):
            t=f.sub(-2.654,-6.471,1.466+.331*j)
            rattan(t,.295,.216,j)
            rod(t,(0,0,.123),(0,0,3.028-t.h+f.h),.009,woody)
    elif k==117:
        stand(f.sub(3.529,-4.521),2.93,.882,.899,reed)
        for i in range(6):coconut(f.sub(2.654+i*.349,-4.532,.904),clay,i%2==0)
        for i in range(3):
            q=f.sub(-2.273,-3.574-.838*i)
            rattan(q,.327,.265,i)
            for j in range(3):coconut(q.sub(.168*cos(j*2.094),.168*sin(j*2.094),.119),lime)
    elif k==9788:
        # The fruit stall has a side return past the main wall.
        goods(f.sub(3.491,-2.224),2.18,k)
        for i in range(3):
            t=f.sub(-1.937+.658*i,-1.149,1.737+.196*sin(i))
            bunch(t,i)
            rod(t,(0,.151,.203),(0,.146,3.14+f.h-t.h),.012,woody)
    else:
        goods(f.sub(-2.438,-3.975),2.282,3633)
        stand(f.sub(2.477,-3.847),2.228,.719,.843,honey)
        for j in range(3):box(f.sub(1.769+.674*j,-3.859,.846),'fruit',j)


def stall(f,kind,k):
    if kind=='coconuts':
        rattan(f,.372,.244,k)
        for i in range(5):
            q=f.sub(.232*cos(i*tau/5),.232*sin(i*tau/5),.108)
            coconut(q,lime if i%2 else honey)
        coconut(f.sub(0,0,.263),jade)
        return
    from spices import fabric, lamp
    for s in [-1,1]:
        x=s*1.146
        for a in [-1,1]:
            y=a*.723
            rod(f,(x,y,-.128),(x,y,2.468-.113*a),.043,woody)
        rod(f,(x,-.741,2.58),(x,.741,2.354),.045,woody)
        rod(f,(-1.23,.744*s,2.452-.11*s),(1.23,.744*s,2.452-.11*s),.046,woody)
    fabric(f,2.646,1.652,2.614,2.378,k,striped=k%2)
    stand(f.sub(0,.434),2.134,.634,.827,honey,True)
    for j in range(3):
        t=f.sub((j-1)*.694,.434,.833)
        if kind=='st_lamp':lamp(t,.155+.041*sin(j*4))
        elif kind=='st_veg':box(t,'veg',j+1)
        elif j%2:rattan(t,.244,.174,j)
        else:coconut(t,lime,True)
