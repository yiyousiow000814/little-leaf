"""The strip beside motorway and ramps takes the colour of the ground where it is dry: no green edge in the sand."""
import json
from PIL import Image
P='/tmp/h/site/world.json';J=json.load(open(P));H=J['hwy'];im=Image.open('/tmp/h/site/land.jpg').convert('RGB');K=im.size[0]/28008
def dry(ps):
    c=[im.getpixel((min(im.size[0]-1,int(x*K)),min(im.size[1]-1,int(y*K)))) for x,y in ps];m=[sorted(v[i] for v in c)[len(c)//2] for i in range(3)]
    return '#%02x%02x%02x'%tuple(round(v*.95) for v in m) if m[0]-m[1]>=4 and m[0]>195 else None
def snow(ps):                                              # snow has no green ditch
    c=[im.getpixel((min(im.size[0]-1,int(x*K)),min(im.size[1]-1,int(y*K)))) for x,y in ps];m=[sorted(v[i] for v in c)[len(c)//2] for i in range(3)];return m[2]>=m[1]-3 and m[1]>120
l=H['l'];L=[(l[i],l[i+1]) for i in range(0,len(l),2)];S=[0.]
for a,b in zip(L,L[1:]): S.append(S[-1]+((a[0]-b[0])**2+(a[1]-b[1])**2)**.5)
off=lambda i,d:(L[i][0]+d*(L[min(i+1,len(L)-1)][1]-L[max(i-1,0)][1])/9,L[i][1]-d*(L[min(i+1,len(L)-1)][0]-L[max(i-1,0)][0])/9)
n=[0,0]
for q in H['seg']:
    del q[3:];z=[L[i] for i in range(len(L)) if q[0]-15<=S[i]<=q[1]+15];c=dry(z) if z else None
    if c: q.append(c);n[0]+=1
for r in H['r']:
    r.pop('vg',None);c=dry([(r['p'][i],r['p'][i+1]) for i in range(0,len(r['p']),2)])
    if c: r['vg']=c;n[1]+=1
m_=0
for q in J['lines']:                                       # ditches beside country roads as well
    if q['k']!='swale': continue
    q.pop('vg',None);q.pop('sn',None);x=y=0;c=[]
    for i in range(0,len(q['p']),2): x+=q['p'][i];y+=q['p'][i+1];c.append((x/10,y/10))
    z=dry(c)
    if z: q['vg']=z;m_+=1
    elif snow(c): q['vg']='#dbe3ec';q['sn']=1;m_+=1
print('dry ditches',m_)
json.dump(J,open(P,'w'),ensure_ascii=False,separators=(',',':'));print('dry verges',n,sorted({r['n'] for r in H['r'] if r.get('vg')}))
