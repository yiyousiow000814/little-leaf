"""Match 11064's beds and hedges to the new flat site.
Called by village_survey.py. Rebuild the vertex files alone by running this script.
"""
import struct
import numpy as np
from bank_cover import T, base, foundations, lift, chunk

DIR = T / "places"
PAGE = "9_11.bin"
ORIGIN = np.array([6915, 8451])


def local(x, z):
    # 11063 frontage; +u points towards 11064 and +d into the rear allotment.
    x, z = x-7359.19, z-8639.49
    return -.66253066*x+.74903476*z, .74903476*x+.66253066*z


def field(x, z, values):
    i, j = x.astype(int), z.astype(int)
    a, b = x-i, z-j
    return ((1-b)*((1-a)*values[j,i]+a*values[j,i+1]) +
            b*((1-a)*values[j+1,i]+a*values[j+1,i+1]))


def pad(x,z,target):
    u, d = local(x,z)
    # The previous pad stopped in the middle of the vegetable rows.
    # Follow all three hedges, easing only outside them towards the fields.
    distance = np.hypot(np.maximum(abs(u-17.6)-10.4, 0), np.maximum(d-25.2, 0))
    t = np.clip(distance/8, 0, 1)
    s = np.clip((d-7)/5, 0, 1)
    blend = (1-t*t*(3-2*t))*s*s*(3-2*s)
    # Use the unchanged primary apron in front of the extension. Keep the
    # kitchen and the east return of 11063 on their own higher site.
    grade = 67.055+.006*np.maximum(d-12, 0)
    a = np.clip((8.9-u)/1.4,0,1)
    grade += .17*a
    target += (grade-target)*blend



    # 11059: there is only a narrow green strip between two graded plots.
    # Remove isolated metre-grid spikes without moving the sidewalk or apron.
    r = -.8426924*(x-7405.74)+.5383953*(z-8596.4)
    q = .5383953*(x-7405.74)+.8426924*(z-8596.4)
    sel = (r>5.7)&(r<8.66)&(q>.52)&(q<11.7)
    cross = np.clip((r[sel]-6.16)/2.42,0,1)
    high = np.interp(q[sel],[.52,1,2,3,5,11.7],[69.9,70.08,70.57,70.88,71.095,71.095])
    target[sel] = 70.305+(high-70.305)*cross*cross*(3-2*cross)


def level_beds(offset, v, terrain):
    # The authored beds were draped over a steep slope. Set each soil
    # surface flat and translate complete edging boards and rooted plants.
    boards = [291693,292269,292845,293421,293997,294573,296010]
    leaves = [665781,666645,668589,669453,671397,673341,674205]
    for i,(start,count) in enumerate(zip(leaves,[864,1944,864,1944,1944,864,6240])):
        flowers = i == 6
        scale, n = (.8,8) if flowers else (.85,6)
        lo = boards[i] if offset==21237359 else start
        part = v[lo:lo+(n*12+(2*n+2)*36 if offset==21237359 else count)]
        x,z = (part[:,[0,2]].max(0)+part[:,[0,2]].min(0))/2
        h = field(x-6915,z-8451,terrain)
        if offset==21237359:
            part[:12*n,1] = h+.136*scale
            for j,box in enumerate(part[12*n:].reshape(-1,36,3)):
                box[:,1] += h+scale*(.021 if j% (n+1)<n else .017)-(box[:,1].max()+box[:,1].min())/2
        else:
            cursor = 0
            for j in range(32 if flowers else 18):
                size = 195 if flowers else 168 if count==1944 and (j%2) else 48
                plant = part[cursor:cursor+size]
                plant[:,1] += h+.122*scale-plant[0,1]
                cursor += size
            assert cursor == len(part)
    if offset==21237359:
        for a,b in [(295149,296010),(296754,297918)]:
            obj = v[a:b]
            foot = field(obj[:,0]-6915,obj[:,2]-8451,terrain)
            if b == 297918:
                # The barrow rests on one wheel and two steel feet. Its
                # downhill tyre must meet grade before shortening the struts.
                u,_ = local(obj[:,0],obj[:,2])
                wheel = u<23.57
                obj[:,1] -= (obj[:,1]-foot)[wheel].min()+.008
                legs = (~wheel)&(obj[:,1]<foot+.26)
                obj[legs,1] = np.maximum(obj[legs,1],foot[legs]-.015)
            else:
                obj[:,1] -= (obj[:,1]-foot).min()+.012


def replant():
    terrain = base(9,11)+lift(PAGE, foundations())
    with (T.parent/"wheat/village.bin").open("rb") as fp:
        old = np.frombuffer(chunk(fp),"<f4").reshape(625,673)
        for offset in [11943514,21237359]:
            fp.seek(offset)
            v = np.frombuffer(chunk(fp),"<f4").reshape(-1,3).astype(float)
            x,y,z = v.T
            u,d = local(x,z)
            keep = (u>7.8)&(u<27.5)&(d>2)&(d<25)
            # Also seat the grocery hedge where the new yard cut crosses it.
            if offset==11943514:
                r = -.8426924*(x-7405.74)+.5383953*(z-8596.4)
                q = .5383953*(x-7405.74)+.8426924*(z-8596.4)
                keep |= (r>5.0)&(r<9)&(q>1)&(q<21)
            sel = np.flatnonzero(keep)
            new = field(x[sel]-ORIGIN[0],z[sel]-ORIGIN[1],terrain)
            delta = new-field(x[sel]-7050,z[sel]-8286,old)
            # Keep assembled furniture rigid when moving to the new ground.
            saved = v.copy()
            y[sel] += delta
            spans = [(291693,297918)] if offset==21237359 else [(665781,680445)]
            for lo,hi in spans:
                assert np.all(keep[lo:hi])
                v[lo:hi] = saved[lo:hi]
            level_beds(offset,v,terrain)
            # No changes to draw counts or vertex addresses used by the gate cuts.
            with (DIR/f"mai_beds_{offset}.bin").open("wb") as dest:
                dest.write(struct.pack("<I",len(v)))
                for run in np.split(sel,np.where(np.diff(sel)!=1)[0]+1):
                    dest.write(struct.pack("<II",int(run[0]),len(run)))
                    dest.write(y[run].astype("<f4").tobytes())
            print(offset, len(sel), delta.min(), delta.max())


if __name__ == "__main__":
    replant()
