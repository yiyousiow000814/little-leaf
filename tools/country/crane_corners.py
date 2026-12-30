"""#740: one surveyed barn and four tapered corner lookouts, using the original roof meshes."""
import json
import math
import subprocess
import numpy as np

from flight_clearance import GAME, PLACES, dw, encode

TOWERS = {209, 210, 211, 212}
BARN = 13732
STONE, WHITE, WOOD = 'a59a86', 'fbfaf6', '39405a'


def rows(area, ids):
    folder = GAME / 'town' / area
    for n, stream in enumerate(json.loads((folder/'houses.json').read_bytes())['streams']):
        path = folder/f'houses{n:02d}.bin'
        with path.open('rb') as f:
            for mat, owner in stream:
                addr = path.relative_to(GAME).as_posix(), f.tell()
                if owner not in ids:
                    for _ in range(4):
                        f.seek(int.from_bytes(f.read(8)[4:], 'little'), 1)
                    continue
                data = np.concatenate([np.frombuffer(dw.packet(f), '<f4').reshape(-1, 3, m)
                                       for m in (3, 3, 4)], axis=2)
                assert not dw.packet(f)
                yield owner, mat, addr, data


class Shell:
    def __init__(self, design):
        self.h = design
        place = design['位置']
        self.a, self.b = place['往右']
        x, z = place['门面正中']
        self.origin = np.array([x, place['一楼地板海拔'], z])
        self.rot = np.array([[self.a, 0, self.b], [self.b, 0, -self.a], [0, 1, 0]])
        self.body = []

    def quad(self, corners, color):
        xyz = np.array(corners) @ self.rot + self.origin
        normal = np.cross(xyz[1] - xyz[0], xyz[2] - xyz[0])
        normal /= np.linalg.norm(normal)
        rgba = np.array([*bytes.fromhex(color[-6:]), 255]) / 255
        self.body.extend(np.column_stack([xyz, np.tile(np.r_[normal, rgba], (4,1))])[[[0,2,1],[0,3,2]]])

    def box(self, rect, low, high, color):
        a, b, c, d = rect
        pts = [[x,y,z] for z in (low,high) for x,y in [(a,b),(c,b),(c,d),(a,d)]]
        for ids in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.quad([pts[i] for i in ids], color)

    def ring(self, low, high, r, s, color, u=0, v=4.5, n=28, gap=False):
        for j in range(n):
            a, b = (2*j-1)*math.pi/n, (2*j+1)*math.pi/n
            if gap and j == 0:
                continue
            def point(angle, radius, h):
                x = radius*math.sin(angle)
                if gap and abs(x) < .5 and math.cos(angle) > 0:
                    x = math.copysign(.5, x)
                return (u+x, v-radius*math.cos(angle), h)
            self.quad([point(a,r,low),point(b,r,low),point(b,s,high),point(a,s,high)], color)

    def tower(self, roof):
        base, deck, *parts = self.h['外面的东西']
        radius, top = base['下半径'], deck['底']
        foot = parts[-1]['范围'].copy()
        if self.h['编号'] == 210:
            foot[0], foot[1] = -5.55, -.38
        self.box(foot, -.50, -.02, STONE)
        self.ring(-.02,.48,radius+.036,radius+.036,STONE,gap=True)
        self.ring(.48,2.15,radius+.015,radius+.015,WHITE,gap=True)
        self.ring(2.15,3.5,radius+.015,radius+.015,WHITE)
        narrow = radius+(base['上半径']-radius)*(top-3.5)/base['高']
        self.ring(3.5,top-.20,radius+.015,narrow,WHITE)
        self.ring(top-.20,top-.14,narrow,deck['半径'],STONE)
        self.ring(top-.14,top,deck['半径'],deck['半径'],WOOD)
        self.ring(top,top,deck['半径'],self.h['体量'][1]['范围'][2],STONE)
        for i in range(base['窗数']):
            t = (i+1)/(base['窗数']+1)
            angle = round(t*base['窗转几圈']*28)*math.tau/28
            h = 3.5+(top-3.7)*t
            def light(x, z, inset):
                r = (radius+.015+(narrow-radius-.015)*(h+z-3.5)/(top-3.7))*math.cos(math.pi/28)+inset
                return (r*math.sin(angle)+x*math.cos(angle),4.5-r*math.cos(angle)+x*math.sin(angle),h+z)
            for w,l,z,c in [(.22,.48,.02,WOOD),(.17,.41,.04,'86a9b4'),(.022,.44,.055,WOOD)]:
                self.quad([light(x,y,z) for x,y in [(-w,-l),(w,-l),(w,l),(-w,l)]],c)
        for p in parts[:6]:
            self.ring(top,top+p['高'],p['半径'],p['半径'],p['料'],p['u'],p['v'],10)
        for i in range(14):
            angle = i*math.tau/14
            r = deck['半径']-.13
            self.ring(top,top+.95,.037,.037,WOOD,r*math.sin(angle),4.5-r*math.cos(angle),8)
        for h in [.42,.88]:
            for delta in [-.04,.04]:
                self.ring(top+h,top+h+.065,r+delta,r+delta,WOOD)
            self.ring(top+h+.065,top+h+.065,r+.04,r-.04,WOOD)
        gate = self.h['里面'][0]['门'][0]
        v = gate['在']
        for x in (-.55,.55):
            self.box([x-.05,v-.1,x+.05,v+.14],0,2.28,WOOD)
        self.box([-.5,v-.1,.5,v+.14],2.15,2.28,WOOD)
        # Preserve complete eaves, rafters and roof tile faces. Old roofs used the
        # rounded-up storey datum even where the interior deck was fractional.
        correction = {209:.05, 210:.01, 211:-.59, 212:-.27}[self.h['编号']]
        crown = roof[roof[:,:,1].min(1)+correction>self.origin[1]+top+2.30].copy()
        crown[:,:,1] += correction
        self.body.extend(crown)
        shell, self.body = self.body, []
        centre = self.origin+self.rot[1]*v
        self.box([-.485,v+.055,.485,v+.12],.021,2.13,gate['颜色'])
        for y in (.21,1.92):
            self.box([-.46,v+.032,.46,v+.055],y,y+.09,WOOD)
        self.box([.32,v-.02,.39,v+.055],.96,1.02,'cba252')
        # Negative indices are fixed, positive indices are moving leaves.
        return shell, [str(self.h['编号']), *centre.tolist(), self.a,self.b,1.,2.15,0]

    def barn(self, roof):
        self.body.extend(roof)
        for p in self.h['外面的东西']:
            if '范围' in p:
                self.box(p['范围'],p['底'],p['底']+p['高'],p['料'])
        for face in 'SNWE':
            width = 5.05 if face in 'SN' else 3.8
            def block(a,b,low,high,color,depth=.015):
                rect = {'S':[a,-depth,b,.02], 'N':[a,7.58,b,7.6+depth],
                        'W':[-5.05-depth,3.8+a,-5.03,3.8+b], 'E':[5.03,3.8+a,5.05+depth,3.8+b]}
                self.box(rect[face],low,high,color)
            spans = [(-width,-1.2),(1.2,width)] if face=='S' else [(-width,width)]
            if face=='S':
                block(-1.2,1.2,2.5,3.20,'ebe6da')
            openings = sorted(win['中']-(3.8 if face in 'WE' else 0)
                              for win in self.h['里面'][0]['窗'] if win['面']==face)
            for a,b in spans:
                block(a,b,-.05,.45,STONE,.04)
                block(a,b,.45,1.7,'ebe6da')
                block(a,b,2.4,3.2,'ebe6da')
                for x in openings:
                    if a < x < b:
                        block(a,x-.6,1.7,2.4,'ebe6da')
                        a=x+.6
                block(a,b,1.7,2.4,'ebe6da')
            for win in self.h['里面'][0]['窗']:
                if win['面']!=face:
                    continue
                x = win['中']-(3.8 if face in 'WE' else 0)
                for j in range(-3,4):
                    u = x+.194*j
                    block(u-.018,u+.018,1.68,2.42,WOOD,.08)
                for y in [1.64,2.4]:
                    block(x-.65,x+.65,y,y+.06,WOOD,.095)


