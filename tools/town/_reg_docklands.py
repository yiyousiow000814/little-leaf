"""Lantern River harbour. Static shells, four independently driven clock faces.

The footprint for 200 overlaps the customs house by design. The lower part of
the clock is inside 199's roof; only the hall owns a street entrance.
"""
from math import ceil, pi, sin, cos, tau

from architecture import quad, layer, landing
from mesh import Frame, shade

IDS = set(range(185,201)) | {13383}
clocks = []  # Godot world x,y,z followed by outward unit normal, not map axes.
STONE = 'bcb7b2'
TRIM = 'ddd6c8'
IRON = '3f4c52'
WOOD = '6d473d'
PALE = 'eee7d7'
BRICK = ('cd8873', 'bb6e5e', 'd49780', 'a9786e', 'c57d69')
SLATE = ('5f7f8c','6c8792','577283')
GREEN = ('497673','83564b','9a5046','477173','546c78')


def _frame(part, base):
    return Frame(part['x'], part['y'], base, part['angle'], 'Walls')


def _under(f, w, d, z):
    return min(-.34,min(z(*f.at(x*w/2,y*d/2)[:2]) for x in (-1,0,1)
                        for y in (-1,0,1))-f.h-.32)


def _pane(f, x, h, w=1.1, t=1.84, lit=True):
    quad(f,x,.024,h,w+.23,t+.22,TRIM)
    quad(f,x,.043,h,w+.082,t+.07,IRON)
    quad(layer(f,'Windows') if lit else f,x,.059,h,w,t,'a2b8c0' if lit else '667c87')
    quad(f,x,.077,h,.058,t,IRON)
    for s in (-1,1):
        quad(f,x,.079,h+s*t*.165,w,.045,IRON)
    f.b(x,.118,h-t*.5-.07,w+.31,.211,.123,TRIM)


def _face(f):
    """Needles point up. Local +Y is outward; changing yaw preserves handedness."""
    r = 2.24
    f.rod((0,0,0),(0,.205,0),r+.25,TRIM,n=48)
    f.rod((0,.205,0),(0,.305,0),r+.103,IRON,n=48)
    layer(f,'PorchLight').rod((0,.305,0),(0,.338,0),r,'fff6da',n=48)
    for i in range(60):
        a = i*tau/60
        major = i%5==0
        t = .28 if major else .114
        w = .116 if major else .044
        def at(d,lat):
            return (sin(a)*d + cos(a)*lat, .349, cos(a)*d - sin(a)*lat)
        f.q(at(r-.066,-w/2), at(r-.066,w/2), at(r-.066-t,w/2), at(r-.066-t,-w/2), IRON)
    x,y,h = f.at(0,.382)
    clocks.append([x,h,y,-f.s,0.,f.c])
    for name, length, width, offset in (('HourHand',1.38,.107,.374), ('MinuteHand',1.89,.071,.396)):
        needle = layer(f,name)
        a,b,c = (-width,offset,0),(width,offset,0),(0,offset,length)
        d,e = (-width*.84,offset,length*.79),(width*.84,offset,length*.79)
        needle.q(a,d,e,b,'28333c')
        needle.tri(d,c,e,'28333c')
    f.rod((0,.352,0),(0,.446,0),.164,IRON,n=12)
    f.rod((0,.446,0),(0,.452,0),.066,'d7b483',n=8)


