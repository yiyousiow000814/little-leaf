"""高速两边的护栏有没有断口（车会掉下去的地方）。只印断口。python3 check_rail.py"""
from core import *
IX=json.load(open(HERE+'全线/索引.json'));nm=IX['零件'];use={i for i,n in enumerate(nm) if '护栏' in n or n in('桥栏','桥端石柱','隔音墙','隔音墙桥')};P=[]
for k,q in enumerate(IX['段']):
    if q:a=np.fromfile(HERE+f'全线/段_{k:03d}.bin',np.float32).reshape(-1,13);a=a[np.isin(a[:,0].astype(int),list(use))];P.append(a[:,[1,3]]+np.array(q['原点'],float)[[0,2]] if abs(a[:,1]).max(initial=0)<5000 else a[:,[1,3]])
P=np.concatenate(P);s,u=su(P[:,0],P[:,1]);n=0
for e in(-1,1):
    k=(u*e>11.3)&(u*e<27);t=np.sort(s[k]);g_=np.flatnonzero(np.diff(t)>5.)
    for j in g_:
        a,b=t[j]+2,t[j+1]-2
        if any(x-EXT-3<a and b<y+EXT+3 for x,y in TUNS):continue
        n+=1;print('断口','左' if e<0 else '右',round(float(a)),'到',round(float(b)),'在桥上' if any(x<=(a+b)/2<=y for x,y in BRG) else '贴地')
print('护栏查完，断口',n,'零件',len(P))
