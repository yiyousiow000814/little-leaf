"""Households 1091–1125. One tea cup on the existing table in 1107."""
from trace_models import ring


def build(p):
    if p.id == 1107:
        f = p.at(0, 'item:靠墙小桌',.19,.06,.75)
        f.rod((0,0,0),(0,0,.094),.043,'88a68b',.061,n=36)
        f.rod((0,0,.094),(0,0,.096),.056,'956131',n=32)
        ring(f,.063,0,.052,.024,'88a68b',True,wire=.007)
        ring(f,0,0,.095,.059,'dbbf88',wire=.002)
