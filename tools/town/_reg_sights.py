"""Round-seamed copper civic roofs in Sakura. +Z is up, +Y looks out."""
from math import cos, sin, ceil, pi
from mesh import Frame, shade
from architecture import along, cut, edges, landing, layer, quad, trim
from _reg_palace import _bell

OAK, BEAM, LIGHT = 'a87a58', '976747', 'd8ae82'
PAPER, LIME, PLASTER = 'fffaf0', 'fffbf4', 'f6ead8'
RIM, COPPER = '7aa59b', 'a3c9bd'
STONE = 'c4b7ac'
SIDES = (-1,1)


def _fan(f,r):
    """Radial bars on a half-moon fanlight."""
    light=layer(f,'Windows')
    q=f.sub(0,0,key='Timber')
    def at(i,y):
        return r*cos(i*pi/16),y,r*.674*sin(i*pi/16)
    for i in range(16):
        light.tri((0,.025,0),at(i+1,.025),at(i,.025),PAPER)
        q.rod(at(i,.058),at(i+1,.058),.056,BEAM,n=5)
        if i%4==0 and i:q.rod((0,.055,0),at(i,.055),.037,OAK,n=5)
    q.b(0,.052,-.034,r*2+.23,.149,.113,OAK)


def _vault(f,w,d,h,H,c=COPPER,fan=True,lip=.32):
    """The ridge runs along Y. A shallow elliptical profile terminates in rolls."""
    roof=layer(f,'Copper')
    wall=layer(f,'Walls')
    radius=w/2+lip
    span=d/2+lip
    rise=H-h-.024
    steps=24 if w>=10 else 16
    def at(i,y,off=0):
        a=i*pi/steps
        return (radius+off)*cos(a),y,h+(rise+off)*sin(a)
    for j in range(steps):
        roof.q(at(j,-span),at(j,span),at(j+1,span),at(j+1,-span),c)
        for s in SIDES:
            end=s*d/2
            wall.tri((0,end,h),at(j,end),at(j+1,end),LIME)
            f.q(at(j,end,-.094),at(j,span*s,-.094),at(j+1,span*s,-.094),
                   at(j+1,end,-.094),LIGHT)
            roof.q(at(j,span*s),at(j,span*s,-.094),at(j+1,span*s,-.094),at(j+1,span*s),RIM)
    for s in SIDES:
        roof.rod((s*radius,-span-.063,h),(s*radius,span+.063,h),.114,RIM,n=9)
        if fan and rise>1.15:
            _fan(f.sub(0,s*d/2,h+.32*rise,0 if s==1 else pi),min(w*.175,rise*.67,2.16))
    # Low folded joints slip continuously over the crown without tile courses.
    count=ceil(2*span/.83)
    for i in range(1,count):
        y=span*(2*i/count-1)
        for j in range(steps):
            roof.q(at(j,y-.025,.024),at(j+1,y-.025,.024),at(j+1,y+.025,.024),
                   at(j,y+.025,.024),RIM)
    for s in SIDES:
        q=f.sub(s*w/2,0,h,-s*pi/2)
        q.b(0,.054,-.069,d+.14,.306,.165,BEAM)


def _glass(f,x,z,w,h,lit=True,fine=False):
    q=layer(f,'Windows' if lit else 'Paint')
    quad(q,x,.042,z,w,h,PAPER if lit else '9cbab9')
    for s in SIDES:
        trim(f,x+s*w/2,.018,z,.089,h+.097,.095,OAK)
        trim(f,x,.013,z+s*h/2,w+.174,.108,.131 if s>0 else .214,BEAM)
    n=max(2,round(w/(.399 if fine else .692)))
    for i in range(1,n):quad(f,x+w*(i/n-.5),.081,z,.047,h,OAK)
    if h>1.55:quad(f,x,.086,z+.227*h,w,.056,OAK)


def _light(f,x,h,r=.216):
    q=f.sub(x,.39,h,key='Timber')
    q.b(0,-.156,r+.174,.056,.508,.053,BEAM)
    q.b(0,0,r+.086,.019,.018,.17,BEAM)
    layer(q,'PorchLight').ball(0,0,0,r,'fff2c9',rz=1.074,n=10)
    for s in SIDES:q.rod((0,0,s*r*.95),(0,0,s*r*1.073),r*.429,BEAM,n=7)


