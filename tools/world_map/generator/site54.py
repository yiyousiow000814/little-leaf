import pickle,math,time,collections,sys,json,random
import numpy as np
from PIL import Image,ImageDraw
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
sys.path.insert(0,'/tmp/h');from pavespec import R as RG
C=[(n,*r['中心'],r['半径']) for n,r in RG.items() if r['中心']]
def reg(p):
    m=min((math.dist(p,(x,y))/q,n) for n,x,y,q in C);return m[1] if m[0]<1.15 else '村子和野外'
t0=time.time();W=pickle.load(open('/tmp/bt/w50.pkl','rb'));new,un,T=pickle.load(open('/tmp/bt/all50.pkl','rb'))
Wd,Hd=14004,8802;im=Image.new('L',(Wd,Hd),9);d=ImageDraw.Draw(im)
def poly(g): return [g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def put(g,v):
    for q in poly(g):
        if q.area<4: continue
        if len(q.interiors):
            x0,y0,x1,y1=[int(z//2) for z in q.bounds];m=Image.new('1',(x1-x0+2,y1-y0+2),0);e=ImageDraw.Draw(m);e.polygon([(x/2-x0,y/2-y0) for x,y in q.exterior.coords],fill=1)
            for r in q.interiors: e.polygon([(x/2-x0,y/2-y0) for x,y in r.coords],fill=0)
            im.paste(v,(x0,y0),m)
        else: d.polygon([(x/2,y/2) for x,y in q.exterior.coords],fill=v)
FIELD={'farm','wheat','veg','fallow','bean','hayfield','swath','graze','pasture','paddy','paddyg','paddyw','longgrass','flower','terr1'}
PARK={'park','green','lawn','plaza','grass_p','pitch','court_s','schoolyard','glade','meadow'}
OPEN={'court','court_d','urban','gravelc','snowlot','sandlot','sandp','turfgrass','cloud'}
DENY={'asphalt','saltcrust','shellsq','water','pond','canalw','moat','yard','garden','jgarden','parking','deck','platform','quay','pier','solarfield','dumpyard','piste','paddyx','brine1','brine2','brine3','saltflat','saltrim','reef','shoal','shingle','quarry','quarry2','reedbed','mist','oasis','teab','terrace','fr_apple','fr_cherry','fr_pear','fr_peach','fr_coco','vine','date1','date2','date3','bund','knoll','swale'}
for a in W['areas']:
    k=a['k'];v=2 if k in PARK else 3 if k in FIELD else 4 if k in OPEN else 0 if k in DENY else None
    if v is not None: put(a['g'],v)
for b in W['blds']: put(b['g'].buffer(1.6,join_style=2),0)
for a in W['surf']['m'].values():
    for g in a: put(g,0)
for k in('w','f'):
    for g in W['surf'][k]: put(g,0)
for r in W['rails']+W['roads']:
    if r.get('tn'): continue
    w=8 if r in W['rails'][:0] else (r.get('w') or 8)
for r in W['rails']:
    if not r.get('tn'): d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=6)
for h in W['hwy'][:1] if isinstance(W['hwy'],list) else []: pass
for r in W['roads']:
    if r['c'] in('hw','ramp','mw','rural','main','street','lane'): d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=max(1,int(r['w']/2+1)))
for r in W['roads']:
    if r['c']=='ghost': d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=15)
for b in W['blds']:
    if b['k'] in('tower','wheel','lighthouse','temple'): put(b['g'].buffer(15),0)
for t_ in W['pts']:
    if t_[0]=='skytower': d.ellipse([(t_[1]-42)/2,(t_[2]-42)/2,(t_[1]+42)/2,(t_[2]+42)/2],fill=0)
for m in W['marks']: d.ellipse([(m['x']-m.get('r',34))/2,(m['y']-m.get('r',34))/2,(m['x']+m.get('r',34))/2,(m['y']+m.get('r',34))/2],fill=0)
try:
    L=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png'),dtype=np.float32)/50-200
except Exception as e: print(e);L=None
R=np.asarray(im).copy()
if L is not None: sea=np.kron(L<.6,np.ones((3,3),bool))[:Hd,:Wd];R[:sea.shape[0],:sea.shape[1]][sea]=0
np.save('/tmp/x/junk2.npy',R);print('raster',round(time.time()-t0),[(v,int((R==v).sum()*4/1e4)) for v in(0,2,3,4,9)])

# second raster: where a garage may lie UNDER the ground (parks, squares, courts, footpaths; never under houses, streets, water, rails)
im=Image.new('L',(Wd,Hd),0);d=ImageDraw.Draw(im)
for a in W['areas']:
    if a['k'] in PARK|{'pkwalk','court','court_d','plaza','urban','walk','playground','pkisle','mossbed'}: put(a['g'],1)
for a in W['areas']:
    if a['k'] in('water','pond','canalw','moat','mist','quarry'): put(a['g'],0)
for b in W['blds']: put(b['g'].buffer(1.6,join_style=2),0)
for a in W['surf']['m'].values():
    for g in a: put(g,0)
for r in W['rails']: d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=7)
for m in W['marks']: q=m.get('r',34);d.ellipse([(m['x']-q)/2,(m['y']-q)/2,(m['x']+q)/2,(m['y']+q)/2],fill=0)
for r in W['roads']:
    if r['c']=='ghost': d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=15)
np.save('/tmp/x/junk1.npy',np.asarray(im));print('ug',round(time.time()-t0))
# third: plain houses may give way
R3=R.copy();im=Image.fromarray(R3);d=ImageDraw.Draw(im);OK={'machiya','house','stone','cabin','adobe','chalet','hut','shed','tower_b','shop_b'};pp=cKDTree([(p['x'],p['y']) for p in W['pois']])
for i,b in enumerate(W['blds']):
    c=b['g'].centroid
    if b['k'] in OK and not b.get('who') and b['g'].area<230 and pp.query((c.x,c.y))[0]>16: put(b['g'].buffer(1.6,join_style=2),50)
for a in W['areas']:
    if a['k'] in('yard','garden','jgarden'): put(a['g'],50) if a['g'].area<900 else None
for b in W['blds']:
    c=b['g'].centroid
    if not(b['k'] in OK and not b.get('who') and b['g'].area<230 and pp.query((c.x,c.y))[0]>16): put(b['g'].buffer(1.6,join_style=2),0)
for a in W['surf']['m'].values():
    for g in a: put(g,0)
for g in W['surf']['w']: put(g,0)
for r in W['rails']: d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=6)
for r in W['roads']:
    if r['c']=='ghost': d.line([(z[0]/2,z[1]/2) for z in r['l'].coords],fill=0,width=15)
for b in W['blds']:
    if b['k'] in('tower','wheel','lighthouse','temple'): put(b['g'].buffer(15),0)
for t_ in W['pts']:
    if t_[0]=='skytower': d.ellipse([(t_[1]-42)/2,(t_[2]-42)/2,(t_[1]+42)/2,(t_[2]+42)/2],fill=0)
np.save('/tmp/bt/re54.npy',np.asarray(im));print('re',round(time.time()-t0))
