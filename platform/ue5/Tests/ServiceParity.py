"""Compare the live reference export with the native service simulation (before camera projection)."""
from pathlib import Path
import csv,math,json
root=Path(__file__).resolve().parents[1]/'Saved'
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.reader(f))
g=rows(root/'FxReference/one/service.csv')
u=[list(map(float,r)) for r in rows(root/'Review/UE-clock.csv')]
assert len(g)==len(u)==4117
assert all(i==int(a[0])==b[0] for i,(a,b) in enumerate(zip(g,u)))
peaks={}
for role,j in [('guest',2),('cook',6),('waiter',10),('cleaner',14)]:
    # Once the original releases the customer, its CSV stores (0,0) as a sentinel.
    deltas=[(math.dist(list(map(float,a[j:j+2])),b[j:j+2]),i)
            for i,(a,b) in enumerate(zip(g,u)) if j!=2 or a[1]!='outside']
    d,i=max(deltas)
    peaks[role]={'cells':round(d,6),'frame':i,'samples':len(deltas)}
    assert d<.041,(role,d,i)
def first(col,action,native,after=0):
    a=next(i for i,r in enumerate(g) if i>=after and r[col]==action)
    b=next(i for i,r in enumerate(u) if i>=after and native(r))
    events.append((action,a,b,b-a))
events=[]
def stage(n):return lambda row:row[1]==n
first(1,'ordering',stage(3))
first(9,'taking_order',lambda r:r[1]==3 and r[25]>0)
first(1,'cooking',stage(4))
first(9,'walking',lambda r:r[27]>0,1000)
for action,st in [('collecting_plate',5),('carrying_plate',6),('serving',7)]:first(9,action,stage(st))
first(1,'drinking',stage(8))
first(9,'preparing_drink',lambda r:r[20]==2)
first(9,'carrying_drink',lambda r:r[20]==3)
first(9,'serving',lambda r:r[20]==4,2000)
first(1,'eating',lambda r:r[20]==5 and r[26]>=3)
first(1,'checkout_walk',stage(9))
first(9,'walking',stage(10),3000)
first(9,'collecting',stage(12))
first(1,'paying',lambda r:r[18]>=0)
first(9,'carrying_dishes',stage(13))
first(1,'leaving',lambda r:r[21]>0)
first(13,'sweeping',lambda r:r[22]>=0)
first(9,'dropping_dishes',stage(14))
first(13,'washing',lambda r:r[19]>=0)
first(9,'wiping',lambda r:r[23]>=0)
first(13,'standby',stage(15),3700)
with (root/'Review/Walk-events.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['event','Godot','UE5','difference_frames'])
    w.writerows(events)
assert not [e for e in events if e[-1]],events
print('PASS',len(events),'matching event frames',peaks)
(root/'Review/Walk-error.json').write_text(json.dumps(peaks,indent=2))