def _door(f,w,h,colour=BEAM,slats=False):
    f=f.sub(0,.159,key='Timber')
    quad(f,0,.03,h/2,w,h,'5d4745')
    for s in SIDES:
        x=s*w*.246
        quad(f,x,.052,h/2,w*.483,h-.044,colour)
        quad(layer(f,'Windows'),x,.068,h*.6,w*.43,h*.65,PAPER)
        for j in range(-2,3):
            quad(f,x+w*j*.086,.082,h*.6,.044,h*.65,colour)
        for j in (.261,.698,.929):
            quad(f,x,.087,h*j,w*.47,.046,colour)
        if slats:
            for j in range(5):quad(f,x,.089,h*(.31+j*.066),w*.47,.043,colour)
        trim(f,s*w*.507,0,h/2,.157,h+.177,.18,colour)
        f.b(s*.114,.134,1.14,.038,.044,.374,'c79a57')
    trim(f,0,.01,h+.088,w+.432,.187,.251,colour)


def _base(f,w,d,z,raise_to=0):
    low=min(z(*f.at(s*w/2,t*d/2)[:2]) for s in SIDES for t in SIDES)-f.h
    b=min(low-.21,-.47)
    layer(f,'Stone').b(0,0,(raise_to+b)/2,w,d,raise_to-b,STONE,True)


def _face(f,w,h,n,skip=None,fine=False,clinic=False):
    """Walls follow the survey boundary even where two wings intersect."""
    wall=layer(f,'Walls')
    quad(wall,0,0,h/2,w,h,PLASTER,True)
    runs=[(-w/2,w/2)]
    if skip:runs=cut(runs,*skip)
    for j in range(n):
        rise=h/n
        at=j*rise
        q=f.sub(0,0,at,key='Timber')
        trim(q,0,0,rise-.12,w,.219,.088,BEAM)
        for a,b in runs if not j else [(-w/2,w/2)]:
            width=b-a
            m=(a+b)/2
            if not j:
                trim(q,m,0,.416,width,.829,.049,LIGHT)
                for u in range(1,5):quad(q,m,.059,u*.163,width,.014,OAK)
            if width<1.19:continue
            count=ceil(width/(6.92 if clinic else 3.77))
            step=width/count
            for i in range(count):
                x=a+step*(i+.5)
                _glass(q,x,rise*(.574 if not j else .55),step-(.382 if clinic else .563),
                       rise*(.512 if not j else .361),clinic or (i+j)%4!=1,fine)
                if i:trim(q,x-step/2,.007,rise/2,.119,rise,.118,OAK)
    for s in SIDES:trim(f,s*(w/2-.072),0,h/2,.171,h,.143,OAK)


def _bath(f,z,entry,h,top):
    # The supplied door belongs near the north corner of the west elevation.
    # Keep the split curtain at that exact door instead of centering it.
    _base(f,14,12,z)
    for s in SIDES:
        _face(f.sub(0,s*6,0,0 if s>0 else pi),14,h,2,(-6.82,-3.36) if s<0 else None,True)
        _face(f.sub(s*7,0,0,-s*pi/2),12,h,2,None,True)
    _door(entry,2.37,2.596)
    entry.b(0,.485,2.61,2.986,.089,.092,BEAM)
    for i in range(4):
        x=(i-1.5)*.684
        c=('53598a','555989','c9788d','cc7f93')[i]
        q=entry.sub(x,.482,2.594,key='Paint')
        for j in range(5):
            left=(j/5-.5)*.665
            right=left+.133
            q.q((left,0,0),(right,0,0),(right,.071+.024*sin(j+1),-1.225),
                (left,.071+.024*sin(j),-1.225),shade(c,.973+.035*cos(j)))
    for s in SIDES:_light(entry,1.592*s,2.257,.227)
    landing(entry,2.37,z)
    _vault(f.sub(0,0,0,pi/2),12,14,h,top-1.152,'96c2b5',lip=.52)
    # A weather cap and six working vent lights above the bathing hall.
    sill=top-1.316
    for s in SIDES:
        q=f.sub(0,s*.768,sill,0 if s>0 else pi)
        quad(layer(q,'Windows'),0,0,.413,4.42,.826,PAPER)
        for i in range(7):trim(q,(i-3)*4.42/6,0,.413,.081,.826,.079,BEAM)
        trim(q,0,0,.788,4.58,.12,.104,OAK)
        f.b(s*2.215,0,sill+.411,.088,1.53,.823,BEAM)
    _vault(f.sub(0,0,0,pi/2),1.536,4.42,sill+.829,top,COPPER,False,.174)
    from reg_homes import chimneys
    for x in (-1.39,.09,1.57):
        chimneys.append([2264,*f.at(x,-.887,top-.507),-f.s,f.c])


