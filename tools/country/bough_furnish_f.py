"""Two useful additions across the seventeen public rooms."""
from math import cos, sin, tau

from trace_models import ring
from bough_furnish_d import turned


def build(p):
    if p.id == 1031:
        f = p.at(2,'item:石圈火塘')
        for j in range(3):
            a = tau*j/3
            f.rod((.31*cos(a),.31*sin(a),.015),(.176*cos(a),.176*sin(a),.461),.02,'693e2e',.016,n=10)
        f.rod((0,0,.415),(0,0,.674),.18,'605443',.239,n=36)
        ring(f,0,0,.676,.233,'915631',wire=.012)
        f.ball(0,0,.679,.219,'749fa1',1,.022,n=32)
    elif p.id == 1024:
        f = p.at(2,'item:弯弯的长餐桌',dx=-.436,dy=.116,dz=.75)
        turned(f, [(0,0,.9),(.048,0,.86),(.053,.009,.91),(.086,.046,.97),
                   (.105,.081,1),(.106,.089,1.13),(.099,.089,1.09),(.094,.081,.9),
                   (.083,.061,.82),(.056,.025,.72),(.026,.014,.63),(0,.014,.6)], '6e9c87')
