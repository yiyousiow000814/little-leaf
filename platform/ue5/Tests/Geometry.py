"""Verify the serialized geometry and all C++ review transforms without Unreal Editor."""
import json, csv, struct, math, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for file,entry in json.loads((root/'Art/Sources.json').read_text())['assets'].items():
    if file=='Glaze.txt':continue  # the palette is a text extract, newline styles vary
    assert hashlib.sha256((root/'Art/Original'/file).read_bytes()).hexdigest()==entry['sha256'],file
data=(root/'Content/Leaf/Cafe.llm').read_bytes()
magic,n=struct.unpack_from('<4sI',data)
assert magic==b'LLM1' and n==116
offset=8
parts={}
triangles=0
for part in range(n):
    name,v,m=struct.unpack_from('<24sII',data,offset)
    offset+=32
    name=name.rstrip(b'\0').decode()
    assert 0<v<500000 and 0<m<2000000 and not m%3 and name not in parts
    verts=[]
    for x,y,z,a,b,c,r,g,blue in struct.iter_unpack('<6f3B',data[offset:offset+v*27]):
        assert all(map(math.isfinite,(x,y,z))) and abs(a*a+b*b+c*c-1)<.001
        verts.append((x,y,z))
    offset+=v*27
    ix=struct.unpack_from(f'<{m}I',data,offset)
    offset+=4*m
    assert max(ix)<v
    triangles+=m//3
    parts[name]=verts
    if name=="kitchen":kitchenFaces=[[verts[j] for j in ix[i:i+3]] for i in range(0,m,3)]
assert offset==len(data)
assert min(z for x,y,z in parts['lid'])>0
def marker(x,y):return any(abs(x-i)<50.1 and abs(y-j)<50.1 for i,j in ((850,250),))
assert max(z for x,y,z in parts['floor'] if marker(x,y))<=1.71
assert max(z for x,y,z in parts['floor'] if not marker(x,y))<=.201  # 2 mm wood grain
assert tuple(max(axis) for axis in zip(*parts['floor']))[:2]==(1200,900)
# The cap rail and brass door strips stand proud of the 26 cm wall core.
assert max(y for x,y,z in parts['rear'])<=2
assert max(x for x,y,z in parts['west'])<=2.86
# Check the actual opening and the highest visible ear, not just the guest root.
lintel=min(z for x,y,z in parts['west'] if 490<y<610 and z>230)
assert lintel>236
frames={}
stages={}
contact=[]
radius=max(math.hypot(x,y) for x,y,z in parts['plate'])/100
assert .34 < radius < .35
def distance_to_rim(arm_name,arm,plate):
    x,y,z,yaw,pitch,scale,visible,length=arm
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
    u,v=math.cos(math.radians(pitch)),math.sin(math.radians(pitch))
    nearest=1.
    for dx,dy,dz in parts[arm_name]:
        if dz>-10:continue
        forward=(u*dx-v*dz*length)*.01
        px=x+forward*c-dy*.01*s-plate[0]
        py=y+forward*s+dy*.01*c-plate[1]
        pz=z+(v*dx+u*dz*length)*.01-plate[2]
        nearest=min(nearest,math.hypot(math.hypot(px,py)-radius,pz-.037))
    return nearest*100

with (root/'Saved/Review/Motion.csv').open() as src:
    for frame,stage,key,*pose in csv.reader(src):
        stages[int(frame)]=int(stage)
        assert key in parts
        time=frames.setdefault(int(frame),{})
        assert key not in time
        time[key]=tuple(map(float,pose))
        assert all(map(math.isfinite,time[key]))
        if key=='guestBody' and time[key][6] and -.26<=time[key][0]<=0:
            assert time[key][1]==5.5