def _temple(f,entry,z,w,d,h,top):
    # A raised, ashlar-faced dais frames the low entrance, with tall piers above.
    _base(f,w,d,z)
    stone=layer(f,'Stone')
    stone.b(0,-.55,.72,w,d-1.1,1.44,STONE,True)
    for s in SIDES:
        stone.b(s*(w+3.36)/4,d/2-.55,.72,(w-3.36)/2,1.1,1.44,STONE,True)
    for i in range(4):
        q=f.sub(0,0,0,i*pi/2)
        span,depth=(w,d) if i%2==0 else (d,w)
        side=q.sub(0,depth/2)
        half=span/2
        for j in range(4):
            left=-half
            first=1.22 if j%2==0 else .61
            while left<half-.01:
                width=min(first if left==-half else 1.22,half-left)
                runs=[(left,left+width)]
                if not i:runs=cut(runs,-1.664,1.664)
                for a,b in runs:
                    trim(layer(side,'Paint'),(a+b)/2,0,.169+.356*j,b-a-.017,
                         .34,.122,shade('d4c9bf',.982+.027*cos(7*j+left*3)))
                left+=width
        for a,b in ([(-half-.265,-1.664),(1.664,half+.265)] if not i else [(-half-.265,half+.265)]):
            side.b((a+b)/2,0,1.444,b-a,.557,.157,'ded0be')
        quad(layer(side,'Walls'),0,0,(h+1.41)/2,span,h-1.41,LIME,True)
        count=9 if i%2==0 else 6
        step=span/count
        for j in range(count+1):
            x=j*step-half
            side.b(x,.13,(h+1.42)/2,.273,.334,h-1.42,OAK)
            side.b(x,.13,1.625,.349,.389,.235,BEAM)
            side.b(x,.13,h-.364,.413,.448,.228,BEAM)
            for s in SIDES:
                if (j==0 and s<0) or (j==count and s>0):continue
                side.rod((x,.182,h-.889),(x+s*.633,.182,h-.258),.094,OAK,n=5)
            if j==count or (i==0 and j==4):continue
            _glass(side,x+step/2,3.59,step-.671,1.028,(j+i)%3==1,True)
            trim(side,x+step/2,0,4.225,step-.453,.131,.252,LIGHT)
        side.b(0,.081,h-.135,span+.62,.411,.254,BEAM)
    # The portico breaks the stone courses at the surveyed entrance.
    _door(entry,3.29,4.068,slats=True)
    for s in SIDES:_light(entry,2.15*s,3.09,.341)
    landing(entry,3.09,z)
    _vault(f.sub(0,0,0,pi/2),d,w,h,top,'96c1b4',lip=.703)


