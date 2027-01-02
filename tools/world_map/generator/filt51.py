# places where no car park may stand: looked up exactly, not on the coarse raster
from shapely.geometry import Polygon as _P,Point as _Pt
from shapely import STRtree as _T
def _ls(l): return [q for q in getattr(l,'geoms',[l]) if not q.is_empty]
def _top(r):
    l=r['l'];tn=r.get('tn')
    for q in (tn if isinstance(tn,list) else []): l=l.difference(q.buffer(3)) if hasattr(q,'length') else l
    return l
_NOA={'track','run','pool','schoolyard','site','plaza','plaza_d','paddy','paddyw','paddyg','flower','raked','gravelc','moss','quay','saltcrust','terrace','step','field','pitch','solarfield','cemetery','grave','stage','playg','water','pond','channel','ditch','beach'}
_F=[g.buffer(9) for r in W['rails'] for g in _ls(_top(r))]+[g.buffer(6) for l in W['lines'] if l['k'] in('power','hv','string','cable','lift','rope','aqueduct','brook','stream') for g in _ls(l['l'])]+[a['g'].buffer(0) for a in W['areas'] if a['k'] in _NOA]+[_Pt(p[1],p[2]).buffer(40) for p in W['pts'] if p[0]=='skytower']
_F=[g for g in _F if not g.is_empty]
_FT=_T(_F)
def okay(x,y,tx,ty,nx,ny,a,b):
    p=_P([(x+tx*u*a/2+nx*v*b/2,y+ty*u*a/2+ny*v*b/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
    return len(_FT.query(p,predicate='intersects'))==0
# water, motorway, bridges, power masts, yards that are in use
import pickle as _pk
_WA=_pk.load(open('/tmp/bt/water51.pkl','rb'))
_NOB={'asphalt','parking','stall_a','stall_b','stall_g','stall_k','stall_s','hotspring','platform','boardwalk','playground','cemetery','slab','tidepool','sandp','saltpan','drypan','turf','testtrack','pier','deck','spot','canalw','moat','camp','step','nursery','vine','herb','sandcourt'}
_YA=('垃圾站','望火楼','消防','水龙屋','石花冻厂','新苗里新屋','变电','泵站','水塔','工地','净水','污水')
_h=W['hwy']
_F2=[g.buffer(3) for g in _ls(_WA)]+[a['g'].buffer(0) for a in W['areas'] if a['k'] in _NOB]+[_h['l'].buffer(_h['w']/2+10)]+[g.buffer(9) for r in _h['ramps'] for g in _ls(r['l'] if isinstance(r,dict) else r)]
_F2+=[_Pt(p['x'],p['y']).buffer(21) for p in W['pois'] if any(z in p['n'] for z in _YA)]+[_Pt(p[1],p[2]).buffer(7) for p in W['pts'] if p[0] in('bus','pylon','mast','trough','minibus','coach')]
_F2=[g for g in _F2 if not g.is_empty];_FT2=_T(_F2);_ok1=okay
_RM=[r['l'].buffer(r['w']/2+.6) for r in W['roads'] if r['c'] in('mw','ramp','hw','ped','path','steps','ghost') ];_RM+=[r['l'].buffer(r['w']/2+.3) for r in W['roads'] if r['c'] in('alley','trail') and not r.get('tn')];_RMT=_T(_RM)
def rect(x,y,tx,ty,nx,ny,a,b): return _P([(x+tx*u*a/2+nx*v*b/2,y+ty*u*a/2+ny*v*b/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
def okay(x,y,tx,ty,nx,ny,a,b):
    p=rect(x,y,tx,ty,nx,ny,a,b);return _ok1(x,y,tx,ty,nx,ny,a,b) and not len(_FT2.query(p,predicate='intersects')) and (max(a,b)>40 or not len(_RMT.query(p,predicate='intersects')))
_UB=[b['g'].buffer(1) for b in W['blds'] if b['k']!='shed']+[g.buffer(5) for r in W['rails'] for q in(r.get('tn') or []) if hasattr(q,'length') for g in _ls(q)]+[g.buffer(4) for g in _ls(_WA)]+[_h['l'].buffer(_h['w']/2+4)];_UT=_T(_UB)
def hall(x,y,tx,ty,nx,ny,a,b):                  # room for an underground hall of 34 x 34 m under a park or a street, not under houses, water or a tunnel
    for f in(b/2+17,b/2+9,0):
        for s in(0,-10,10,-20,20):
            cx,cy=x+nx*f+tx*s,y+ny*f+ty*s
            if not len(_UT.query(rect(cx,cy,tx,ty,nx,ny,34,34),predicate='intersects')): return(round(cx,1),round(cy,1))