def _clock(f, height):
    clocks.clear()
    # Inscribe the square shaft within the surveyed 9m circular footprint.
    width = 6.34
    center = height-14.79
    layer(f,'BeaconBrick').b(0,0,17.31,width,width,22.62,'b36d59',True)
    for h,span,t,c in ((12.2,6.56,.19,TRIM),(20.81,6.7,.29,STONE),
                        (21.14,6.88,.37,TRIM),(21.5,6.59,.31,IRON),
                        (28.54,6.55,.28,STONE),(28.91,6.92,.47,TRIM),
                        (29.25,7.53,.24,IRON),(29.49,7.32,.24,TRIM)):
        f.b(0,0,h,span,span,t,c)
    for j in range(4):
        side=f.sub(0,0,a=pi*j/2).sub(0,width/2)
        for sign in (-1,1):
            side.b(sign*2.87,.086,16.47,.41,.208,8.56,'a16354')
            side.b(sign*2.87,.093,25.1,.404,.23,6.86,STONE)
            side.b(sign*2.87,.131,28.22,.54,.312,.39,TRIM)
            _pane(side,sign*.77,16.59,.682,3.55)
        _face(side.sub(0,0,center,key='Walls'))
    # The glazed room is a warm beacon, distinct from the coloured gable panes.
    dark = layer(f,'Timber')
    light = layer(f,'PorchLight')
    dark.rod((0,0,29.55),(0,0,30.07),2.89,IRON,2.69,n=8)
    def point(i,r,h):
        a=pi/8+i*tau/8
        return r*cos(a),r*sin(a),h
    for j in range(8):
        a,b = point(j,2.49,30.07),point(j+1,2.49,30.07)
        c,d = point(j+1,2.49,34.23),point(j,2.49,34.23)
        light.q(a,b,c,d,'ffe5a5')
        dark.rod(a,d,.119,IRON,n=6)
        for h in (30.43,32.07,33.93):
            dark.rod(point(j,2.5,h),point(j+1,2.5,h),.071,IRON,n=5)
    roof = layer(f,'Roofs')
    roof.rod((0,0,34.17),(0,0,34.49),3.05,IRON,n=8)
    roof.rod((0,0,34.49),(0,0,height-.69),3.08,'527681',.133,n=8)
    for j in range(8):
        a=j*tau/8
        roof.rod((3.06*cos(a),3.06*sin(a),34.52),(0,0,height-.51),.063,'42636e',n=5)
    roof.rod((0,0,height-.74),(0,0,height),.109,IRON,.044,n=7)


def _slate(f, w, d, h, peak, color, hip=0):
    """Two steep slate faces with a light stone verge and a capped ridge."""
    roof = layer(f,'Roofs')
    half = w/2
    end = d/2+.257
    high = peak-.132
    for sign in (-1,1):
        wing=roof.sub(0,0,a=0 if sign>0 else pi)
        wing.q((0,-end+hip,high),(half,-end,h),(half,end,h),(0,end-hip,high),color)
        wing.b(half,0,h,.224,end*2+.068,.176,'445e69')
        wing=wing.sub(0,d/2)
        if hip:
            wing.tri((half,.257,h),(-half,.257,h),(0,.257-hip,high),color)
        else:
            gable = layer(wing,'BeaconBrick')
            gable.tri((half,0,h),(-half,0,h),(0,0,high),'b87763')
        for s in (-1,1):
            wing.rod((s*half,.25,h),(0,.25-hip,high),.123,TRIM,n=6)
    roof.b(0,0,peak-.084,.266,2*(end-hip)+.277,.168,'455f70')


def _hook(f, h, broken):
    # Only the mothballed exhibition loft has a split end and a rusted chain.
    end = 1.16 if broken else 2.28
    timber = '83513a' if broken else '665045'
    metal = '88472e' if broken else IRON
    f.b(0,end/2,h,.207,end+.16,.215,timber)
    f.rod((0,0,h-.97),(0,.875,h),.087,timber,n=5)
    if broken:
        f.rod((0,end,h+.07),(.041,end+.42,h-.19),.079,timber,.028,n=5)
        f.rod((0,end-.07,h-.058),(-.052,end+.19,h-.32),.081,metal,.031,n=5)
    pulley = end-.253
    f.rod((-.083,pulley,h-.075),(.083,pulley,h-.075),.156,metal,n=9)
    low = h-(1.6 if broken else .983)
    f.rod((0,pulley,h-.22),(0,pulley,low),.034,metal,n=5)
    curve = [(0,pulley,low),(.158,pulley,low-.174),(.086,pulley,low-.324),
             (-.09,pulley,low-.315),(-.153,pulley,low-.185)]
    for a,b in zip(curve,curve[1:]):
        f.rod(a,b,.048,metal,n=5)