expected=set(parts)-{'grounds','fixtures','floor','west','rear','tables','book','kitchen'}
first={s:min(t for t in stages if stages[t]==s) for s in range(1,16)}
for t,poses in frames.items():
    assert set(poses)==expected
    for role in ('guest','waiter','cook','wash','cashier'):
        face,blink,head=[poses[role+part] for part in ('Face','Blink','Head')]
        assert face[6]+blink[6]==head[6] and face[:6]==blink[:6]==head[:6]
    plate=poses['plate']
    # Check transport and transitions while the dish is off its resting surface.
    if stages[t] in (6,13) or ((stages[t] in (5,7,12) or (stages[t]==14 and t-first[14]<12)) and plate[2]>.578):
        for name in ('waiterArmL','waiterArmR'):
            contact.append((distance_to_rim(name,poses[name],plate),t,name))
    if poses['lid'][6]:
        assert plate[6] and poses['lid'][:2]==plate[:2] and poses['lid'][2]>=plate[2]
    if poses['meal'][6]:assert poses['plate'][6] and stages[t] in (7,8)
    if t>130:
        assert poses['cookBody'][0]==8.5 and 2.18<=poses['cookBody'][1]<=2.5
        if stages[t]==15:
            assert 10.5<=poses['washBody'][0]<=10.7 and 2.32<=poses['washBody'][1]<=2.50
        elif stages[t] not in (11,12,13,14):
            assert poses['washBody'][:2]==(10.7,2.32),(t,poses['washBody'])
        elif poses['stream'][5]>.01 and poses['stream'][6] and t>=first[14]+30:
            assert poses['washBody'][0]==10.5 and 2.19<=poses['washBody'][1]<=2.5
clearances=[]
for t,row in frames.items():
    x,y,z,yaw,pitch,scale,vis,length=row['guestFace']
    if not vis or abs(x+.13)>1.:continue
    for tag in ('guestFace','guestBlink','guestHead'):
        # Rotation about any local axis cannot exceed this radius.
        radius=max(math.sqrt(i*i+j*j+k*k) for i,j,k in parts[tag])
        clearances.append(lintel-(100*z+radius))
assert clearances and min(clearances)>1,min(clearances)
print('door headroom lower bound cm',round(min(clearances),2))
assert len(frames)>1200 and all(i in frames for i in range(len(frames)))
print('paw-to-rim samples',len(contact),'max distance (cm, frame, arm)',max(contact))
assert len(contact)>200 and max(contact)[0]<1.5

def visible_times(stage,key):
    return [t for t,frame in frames.items() if stages[t]==stage and frame[key][6] and frame[key][5]>.001]
def at(stage):
    return range(first[stage],first[stage+1])
pot=visible_times(4,'pot')
ready=visible_times(4,'plate')
assert 0<=pot[-1]-ready[0]<=2
assert abs(frames[pot[-1]]['potCap'][2]-frames[pot[-1]]['pot'][2])<.004
assert frames[ready[0]]['plate'][2]-frames[ready[-1]]['plate'][2]>.12
assert all(frames[t]['plate'][2]>=frames[t+1]['plate'][2] for t in ready[:-1])
assert max(t for t in at(4) if frames[t]['cookBody'][1]<2.19)>ready[0]+8
assert visible_times(4,'vapor1') and visible_times(7,'vapor1')
assert all(frames[t]['meal'][5]>=frames[t+1]['meal'][5] for t in list(at(8))[:-1])
bell_down=[t for t in frames if frames[t]['bell'][2]<.829]
assert bell_down and bell_down[-1]<min(t for t in frames if frames[t]['pouch'][6])
def shown(tag):
    return [t for t,row in frames.items() if row[tag][6] and row[tag][5]>.001]
def palm(p):
    x,y,z,yaw,pitch,_,_,length=p
    a,b=math.radians(yaw),math.radians(pitch)
    r=.16*length*math.sin(b)
    return (x+r*math.cos(a),y+r*math.sin(a),z-.16*length*math.cos(b))
bag=shown('pouch')
assert bag[-1]<shown('page')[0]<shown('page')[-1]<shown('ledgerPen')[0]
assert shown('ink0')[-1]<shown('ink1')[-1]<shown('ledgerPen')[-1]
assert shown('page')[0]>=first[11] and shown('ledgerPen')[-1]<first[15] and shown('ledgerPen')[0]<first[14]
for t,row in frames.items():
    assert row['cashierBody'][:2]==(7.275,4.5) and row['cashierBody'][6]
    if row['ledgerPen'][5]>.99:
        assert math.dist(row['ledgerPen'][:3],palm(row['cashierArmR']))<.004
    if t in bag and row['pouch'][5]>.99:
        x,y,z=row['pouch'][:3]
        if x<6.115 or x>=6.913:
            hand='guestArmR' if x<6.115 else 'cashierArmL'
            assert math.dist((x,y,z-.079),palm(row[hand]))<.012,(t,hand)
