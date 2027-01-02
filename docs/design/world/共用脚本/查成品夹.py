# 一个成品夹推上去以前查一遍：python3 查成品夹.py 夹 [夹…]
# 查：说明里的链接都在；文字里没有本机路径和邮箱；每个 glb 读得开、多大、几个三角、最低点；单个文件不超过 50 MB。只印摘要和不合格的
import sys,os,re,json,struct
def glb(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);lo=[1e9]*3;hi=[-1e9]*3;t=0
    def mul(A,B):return [sum(A[i+k*4]*B[k+j*4] for k in range(4)) for j in range(4) for i in range(4)]
    def loc(d):
        if 'matrix' in d:return d['matrix']
        x,y,z,w=d.get('rotation',[0,0,0,1]);s=d.get('scale',[1]*3);q=d.get('translation',[0]*3);R=[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w),2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w),2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)]
        return [R[0]*s[0],R[1]*s[0],R[2]*s[0],0,R[3]*s[1],R[4]*s[1],R[5]*s[1],0,R[6]*s[2],R[7]*s[2],R[8]*s[2],0,*q,1]
    def go(i,M):
        nonlocal t
        d=J['nodes'][i];M=mul(M,loc(d))
        if 'mesh' in d:
            for q in J['meshes'][d['mesh']]['primitives']:
                a=J['accessors'][q['attributes']['POSITION']];t+=(J['accessors'][q['indices']]['count'] if 'indices' in q else a['count'])//3
                for c in range(8):
                    v=[(a['max'] if c>>k&1 else a['min'])[k] for k in range(3)]
                    for k in range(3):w=M[k]*v[0]+M[k+4]*v[1]+M[k+8]*v[2]+M[k+12];lo[k]=min(lo[k],w);hi[k]=max(hi[k],w)
        for c in d.get('children',[]):go(c,M)
    for i in J['scenes'][J.get('scene',0)]['nodes']:go(i,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1])
    return t,[round(h-l,3) for l,h in zip(lo,hi)],round(lo[1],3)
bad=0
for D in sys.argv[1:]:
    S=N=0
    for a,_,F in os.walk(D):
        for f in F:
            p=os.path.join(a,f);z=os.path.getsize(p);S+=z;N+=1;r=os.path.relpath(p,D)
            if z>50e6:print('太大',r,z//10**6,'MB');bad+=1
            if z==0:print('空的',r);bad+=1
            if f.endswith('.glb'):
                try:t,s,y=glb(p);print(' ',r,t,'个三角','宽高长',s,'最低',y)
                except Exception as e:print('读不开',r,e);bad+=1
            if f.endswith(('.md','.json','.gd','.gdshader','.gdshaderinc','.csv','.py')):
                x=open(p,encoding='utf8').read()
                for m in re.findall(r'(?:/home/|/mnt/|/tmp/|/root/)[^\s`"\')]*|[\w.]+@[\w.]+\.\w+',x)[:3]:print('本机路径或邮箱',r,m);bad+=1
                if f.endswith('.md'):
                    for m in re.findall(r'\]\(([^)#]+)',x):
                        if not m.startswith('http') and not os.path.exists(os.path.join(a,m)):print('链接断了',r,m);bad+=1
    print(os.path.basename(D.rstrip('/')),N,'个文件',round(S/1e6,1),'MB')
print('不合格',bad)
