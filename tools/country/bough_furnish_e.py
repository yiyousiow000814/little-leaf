"""Existing counter and exchange basket in the shops."""
from math import cos, sin

from trace_models import ring, vessel
from bough_furnish_d import turned


def build(p):
    if p.id == 1210:
        f = p.at(2,'item:柜台和背后的货架',dx=-.182,dy=.572,dz=.94)
        vessel(f,0,0,'6e9c87',.095)
        for j in range(13):
            leaf = f.sub(.052*sin(j),.052*cos(j),.09+.001*j,j)
            leaf.ball(0,0,0,.022,'718645',.43,.083,n=10)
            leaf.rod((-.021,0,.002),(.015,0,.002),.0013,'bfd09c')
    elif p.id == 1205:
        f = p.at(2, (-1.163,.333,.003,0))
        radius, h = .145, .159
        turned(f, [(0,-.003,.85),(.108,-.003,.86),(.117,.028,.94),
                   (.145,.156,1),(.144,.16,.99),(.136,.16,.84),
                   (.104,.016,.56),(0,.016,.51)], 'c68d4c')
        for j in range(5):
            ring(f,0,0,h*(.226+j*.193),radius*(.816+j*.049),'915631' if j<4 else 'efdbaa',wire=.0043)
        for k in (-1,1):
            ring(f,0,k*radius*.99,h,radius*.32,'915631',True,.006)
