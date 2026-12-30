"""Lower only the earth under 11740's five original stone treads."""
import struct
from places import ROOT, OUT, read
atlas=ROOT/"terrain/atlas"
with (atlas/'full.bin').open('rb') as f:
    dem=read(f).reshape(2934,4668)
with (atlas/'9_6.bin').open('rb') as f:
    lifts=read(f).reshape(769,769)
changes=[]
for z in range(4946,4951):
    for x in range(7680,7684):
        u=.096602*(x-7679.5293)-.995323*(z-4947.6927)
        v=.995323*(x-7679.5293)+.096602*(z-4947.6927)
        if not (.12<v<3.1 and abs(u)<1.72):
            continue
        # x=7683 is a shared vertex; the outer edge is already below the run.
        i,j=x-6915,z-4611
        a,b=(x-3)%6/6,(z-3)%6/6
        c,r=(x-3)//6,(z-3)//6
        h=(1-b)*((1-a)*dem[r,c]+a*dem[r,c+1])+b*((1-a)*dem[r+1,c]+a*dem[r+1,c+1])
        old=h+lifts[j,i]
        new=min(old,max(84.52,85.492-.59*v))
        if new < old-.005:
            print(x,z,'%.3f %.3f %.3f'%(old,new,new-old),sep=',')
            changes.append((j*769+i,new-h))
with (OUT/'qiaotou_grade.bin').open('wb') as f:
    f.write(struct.pack('<16sI',b'9_6.bin',len(changes)))
    for pair in changes:
        f.write(struct.pack('<If',*pair))
