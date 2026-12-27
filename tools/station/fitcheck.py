from pathlib import Path
import json
from itertools import combinations
def audit(rooms):
 issues=0
 for p in rooms:
  x,y=p['width']/2,p['depth']/2
  for a,b in combinations(p["outside"],2):
   if all(abs(a[j]-b[j])<(a[j+2]+b[j+2])*.5+.035 for j in [0,1]):
    print("Overlapping shop displays",p["id"],a,b)
    issues+=1
  sx=p['stair']
  for floor in range(int(p["levels"])):
   boxes=[b for b in p['solid'] if abs(b[2]-floor*3)<.01 and b[3]>.18 and b[4]>.18]
   if p['id'] in [2082]:boxes=[b for b in boxes if b[4]<3.3]
   boxes.append([sx,0,floor*3,2.2,p['run'],2.91])
   def desc(b):
    return next((i[0] for i in p['items'] if abs(i[1]-b[0])+abs(i[2]-b[1])+abs(i[3]-b[2])<.01),'wall')+'('+str(round(b[0],1))+','+str(round(b[1],1))+')'
   conflicts=[]
   for b in boxes:
    if abs(b[0])+b[3]/2>x-.237 or abs(b[1])+b[4]/2>y-.231:conflicts.append('edge '+desc(b))
   for a,b in combinations(boxes,2):
    dx=(a[3]+b[3])/2-abs(a[0]-b[0])
    dy=(a[4]+b[4])/2-abs(a[1]-b[1])
    if min(dx,dy)>.055:conflicts.append(desc(a)+'~'+desc(b))
   if conflicts:
    print(p['id'],floor,' '.join(conflicts))
    issues+=len(conflicts)
 print("Furniture footprint conflicts",issues)
 assert not issues
if __name__=="__main__":audit(json.loads(Path('game/station/street.json').read_bytes())['spaces'])
