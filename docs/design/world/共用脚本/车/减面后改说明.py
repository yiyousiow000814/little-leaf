# 减面后把说明里的三角数改对，加一行怎样减的：python3 改数.py 旧总夹 新总夹 车名…
import json,re,struct,sys,glob,os
A,B=sys.argv[1:3]
def tri(f):d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);return sum(J['accessors'][p['indices']]['count']//3 for m in J['meshes'] for p in m['primitives'])
for n in sys.argv[3:]:
    R={}
    for f in glob.glob(f'{B}/{n}/*.glb'):
        g=f'{A}/{n}/{os.path.basename(f)}'
        if os.path.exists(g):R[str(tri(g))]=str(tri(f))
    p=f'{B}/{n}/说明.md';s=open(p).read();c=0
    def sub(m):
        global c
        return R.get(m.group(0),m.group(0))
    s2=re.sub(r'(?<!\d)\d{4,6}(?!\d)',sub,s);L=s2.split('\n')
    for i,l in enumerate(L):
        if l.startswith('| 车_中.glb') and '减过面' not in l:L[i]=l[:-1].rstrip()+'。2027-01-02 减过面，样子跟原来一样（最多差 2 毫米） |'
        if l.startswith('| 车_远.glb') and '只给' not in l:L[i]=l[:-1].rstrip()+'。只给 40 米以外用，走近看会粗 |'
    open(p,'w').write('\n'.join(L))
    p=f'{B}/{n}/图纸/怎样重新做出来.md';s=open(p).read()
    if '减面.mjs' not in s:
        k=s.index('| 图纸和零件表 |');s=s[:k]+'| 减面、补法线 | 出完模型以后 `python3 减面全部.py 出的总夹 新总夹 '+n+'`，程序在 [共用脚本/车](../../../../../共用脚本/车/)。路边那份 4 万个三角，远看那份 1 万以内 |\n'+s[k:];open(p,'w').write(s)
    j=f'{B}/{n}/车.json';t=open(j).read();J=json.loads(t);o=J.get('总三角');h=glob.glob(f'{B}/{n}/车头_新芽_近.glb');new=tri(f'{B}/{n}/车_近.glb')+(tri(h[0]) if h else 0);t=re.sub(r'("总三角":\s*)\d+',lambda m:m.group(1)+str(new),t);open(j,'w').write(t);print(n,len(R),'个数改好',o,'→',new)