def _arch(f, w, rise, c, sealed=False, public=False):
    """Shallow segmental loading arch, recessed leaves and a masonry reveal."""
    r = w/2
    shoulder = rise - .58
    infill = layer(f,'BeaconBrick' if sealed else 'Timber')
    masonry = layer(f,'Stone')
    quad(infill,0,.035,shoulder/2,w,shoulder,c)
    for s in (-1,1):
        masonry.b(s*(r+.095),.079,shoulder/2,.193,.175,shoulder,TRIM)
        masonry.b(s*(r+.095),.112,shoulder,.283,.238,.138,PALE)
    def arc(i, t):
        a = pi*i/11
        return ((r+t)*cos(a),.143,shoulder+(.581+t)*sin(a))
    glass = layer(f,'Windows')
    for i in range(11):
        a,b = arc(i,0),arc(i+1,0)
        masonry.q(a,b,arc(i+1,.187),arc(i,.187),shade(TRIM,.952+.04*(i%3)))
        p,q = (a[0],.035,a[2]),(b[0],.035,b[2])
        masonry.q(a,b,q,p,'938476')
        (glass if public else infill).tri((0,.035,shoulder),p,q,'b1b9b6' if public else c)
    if sealed:
        return
    f.b(0,.103,shoulder,w,.147,.099,IRON)
    for s in (-1,1):
        mid = s*r*.5
        if public:
            quad(glass,mid,.06,shoulder*.659,r-.19,shoulder*.51,'a5b7bb')
            quad(f,mid,.084,shoulder*.659,.052,shoulder*.51,IRON)
            quad(f,mid,.087,shoulder*.701,r-.184,.057,IRON)
        else:
            for j in range(1,5):
                quad(f,s*r*j/5,.048,shoulder/2,.027,shoulder,shade(c,.79))
            for level in (.58,shoulder-.52):
                quad(f,s*r*.792,.067,level,.396*r,.085,IRON)
        f.b(s*.136,.104,1.08,.057,.105,.341,IRON)
    f.b(0,.072,shoulder/2,.056,.093,shoulder,shade(c,.56))


