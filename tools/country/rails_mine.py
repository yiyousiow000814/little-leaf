"""Cable incline 121. Bake only this one archive page with rails.py --mine-only.

The map author requested a constant grade with <= 1.5 m cut. Keep the surveyed
mountainside line until the actual game elevation allows the straight profile.
"""
import io
import json
from pathlib import Path
import struct
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

WORLD = Path(__file__).resolve().parents[2]/'game/terrain'
ENDPOINTS = np.array([[13981.,5245.],[13815.,5261.]])
BREAKS = ((42.,45.75),(104.25,114.))
GAUGE = .90
RUST = '73574a'
UP = np.array([0.,0.,1.])


def packet(f):
    n,m = struct.unpack('<II',f.read(8))
    data = zlib.decompress(f.read(m))
    assert len(data)==n
    return np.frombuffer(data,'<f4')


class Land:
    def __init__(self):
        with (WORLD/'atlas/full.bin').open('rb') as f:
            self.base = packet(f).reshape(2934,4668)
        self.pages = {}
        for i in (17,18):
            with (WORLD/'atlas'/f'{i}_6.bin').open('rb') as f:
                self.pages[i] = packet(f).copy()
        # Absolute corrections on the same metre grid, in world.gd order.
        for p in ['rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade',
                  'terraces/soil','rooms/sill_grade']:
            with (WORLD/(p+'.bin')).open('rb') as f:
                while page := f.read(16):
                    n = struct.unpack('<I',f.read(4))[0]
                    name = page.rstrip(b'\0').decode()
                    if name not in ('17_6.bin','18_6.bin'):
                        f.seek(n*8,1)
                        continue
                    values = np.frombuffer(f.read(n*8),'u4,f4')
                    self.pages[int(name[:2])][values['f0']] = values['f1']

    def __call__(self,points):
        p = np.asarray(points)[:,:2]-3.
        result = map_coordinates(self.base,p.T[::-1]/6.,order=1)
        for i,delta in self.pages.items():
            ids = (p[:,0]//768)==i
            uv = p[ids]-[i*768,6*768]
            result[ids] += map_coordinates(delta.reshape(769,769),uv.T[::-1],order=1)
        return result


def survey(points,folder):
    assert np.allclose(points[[0,-1]],ENDPOINTS,rtol=0.,atol=.01)
    land = Land()
    chord = np.linspace(*ENDPOINTS,3337)
    with Image.open(Path(folder)/'高度图_16位.png') as f:
        dem = np.asarray(f,dtype=float)/50.-200.
    def height(q):
        return map_coordinates(dem,q.T[::-1]/6.-.5,order=1)
    def profile(h):
        return np.linspace(h[0],h[-1],len(h))
    game = land(chord)
    design = height(chord)
    grade = profile(game)
    cut = game-grade
    peak = int(np.argmax(cut))
    normal = np.array([-16.,-166.])/np.linalg.norm(ENDPOINTS[1]-ENDPOINTS[0])
    # Never change the DEM in this bake. Switch only after the replacement
    # survey AND the live ground clear the sleepers across their full width.
    clear = all(np.max(land(chord+normal*d)-grade)<.22 for d in [-.83,-.41,0.,.41,.83])
    straight = bool(clear and np.max(design-profile(design))<=1.5)
    report = {
        'feature':121, 'endpoints_xz':ENDPOINTS.tolist(),
        'route':'constant_grade' if straight else 'original_alignment_pending_DEM',
        'permitted_cut_m':1.5,
        'design_max_cut_m':round(float(max(design-profile(design))),3),
        'game_max_cut_m':round(float(cut[peak]),3),
        'game_length_exceeding_limit_m':round(float(np.mean(cut>1.5)*np.linalg.norm(ENDPOINTS[1]-ENDPOINTS[0])),2),
        'map_followup':None if straight else (
            'Straightening the cable incline between the surveyed ends would bury the centre '
            'under a ridge. Please revise the ground corridor or approve the mountain alignment. '
            'No terrain cuts applied. Refresh the atlas before running rails.py --mine-only.'
        ),
        'peak_xz':chord[peak].round(3).tolist(),
        'profile_columns':['east','south','ground_m','endpoint_grade_m','difference_m'],
        'profile':np.column_stack([chord,game,grade,cut])[::24].round(3).tolist(),
        'breaks_along_m':BREAKS, 'gauge_m':GAUGE,
    }
    if straight:
        points = ENDPOINTS.copy()
        elevation = grade[[0,-1]]+.57
    else:
        # The old line was surveyed in 2 cm increments from this same DEM.
        elevation = np.rint((height(points)+200.)*50.)/50.-199.5
    return points,np.column_stack([points,elevation]),land,report


def masks(route):
    for a,b in BREAKS:
        route.draw[(route.x>=a)&(route.x<b)] = False
    route.ties &= route.draw


def section(route,chunk,counts):
    """Narrow, oxidized track with timber stringers instead of mainline ballast."""
    rng = np.random.default_rng(121)
    spans = [(0.,BREAKS[0][0]),(BREAKS[0][1],BREAKS[1][0]),(BREAKS[1][1],route.length)]
    def frame(s):
        p = route.sample(s)
        t = route.sample(s+.12)-route.sample(s-.12)
        t /= np.linalg.norm(t,axis=1)[:,None]
        n = np.column_stack([-t[:,1],t[:,0],np.zeros(len(p))])
        n /= np.linalg.norm(n,axis=1)[:,None]
        return p,t,n,np.cross(t,n)
    for left,right in spans:
        s = np.linspace(left,right,int(np.ceil((right-left)/.5))+1)
        p,t,n,_ = frame(s)
        def sweep(profile,colors):
            last = None
            for j,(offset,h) in enumerate(profile):
                v = p+n*offset+UP*h
                line = np.stack([v[:-1],v[1:]],axis=1)
                if j:
                    chunk.face(last,line,colors[j-1])
                last = line
        for a in (-GAUGE/2,GAUGE/2):
            # Closed flange, web and head. Top centres remain at equal levels.
            shape = [(-.055,-.113),(-.055,-.096),(-.012,-.086),(-.012,-.036),
                     (-.031,-.031),(-.031,0),(.031,0),(.031,-.031),
                     (.012,-.036),(.012,-.086),(.055,-.096),(.055,-.113),(-.055,-.113)]
            sweep([(a+w,h) for w,h in shape],
                  ['583d33','744c3b','604038','523735','684a3b',RUST,
                   '715340','513832','654536','72503d','583d33','4c3531'])
            # Timber longitudinal support and its exposed end grain at the breaks.
            sweep([(a-.094,-.438),(a-.094,-.261),(a+.094,-.261),
                   (a+.094,-.438),(a-.094,-.438)],['624738','866248','74513a','513b31'])
            for i in (0,-1):
                cap = p[i]+n[i]*a
                chunk.instance(0,cap-UP*.348,t[i]*.024,UP*.183,n[i]*.191,'977054')
                chunk.instance(0,cap-UP*.059,t[i]*.017,UP*.113,n[i]*.029,'643928')
        # Equal spacing along actual slope distance, with minor weathering.
        length = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        ties = np.arange(.20,length[-1]-.14,.72)
        stations = np.interp(ties,length,s)
        q,f,v,_ = frame(stations)
        counts['sleepers'] += len(q)
        for point,along,across in zip(q,f,v):
            width = rng.uniform(1.52,1.68)
            # The beams are sheared with grade so that both running rails seat.
            slope = along/np.linalg.norm(along[:2])
            dye = rng.choice(['846448','775741','866953','775949','896949'])
            chunk.instance(0,point-UP*.187,slope*.195,UP*.151,across*width,dye)
            if rng.random()<.18:
                # Split along the end grain, fading before the fastener.
                edge = rng.choice([-.5,.5])*width
                split = point+across*(edge*.87)+slope*rng.uniform(-.05,.05)
                chunk.instance(0,split-UP*.110,slope*.014,UP*.005,across*.19,'4a372e')
            for side in (-1,1):
                spike = point+across*(side*.539)
                chunk.instance(0,spike-UP*.098,slope*.054,UP*.037,across*.047,'543527')
        # Cap beams carried by paired legs sunk into the actual ground.
        stations = np.linspace(left+.27,right-.27,int(np.ceil((right-left)/2.65))+1)
        posts,forward,side,_ = frame(stations)
        foot = posts[:,None,:]+side[:,None,:]*np.array([-.49,.49])[None,:,None]
        top = foot.copy()
        top[:,:,2] -= .555
        foot[:,:,2] = route.mine_land(foot.reshape(-1,3)).reshape(-1,2)-.24
        for i,pos in enumerate(posts):
            chunk.instance(0,pos-UP*.503,forward[i]*.215,UP*.155,side[i]*1.36,'6f4e3f')
            for k in (0,1):
                if top[i,k,2]>foot[i,k,2]+.04:
                    chunk.rod(foot[i,k],top[i,k],.167,'694936',True)
                    counts['mine_posts']+=1
                if top[i,k,2]-foot[i,k,2]>.91:
                    chunk.rod(foot[i,k]+UP*.16,top[i,1-k]-UP*.08,.092,'79573f',True)
        # A few seized return rollers remain, but no overhead gear or signals.
        for i in range(4,len(q),9):
            axle = q[i]-UP*.046
            chunk.rod(axle-v[i]*.18,axle+v[i]*.18,.103,'5e4033')
            for sign in (-1.,1.):
                bearing = axle+v[i]*sign*.166
                chunk.instance(0,bearing-UP*.029,f[i]*.095,UP*.128,v[i]*.054,'7d4730')
    # Fallen fragments at the two washed-out gaps. Rest both ends on the
    # sampled ground, never continue a running rail through a missing section.
    for a,b in BREAKS:
        sites = np.array([a+.42,a+.97,b-.52])
        q,f,v,_ = frame(sites)
        for j,(mid,along,across) in enumerate(zip(q,f,v)):
            shift = [-.27,.39,-.14][j]
            delta = across*[.51,.32,.57][j]+along*[.16,-.24,.09][j]
            beam = mid+across*shift+np.array([-delta,delta])
            beam[:,2] = route.mine_land(beam)+.035
            chunk.rod(*beam,.126,'746052',True)
            washer = beam[0]*.66+beam[1]*.34
            chunk.rod(washer+UP*.01,washer+UP*.097,.042,'543930')
    counts['mine_breaks'] += len(BREAKS)
    return chunk


def update_page(target,chunk):
    """Repack a single page without rewriting unrelated railway geometries."""
    manifest = target/'lines.json'
    pages = json.loads(manifest.read_bytes())
    matches = [i for i,p in enumerate(pages) if abs(p[0]-13900)<88 and abs(p[2]-5253)<55]
    assert len(matches)==1,matches
    i = matches[0]
    _,_,_,archive,offset,old_size,_ = pages[i]
    path = target/f'line_{archive:02d}.bin'
    data = path.read_bytes()
    new = io.BytesIO()
    _,size,raw_size = chunk.write(new)
    packed = data[:offset]+new.getvalue()+data[offset+old_size:]
    pages[i] = [*chunk.center[[0,2,1]].tolist(),archive,offset,size,raw_size]
    for p in pages:
        if p[3]==archive and p[4]>offset:
            p[4] += size-old_size
    path.write_bytes(packed)
    manifest.write_text(json.dumps(pages,separators=(',',':')),encoding='utf8')