def bake():
    data = subprocess.check_output(['git','-c','gc.auto=0','show',
        '4e1b9fef:docs/design/world/codex/白鹤城/房子设计/大房子/大房子.json'])
    houses = {h['编号']:h for h in json.loads(data)}
    # Moving entry keys include the region and original gate index.
    with (PLACES/'entries/crane.bin').open('rb') as f:
        gates = json.loads(f.read(int.from_bytes(f.read(4),'little')))[0]
    leaves, patches = gates[:4], {}
    for key,mat,addr,q in rows('crane',TOWERS|{BARN}):
        if key==BARN:
            if mat=='Roofs':
                barn = Shell(houses[key])
                barn.barn(q)
            continue
        parts = []
        patches[addr] = ([],parts)
        if mat=='Walls':
            home = Shell(houses[key])
            shell, gate = home.tower(q)
            assert gates[len(leaves)][0]==str(key)
            parts.extend([(-1,np.asarray(shell,'<f4')), (len(leaves), np.asarray(home.body,'<f4'))])
            leaves.append(gate)
    # The source atlas retained cedar's entry for the duplicated record.
    for key,mat,addr,q in rows('cedar',{BARN}):
        patches[addr] = ([],[(-1,np.asarray(barn.body,'<f4'))] if addr[1]==2225549 else [])
    assert len(patches)==24 and len(leaves)==8
    # The pebble street ends 0.437 m above the baked gate threshold.
    # Continue through the open arch, then step down the bank to the two stores.
    gateway = Shell({'位置':{'门面正中':[25388.86,11886.37], '往右':[-.2511,-.968], '一楼地板海拔':12.3}})
    for key,mat,addr,q in rows('crane',{16542}):
        if mat!='Walls':
            continue
        gateway.body.extend(q)
        gateway.box([-1.20,1.895,.91,3.28], -.35, .41, STONE)
        for i in range(13):
            a = 3.28+.27*i
            gateway.box([-1.20,a,.91,a+.27], .41-.167*(i+5), .41-.167*(i+1), STONE)
        patches[addr] = ([],[(-1,np.asarray(gateway.body,'<f4'))])
    (PLACES/'crane_corners.bin').write_bytes(encode(leaves,patches))


if __name__=='__main__':
    bake()