def _shelter(f,k,w,d,h,top,z):
    # The approach gate has an open centre. Its four posts leave the path clear.
    if k==16597:
        # The surveyed porch overlaps the lobby by 20 cm. Finish the porch
        # slab against the lobby threshold, retaining the full roof and posts.
        _base(f.sub(0,.097),w,d-.206,z)
    else:_base(f,w,d,z)
    for i in range(4):
        span,depth=(w,d) if i%2==0 else (d,w)
        q=f.sub(0,0,0,i*pi/2).sub(0,depth/2-.172)
        x=span/2-.172
        q.b(x,0,h/2,.186,.18,h,OAK,True)
        q.b(x,0,.205,.298,.291,.426,STONE)
        q.b(0,0,h-.137,span,.204,.226,BEAM)
        if w>3:
            for s in SIDES:q.rod((s*x,0,h-.786),(s*(x-.57),0,h-.167),.09,OAK,n=5)
    if k==16576:
        f.b(0,0,h-.146,w,.357,.312,BEAM)
        _bell(f.sub(0,0,.583),h-.871)
        for x in (-.632,.632):
            f.b(x,-1.054,2.21,.029,.029,1.887,BEAM)
        f.rod((-1.098,-1.054,1.294),(1.098,-1.054,1.294),.13,OAK,n=8)
    elif k==40:
        for s in SIDES:
            q=f.sub(s*4.779,0)
            for x in (-1.922,1.922):
                for y in (-2.83,2.83):q.b(x,y,h/2,.184,.205,h,OAK,True)
            q.b(0,0,1.44,3.832,5.62,2.88,PLASTER,True)
            for t in SIDES:
                wall=q.sub(0,t*2.828,0,0 if t>0 else pi)
                _glass(wall,0,1.697,3.34,1.421,t>0,True)
                _light(wall,2.328*s*t,2.139,.213)
    elif k==2227:
        # The short covered link is wholly shared by gym and school footprints.
        # Leave both ends clear and keep its long sides open above the handrail.
        for s in SIDES:f.b(0,s*(d/2-.17),1.08,w-.28,.088,.082,BEAM)
    elif k==16597:
        for x in (-2.117,2.117):_light(f.sub(0,.712),x,h-.694)
    else:
        # A small carved fox and a shallow stone bowl stand under the copper arch.
        layer(f,'Stone').b(0,0,.337,1.09,1.22,.674,'afa799',True)
        q=f.sub(0,-.16,.68,(k%7-3)*.104,key='Paint')
        grey='989591'
        q.rod((0,0,0),(0,.044,.61),.286,grey,.163,8)
        q.rod((0,.052,.46),(0,.055,.56),.205,'c06364',n=7)
        q.ball(0,.075,.743,.265,grey,n=8)
        for s in SIDES:
            q.rod((s*.128,.018,.859),(s*.207,.059,1.171),.118,grey,.015,n=5)
            q.rod((s*.119,.221,.742),(s*.07,.286,.716),.013,'554244',n=4)
            q.rod((s*.119,.21,.026),(s*.111,.16,.478),.073,grey,.054,n=5)
        q.rod((0,.23,.721),(0,.429,.668),.099,grey,.029,n=6)
        q.rod((.134,-.126,.11),(.364,-.231,.525),.139,grey,.052,n=6)
        q.rod((0,.61,0),(0,.61,.13),.133,'a59986',.186,n=8)
        q.rod((0,.61,.13),(0,.61,.141),.159,'9eb8bc',n=8)
    _vault(f.sub(0,0,0,pi/2),d,w,h,top,'a9ccc0',w>3,.24)


def _station(f,h,top,z):
    # The north porch and southern platform both remain open through the central hall.
    _base(f,8,13,z)
    _vault(f,8,13,h,top,'92bcb2',False)
    for s in SIDES:
        q=f.sub(s*8.5,0)
        _base(q,9,10,z)
        _vault(q.sub(0,0,0,pi/2),10,9,h,top-.44,'a0c6bc',False)
        _face(q.sub(s*4.5,0,0,-s*pi/2),10,h,1)
        for t in SIDES:
            _face(q.sub(0,t*5,0,0 if t==1 else pi),9,h,1)
            u=f.sub(s*3.862,t*6.343)
            u.b(0,0,h/2,.262,.262,h,OAK,True)
            u.b(0,0,.23,.366,.366,.46,STONE)
            f.b(s*3.881,t*5.703,h-.115,.187,1.526,.226,BEAM)
        # An open ticket window and a bench on the opposite side.
        v=f.sub(s*4,0,0,s*pi/2)
        v.b(0,0,h/2,10,.135,h,PLASTER,True)
        _glass(v,0,1.74,7.43,1.52,True)
        if s==1:v.b(0,.275,.962,4.37,.618,.106,LIGHT)
        else:
            v.b(0,.47,.451,4.358,.518,.097,OAK,True)
            v.b(0,.202,.793,4.358,.089,.421,LIGHT)
            for x in (-1.775,1.775):v.b(x,.47,.193,.182,.39,.418,BEAM)
        f.b(0,s*6.342,h-.082,7.97,.281,.198,BEAM)
        _light(f.sub(0,s*5.379),0,2.734,.247)
    # Numberless analogue clock over the main station entrance.
    q=f.sub(0,-6.455,h+1.243,pi)
    q.rod((0,0,0),(0,.22,0),.699,BEAM,n=24)
    layer(q,'Windows').rod((0,.22,0),(0,.23,0),.605,PAPER,n=24)
    for j in range(12):
        a=j*pi/6
        q.rod((.535*cos(a),.251,.535*sin(a)),(.581*cos(a),.251,.581*sin(a)),.021,BEAM,n=4)
    q.rod((0,.26,0),(-.351,.26,.173),.036,BEAM,n=5)
    q.rod((0,.26,0),(.406,.26,.317),.024,BEAM,n=5)


