import subprocess,sys,pickle,shapely as sh,itertools
G={}
for k in open('/tmp/all').read().split():
    G[k]=sh.from_wkt(subprocess.run([sys.executable,'-c','from lay import *;print(PATCH.wkt)'],env={**__import__('os').environ,'TUN':k},capture_output=True,text=True).stdout.strip())
for a,b in itertools.combinations(G,2):
    o=G[a].intersection(G[b]).area;d=G[a].distance(G[b])
    if d<30:print(a,b,'重叠',round(o,2),'隔',round(d,1))
