"""Check original Godot sheets, UE import data, clocks and action order. No image edits."""
from pathlib import Path
from struct import Struct,unpack_from
import csv,math,sys,hashlib,json
root=Path(__file__).resolve().parents[1]
source=root/'Art/Original/FX'
assets=root/'Content/Leaf'
origin=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Saved/FxReference/game'
fx=origin/'assets/effects'
manifest=json.loads((root/'Art/FxSources.json').read_text())
for folder,section in [(origin,'sources'),(source,'exported')]:
    for name,expected in manifest[section].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==expected,name
print('PASS bound Godot scripts and assets, deterministic export hashes')
data=(source/'LeafFX.bin').read_bytes()
assert data==(assets/'LeafFX.bin').read_bytes()
sheets=['FxEntry%d'%i for i in range(4)]+['FxExchange','FxSteam','FxCup','FxStoveB','FxPour','FxWater']
sizes=[]
for i,key in enumerate(sheets):
    raw=(source/(key+'.png')).read_bytes()
    sizes.append(unpack_from('>II',raw,16))
    assert (assets/(key+'.uasset')).stat().st_size>1024
    if i<5:
        page='daybook-entry-t%d.frames'%i if i!=4 else 'daybook-exchange.frames'
        assert raw in (fx/'daybook'/page).read_bytes(),page
    if i==6:assert raw==(fx/'CupRecall.png').read_bytes()
assert sizes[6]==(8*256,6*320)
print('PASS original PNG bytes: 4 entry directions, 1 exchange and 1 cup sheet')
pos=0
def read(spec):
    global pos
    s=Struct('<'+spec)
    v=s.unpack_from(data,pos)
    pos+=s.size
    assert all(map(math.isfinite,v))
    return v
def num():return read('i')[0]
def cell(expected):
    page=num()
    assert page==expected
    x,y,w,h,left,top,width,height,*anchors=read('12f')
    assert x>=0 and y>=0 and w>0 and h>0 and x+w<=sizes[page][0] and y+h<=sizes[page][1]
    assert width>0 and height>0
assert num()==0x3146584e
for facing in range(4):
    slots=[[] for _ in range(8)]
    for tick in range(0,482,2):
        count=num()
        assert 0<=count<=8
        for _ in range(count):
            slot=num()
            slots[slot].append(tick)
            cell(facing if tick>=96 else 4)
    assert all(slots[:3]) and slots[1][-1]<slots[0][-1]
    assert slots[6] or slots[7]
for _ in range(14):cell(5)
for _ in range(43+4*26+4*24):cell(7)
for _ in range(18):cell(9)
assert [read('ii') for _ in sheets]==sizes
assert sizes[8]==(17*160,7*320)
assert (source/'FxPour.png').read_bytes()==(origin/'assets/furniture/kitchen/Pour.png').read_bytes()
foam=0
for _ in range(1200):
    geom=read('6f')
    n=num()
    assert n in (9,16)
    foam+=n==16
    for idx in range(n):
        mark=read('9f')
        assert (mark[4]>0)==(idx<6)
assert pos==len(data) and 950<foam<1150
print('PASS atlas UVs, two entry landings, 14 rim/lip cells, 43 ports, 104 vent and 96 closing cells, 119 pour frames and 1200 wash samples')
frames={}
for row in csv.reader((root/'Saved/Review/Motion.csv').open()):
    if row[2] in ('guestBody','waiterBody','drinkTray','cookBody','washBody','cup','plate','meal','potCap','pot','sponge','stream','recall'):
        frames.setdefault(int(row[0]),{})[row[2]]=list(map(float,row[3:]))
for who in ['cookBody','washBody','guestBody','waiterBody']:
    assert math.dist(frames[0][who][:2],frames[90][who][:2])>2.5
def seen(name):
    return [i for i,fr in frames.items() if fr[name][6] and fr[name][5]>0]
cup=seen('cup')
assert seen('meal')[0]<cup[0]<seen('recall')[0]<cup[-1]<seen('recall')[-1]<seen('stream')[0]
assert frames[cup[0]]['cup'][0]==9.5 and math.dist(frames[cup[-1]]['cup'][:2],(3.5-.24*34/39,3.5-.33*34/39))<.00001
# Retain the original displacement limit per 50 ms sample, including the arc to the table.
assert max(math.dist(frames[a]['cup'][:3],frames[b]['cup'][:3]) for a,b in zip(cup,cup[1:]))<=(1.8+.405*8.6)/20+.001
assert 399<=len(seen('stream'))<=401
assert math.dist(frames[seen('stream')[0]]['waiterBody'][:2],frames[seen('stream')[-1]]['waiterBody'][:2])>5
print('PASS staff walk-in, drink pickup, placement, recall and clearing while the sink runs')



tray=seen('drinkTray')
assert cup[0]<tray[0]<tray[-1]<seen('recall')[0]
# Carry shares its world-space foot until cast. Empty tray returns before it shrinks.
carrying=[k for k in tray if math.dist(frames[k]['cup'][:3],frames[k]['drinkTray'][:3])<.0001]
assert len(carrying)>80 and all(frames[k]['drinkTray'][5]>.99 for k in carrying)
assert frames[tray[-1]]['drinkTray'][5]<.1
assert math.dist(frames[tray[-1]]['cup'][:3],frames[tray[-1]]['drinkTray'][:3])>.6
assert max(fr['potCap'][2]-fr['pot'][2] for fr in frames.values() if fr['pot'][6])<.080
print('PASS carry and cast, empty tray return and pressure lift limit')