def _civic(p,g,base,h,top,z,info):
    """Resolve the perimeter of joined wings once, including the exact entrance."""
    k=p['id']
    rows=edges(g)
    entry=info['f']
    width={2225:2.67,2226:2.907,2287:2.061,2417:3.67,2432:1.319}.get(k,1.774)
    n=2 if k==2225 else 1
    for edge in rows:
        length=edge.length
        if length<.1:continue
        q=along(edge,base,'Timber').sub(length/2,0)
        low=min(z(*q.at(x,0)[:2]) for x in (-length/2,0,length/2))-base
        depth=max(.46,.21-low)
        quad(layer(q,'Stone'),0,0,-depth/2,length,depth,STONE,True)
        dx=(entry.x-q.x)*q.c+(entry.y-q.y)*q.s
        skip=(dx-width/2-.15,dx+width/2+.15) if edge==info['edge'] else None
        _face(q,length,h,n,skip,k in (38,39),k==2287)
        if k==2225 and length>20:
            q.b(0,.517,3.084,length,1.221,.166,'90b3a7')
            for i in range(ceil(length/4)):
                x=(i+.5)*length/ceil(length/4)-length/2
                q.b(x,1.014,1.493,.132,.163,3.187,OAK,True)
                q.rod((x,1.014,2.38),(x,.117,3.031),.06,BEAM,n=5)
        if k==2287 and length>10:
            q.b(0,.296,2.691,length,.684,.091,'93bdb2')
    for j,a in enumerate(p['parts']):
        q=Frame(a['x'],a['y'],base,a['angle'],'Timber')
        w,d=a['w'],a['d']
        if w>d:q,w,d=q.sub(0,0,0,pi/2),d,w
        H=top if not j else min(top-.182*j,h+.325*w)
        _vault(q,w,d,h,H,('a3c9bd','93bdb2','b6d3c6')[(k+j)%3],
               fan=k not in (2227,2287) and not j)
    if k==2417:
        _door(entry,width,2.837,'b95a4d',True)
        entry.b(0,.409,3.041,width+.556,.904,.128,'99705b')
        for s in SIDES:_light(entry,s*2.129,2.542,.157)
    else:
        _door(entry,width,2.451,slats=k in (38,39))
        if k in (2225,2287,2432):
            entry.b(0,.544,2.781,width+.673,1.105,.127,'8eb3a7')
            for s in SIDES:
                entry.rod((s*width*.48,.947,2.73),(s*width*.48,.152,2.147),.049,OAK,n=5)
        if k==2432:_light(entry,1.174,2.193)
    if p.get('door'):landing(entry,width,z)


def special(p,g,levels,z,info):
    k=p['id']
    if p['kind'] not in ('school','temple','hospital','station') and k not in (2264,2417,2432,16597):
        return False
    base,n,h,top,_=levels[k]
    a=p['parts'][0]
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    w,d=a['w'],a['d']
    if k==2264:_bath(f,z,info['f'],h,top)
    elif k==37:_temple(f,info['f'],z,w,d,h,top)
    elif k==31:_station(f,h,top,z)
    elif k in (40,2227,16576,16597) or w<3:_shelter(f,k,w,d,h,top,z)
    else:_civic(p,g,base,h,top,z,info)
    return True
