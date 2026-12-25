"""Test the register's four projected silhouettes against the shipped Godot frame bank."""
from pathlib import Path
import io,struct,math,csv
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Review'
raw=(root/'Art/Original/daybook.frames').read_bytes()
start=raw.index(b'\x89PNG\r\n\x1a\n')
end=raw.index(b'IEND\xaeB\x60\x82',start)+8
(out/'DaybookOrig0.png').write_bytes(raw[start:end])
original=np.asarray(Image.open(io.BytesIO(raw[start:end])))[:,:,3]>127
assert original.shape==(576,624)
with (out/'Motion.csv').open() as f:
    rows=[(int(t),key,tuple(map(float,v))) for t,s,key,*v in csv.reader(f) if key in ('bell','guestArmL') and int(s)==10]
bell={t:v for t,key,v in rows if key=='bell'}
arms={t:v for t,key,v in rows if key=='guestArmL'}
x,y,z=max(bell.values(),key=lambda v:v[2])[:3]
x-=6.5
y-=4.5
for i,part in enumerate(raw[end:].split(b'daybook/t')[1:5]):
    assert part.startswith(str(i).encode())
    bx,by=struct.unpack_from('<ff',part,part.index(b'bell')+8)
    u,v=[(y,-x),(x,y),(-y,x),(-x,-y)][i]
    assert math.hypot(156+156*(u-v)-bx,208+78*(u+v)-156*math.sqrt(1.5)*z-by)<.1
for t,b in bell.items():
    if b[2]>.829: continue
    x,y,z,yaw,pitch,scale,show,length=arms[t]
    pitch,yaw=map(math.radians,(pitch,yaw))
    paw=(x+.16*length*math.sin(pitch)*math.cos(yaw),y+.16*length*math.sin(pitch)*math.sin(yaw),z-.16*length*math.cos(pitch))
    assert math.dist(paw,(b[0],b[1],b[2]+.055))<.012,(t,paw,b)
for label in ('Before','After'):
    frame=out/('Daybook-'+label+'.png')
    if label=='Before' and not frame.exists():continue
    alpha=np.asarray(Image.open(frame))[:,:,3]>127
    mask=alpha.reshape(576,2,624,2).mean((1,3))>.5
    scores=[]
    for i in range(4):
        tile=np.s_[i//2*288:i//2*288+288,i%2*312:i%2*312+312]
        a,b=original[tile],mask[tile]
        scores.append(np.sum(a&b)/np.sum(a|b))
    print(label,'silhouette IoU at alpha 0.5',*[round(float(v),4) for v in scores])
    if label=='After':assert min(scores)>.97
print('PASS bell anchors, pressing paw centre and 4 projected outlines')

# Compare the exact same locations across all three versions. No per-image alignment.
if (out/'Daybook-V4.png').is_file():
    def samples(name):
        rgba=np.asarray(Image.open(out/name),dtype=float)
        assert rgba.shape==(1152,1248,4)
        return rgba.reshape(576,2,624,2,4).mean((1,3))
    reference=np.asarray(Image.open(io.BytesIO(raw[start:end])),dtype=float)
    previous=samples('Daybook-V4.png')
    current=samples('Daybook-After.png')
    mask=original&(previous[:,:,3]>127)&(current[:,:,3]>127)
    assert mask.sum()>.9*original.sum()
    before,after=[np.abs(render[mask,:3]-reference[mask,:3]).mean() for render in (previous,current)]
    print(f'{mask.sum()} common pixels. RGB MAE (0..255) {before:.3f} -> {after:.3f}, reduction {100*(1-after/before):.2f}%')
    assert after<before*.5