def _warehouse(k, f, part, h, height, z):
    w,d = part['w'],part['d']
    low = _under(f,w,d,z)
    stone = layer(f,'Stone')
    stone.b(0,0,(low+3.17)/2,w,d,3.17-low,STONE,True)
    brick = BRICK[k%len(BRICK)]
    layer(f,'BeaconBrick').b(0,0,(3.17+h)/2,w,d,h-3.17,brick,True)
    _slate(f,w,d,h,height,part['color'])
    front = f.sub(0,d/2)
    broken = k==191
    for j in range(4):
        length,depth = (d,w) if j%2 else (w,d)
        side = f.sub(0,0,a=j*pi/2).sub(0,depth/2)
        n = max(5,round(length/4.7)) if j%2 else 5
        bay = length/n
        side.b(0,.062,3.336,length,.174,.12,TRIM)
        side.b(0,.063,h-.11,length,.23,.19,shade(brick,.81))
        for i in range(n):
            x = (i-(n-1)/2)*bay
            if j==0:
                closed = broken and i==2
                _arch(side.sub(x,0),min(3.24,.707*bay),3.05,
                      'a77566' if closed else GREEN[(k+i//3)%len(GREEN)],closed)
            elif j==2 and i==2:
                _arch(side.sub(0,0),2.68,3.04,GREEN[k%5])
            elif j%2 and i%2==0:
                _pane(side,x,2.1,1.24,.817,not broken)
            if j%2 and i%2==1:
                continue
            for row in (4.74,7.58):
                _pane(side,x,row,1.14 if j==0 else 1.02,1.817 if j==0 else 1.65,not broken)
            if i and j%2==0:
                side.b(x-bay/2,.056,(h+3.23)/2,.316,.17,h-3.23,shade(brick,.89))
    if k%3:
        _pane(front,0,h+1.865,1.18,1.679,not broken)
    for hook in ([-1,1] if k%2==0 else [0]):
        _hook(front.sub(hook*w*.202,0),h+(1.62 if hook else 3.97),broken)
    if not broken:
        landing(front,2.83,z,shop=True)


def _customs(p, base, h, height, z, info):
    for index,part in enumerate(p['parts']):
        f = _frame(part,base)
        w,d = part['w'],part['d']
        low = _under(f,w,d,z)
        # Wing overlaps a return of the main hall. Split the upper courses
        # vertically to avoid coplanar stone and brick layers.
        split = 2.92 if index else 3.35
        layer(f,'Stone').b(0,0,(low+split)/2,w,d,split-low,STONE,True)
        layer(f,'BeaconBrick').b(0,0,(h+split)/2,w,d,h-split,BRICK[1+index],True)
        _slate(f,w,d,h,height-index*2.47,SLATE[index],hip=w*.293)
        for j in range(4):
            if j==(3 if index==0 else 1):
                continue
            length,depth = (d,w) if j%2 else (w,d)
            side = f.sub(0,0,a=j*pi/2).sub(0,depth/2)
            side.b(0,.081,split,length,.179,.2,TRIM)
            side.b(0,.103,h-.119,length,.277,.182,TRIM)
            n = max(3,round(length/3.41))
            for i in range(n):
                x = (i-(n-1)/2)*length/n
                _pane(side,x,4.767,1.236,1.83)
                if j==0 and not index and abs(x)<2.4:
                    continue
                _pane(side,x,1.688,1.295,1.94)
    front = info['f']
    _arch(front,3.55,3.089,'506b65',public=True)
    landing(front,3.3,z)
    for s in (-1,1):
        _pane(front,s*2.614,2.53,.326,.744)


def _water_tower(f, z, height):
    red,white = 'b5533f','f7eee4'
    low = _under(f,9,9,z)
    layer(f,'Stone').rod((0,0,low),(0,0,.68),5.49,STONE,5.41,n=32,solid=True)
    f.rod((0,0,.68),(0,0,2.92),5.39,red,5.28,n=32,solid=True)
    f.rod((0,0,2.92),(0,0,3.18),5.5,TRIM,n=32)
    f.rod((0,0,3.18),(0,0,14.75),1.81,white,1.55,n=16)
    for i in range(8):
        side = f.sub(0,0,a=i*tau/8).sub(0,5.389)
        if i==0:
            side.b(0,.05,1.72,1.586,.235,2.12,IRON)
            side.b(0,.187,1.692,1.397,.076,1.98,'5a7a83')
            landing(side.sub(0,.124,.681),1.6,z)
        else:
            side.b(0,-.062,1.821,1.037,.159,1.396,TRIM)
            _pane(side,0,1.821,.83,1.19)
        def at(j, level):
            angle = j*tau/8
            r = 4.32-.075*(level-3.12)
            return (r*cos(angle),r*sin(angle),level)
        f.rod(at(i,3.12),at(i,14.6),.313,white,.226,n=8)
        for h in (3.12,8.79):
            f.rod(at(i,h),at(i+1,h+5.67),.106,IRON,n=5)
            f.rod(at(i+1,h),at(i,h+5.67),.106,IRON,n=5)
            f.rod(at(i,h+5.67),at(i+1,h+5.67),.153,white,n=6)
    f.rod((0,0,14.17),(0,0,15.64),3.74,red,5.347,n=32)
    for a,b,c in ((15.64,17.62,red),(17.62,19.46,white),(19.46,21.23,red)):
        f.rod((0,0,a),(0,0,b),5.347,c,n=32)
    for a in (15.64,21.21):
        f.rod((0,0,a-.079),(0,0,a+.074),5.46,IRON,n=32)
    layer(f,'Roofs').rod((0,0,21.28),(0,0,height-.707),5.49,SLATE[0],.84,n=32)
    f.rod((0,0,height-.75),(0,0,height),.836,red,n=12)


def special(p, g, levels, z, info):
    k = p['id']
    if k not in IDS:
        return False
    base, _, h, height, _ = levels[k]
    part = p['parts'][0]
    f = _frame(part,base)
    if k==200:
        _clock(f,height)
    elif k==199:
        _customs(p,base,h,height,z,info)
    elif k==13383:
        _water_tower(f,z,height)
    else:
        _warehouse(k,f,part,h,height,z)
    return True