print('PASS clerk station, handoff, page, pen grip and both entry landings')
lift=min(t for t in at(12) if frames[t]['plate'][2]>.567)
assert max(visible_times(12,'cup'))<max(visible_times(12,'recall'))<lift
for t in at(12):
    if 0<frames[t]['cup'][5]<1:
        assert frames[t]['recall'][5]>.97
assert visible_times(14,'stream') and visible_times(14,'sponge') and visible_times(14,'foam0')
assert max(visible_times(14,'crumbs'))<max(visible_times(14,'plate'))
assert not any(visible_times(15,k) for k in ('cup','plate','sponge','foam0','recall','stream'))
print('PASS',len(parts),'parts,',triangles,'triangles,',len(frames),'samples')
print('Cafe.llm sha256',hashlib.sha256(data).hexdigest())



# Measurements from real section vertices in the same tile coordinates as Pose.h.
import numpy as np
def points(row, name):
    x,y,z,yaw,pitch,scale,_,length=row[name]
    a,b=np.radians([yaw,pitch])
    ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
    mat=np.array([[ca*cb,-sa,-ca*sb*length],[sa*cb,ca,-sa*sb*length],[sb,0,cb*length]])
    return np.array(parts[name]) @ mat.T*(scale/100)+[x,y,z]
plate_radius=max(math.hypot(x,y) for x,y,z in parts["plate"])/100
clearance=[];tap=[];support=[];switch=[];washer=[];grip=[]
for k,row in frames.items():
    stage=stages[k]
    x,y,z,ya,pi,sz,visible,_=row['plate']
    if visible and stage in (5,6,7,12,13,14):
        rad=plate_radius*sz
        for body in (['waiterBody','washBody'] if stage==14 else ['waiterBody']):
            if math.dist(row[body][:2],(x,y))>1.2:continue
            verts=points(row,body)
            band=verts[(verts[:,2]>=z-.012)&(verts[:,2]<z+.058)]
            if len(band):
                d=np.linalg.norm(band[:,:2]-[x,y],axis=1)
                clearance.append((min(d)-rad,k,body))
        if stage==14 and math.hypot(x-10.5,y-1.548)<rad+.04:
            tap.append((.710145-(z+.048*sz+math.tan(math.radians(pi))*(y-1.548)),k))
    if row['waterSwitch'][1]<1.910:
        switch.append((np.linalg.norm(np.array(palm(row['waiterArmR']))-row['waterSwitch'][:3]),k))
    if row['drinkTray'][5]>.99:
        rel=row['drinkTray'][:3]-np.array(palm(row['waiterArmL']))
        support.append((np.linalg.norm(rel[:2]),rel[2],k))
    if row['sponge'][5]>.98:
        washer.append((np.linalg.norm(np.array(palm(row['washArmL']))-row['sponge'][:3]),k))
        grip.append((np.linalg.norm(np.array(palm(row['washArmR']))[:2]-[x,y])-rad,k))
assert min(clearance)[0]>.008, min(clearance)
assert min(tap)[0]>.008, min(tap)
assert switch and all(.073<d<.078 for d,k in switch)
for _,k in switch:
    # Contact measured on the actual padded paw, not just its transform.
    key=frames[k]["waterSwitch"]
    front=points(frames[k],"waiterArmR")[:,1].min()
    assert -.002<front-key[1]<.005,(k,front,key[1])
assert support and all(.060<d<.070 and .083<h<.092 for d,h,k in support)
assert washer and all(.065<d<.073 for d,k in washer)
assert grip and max(abs(d) for d,k in grip)<.012
print("PASS switch, tray, sponge and grip. Sampled plate clearances (cm) body %.2f, faucet %.2f" %
      (100*min(clearance)[0],100*min(tap)[0]))

# Compare the open wells and the actors to the exported geometry.
def top(x,y,ceiling):
    # Highest mesh intersection under the specified height along a vertical ray.
    f=np.array(kitchenFaces)/100
    a,b,c=f.transpose(1,0,2)
    u,v=b-a,c-a
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    det[np.abs(det)<1e-11]=np.nan
    s=((x-a[:,0])*v[:,1]-(y-a[:,1])*v[:,0])/det
    t=((y-a[:,1])*u[:,0]-(x-a[:,0])*u[:,1])/det
    h=a[:,2]+s*u[:,2]+t*v[:,2]
    return max(h[(s>=-1e-7)&(t>=-1e-7)&(s+t<=1.0000001)&(h<ceiling)],default=-1)
