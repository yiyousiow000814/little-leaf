# the blue P stands only where cars can stand; on piers and at resting places it was meant as a notice board
import collections
_n69=collections.Counter();_c69=_T48([Point(p[1:3]) for p in PT if p[0].startswith(('cpad','bay','kbay','cway','lbay','pk','car','lot'))]);_o69=[]
_s69=_T48([Point(p[1:3]) for p in PT if p[0] in('signpost','board')])
for p in PT:
    if p[0]=='psign' and not len(_c69.query(Point(p[1:3]),predicate='dwithin',distance=32)):
        if len(_s69.query(Point(p[1:3]),predicate='dwithin',distance=5)): _n69['gone']+=1;continue
        p=('board',*p[1:]);_n69['board']+=1
    _o69.append(p)
PT[:]=_o69;print('P signs without a car park',dict(_n69))