def rim_intrusion(v):
    # True if a vertex below the lip falls outside the curved inner wall.
    z=v[:,2]
    d=np.abs(v[:,:2]-[10.5,1.552])
    corner=np.maximum(d-[.287,.270],0)
    dist=np.linalg.norm(corner,axis=1)
    # Conservative inner rounded box at the height of each vertex.
    limit=np.interp(z/.645,[.432,.441,.467,.504,.659,.704,.725,.733],
                    [.050,.075,.098,.105,.110,.113,.117,.135])
    return v[(z<.473)&(z>.265)&(d[:,0]<.5)&(d[:,1]<.43)&(dist>limit)]
# Rays detect a solid cabinet backfilling either opening, even where an
# individual mesh has no vertices near the middle of the worktop.
lip=top(10.93,1.552,.49)
drain=top(10.5,1.552,.49)
assert .17<lip-drain<.20
assert top(9.5,1.899,.41)<.207 and .36<top(9.5,1.973,.41)<.38
for i in range(12):
    angle=math.pi*i/6
    assert top(10.5+.343*math.cos(angle),1.552+.343*math.sin(angle),.49)<.306
    assert top(9.5+.068*math.cos(angle),1.899+.068*math.sin(angle),.41)<.207
platform=[row['glassLift'][2] for row in frames.values()]
assert .16<max(platform)-min(platform)<.18 and abs(max(platform)-.376)<1.e-4
# Check through the whole drink transfer, including the first turn away from the stove.
button_frame=switch[0][1]
release=next(k for k in at(8) if k>button_frame and frames[k]['cup'][6]
             and frames[k]['cup'][0]<9.5)
assert frames[button_frame]['glassLift'][2]==.376
assert min(frames[k]['glassLift'][2] for k in range(button_frame,release))<.21
assert frames[release-1]['glassLift'][2]==.376
assert frames[release-1]['cup'][:3]==(9.5,1.899,.376)
r_tray=max(math.hypot(x,y) for x,y,z in parts['drinkTray'])/100
def touches(v,x,y,r,base,height):
    return np.any((np.linalg.norm(v[:,:2]-[x,y],axis=1)<r)&(v[:,2]>base)&(v[:,2]<base+height))
for k in range(button_frame-6,release+18):
    row=frames[k]
    cx,cy,cz=row['cup'][:3]
    tx,ty,tz=row['drinkTray'][:3]
    if row['cup'][6] and cy<1.97:
        assert cz+.182<.61,(k,cz)
    if k>=release and math.hypot(cx-tx,cy-ty)<r_tray+.064:
        assert cz>=tz-.0001,(k,cz,tz)
    for name in ('waiterHead','waiterFace','waiterArmR','waiterArmL','waiterBody',
                 'cookHead','cookUpperR','cookArmR'):
        v=points(row,name)
        if name.startswith('waiter'):
            assert not np.any((abs(v[:,0]-9.5)<.473)&(v[:,1]<1.91)&(v[:,2]>.619)&(v[:,2]<1.067)),(k,name)
        if row['drinkTray'][6] and name.startswith('cook'):
            assert not touches(v,tx,ty,r_tray,tz-.014,.014),(k,name)
        if row['cup'][6]:
            assert not touches(v,cx,cy,.064,cz,.182),(k,name)
print('PASS drink station, nozzle, transfer over tray lip and adjacent chef')
docked=[k for k in at(14) if frames[k]['plate'][5]>.999 and frames[k]['plate'][2]<.312]
assert docked and all(drain<frames[k]['plate'][2]<lip-.14 for k in docked)
for obj in ['plate','washArmR','washArmL','washUpperL','washUpperR','waiterArmR','waiterArmL']:
    hits=[]
    for k in at(14):
        v=points(frames[k],obj)
        r=rim_intrusion(v)
        if len(r):hits.append((k,len(r),r[np.argmin(r[:,2])].round(4).tolist()))
    assert not hits,(obj,hits[:3])
print('PASS lift shaft, sink opening, deposit, arm and dish clearance. Lip to drain %.2f cm' % ((lip-drain)*100))
