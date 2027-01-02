# python3 查远看.py 夹 [名字…]   远看版跟近看版比：外框差、正面侧面斜着看的轮廓重合多少、有没有断开的零件。只印不合格的，最后「不合格 几」
import sys,os,glob;from 远看 import *
from PIL import Image,ImageDraw
def sil(V,F,a,lo,s,sz):
    c,q=np.cos(a),np.sin(a);X=np.c_[V[:,0]*c+V[:,1]*q,V[:,2]];X=(X-lo)*s;I=Image.new('1',sz);D=ImageDraw.Draw(I)
    for f in F: D.polygon([tuple(X[i]) for i in f],fill=1,outline=1)
    return np.asarray(I)
def groups(C,gap=.014,idx=False):
    "碰在一起的零件算一组，回每组的大小和最低点"
    T=[bvh(c['V'],c['F']) for c in C];S=[np.vstack([c['V'],sample(c['V'],c['F'],260)]) for c in C];n=len(C);p=list(range(n))
    def f(i):
        while p[i]!=i: i=p[i]
        return i
    for i in range(n):
        for j in range(i+1,n):
            if f(i)==f(j) or (S[i].min(0)>S[j].max(0)+gap).any() or (S[j].min(0)>S[i].max(0)+gap).any(): continue
            if min(dist(S[i],T[j]).min(),dist(S[j],T[i]).min())<gap or T[i].overlap(T[j]): p[f(i)]=f(j)
    G={}
    for i in range(n): G.setdefault(f(i),[]).append(i)
    if idx: return list(G.values())
    return [(np.vstack([C[i]['V'] for i in g]),sum(len(C[i]['F']) for i in g)) for g in G.values()]
def check(d,n):
    A,_=comps(f'{d}/{n}.glb');B,_=comps(f'{d}/{n}_远.glb');R=[];va,vb=(np.vstack([c['V'] for c in X]) for X in(A,B));e=np.abs(np.r_[va.min(0)-vb.min(0),va.max(0)-vb.max(0)]).max()
    if e>.02: R.append('外框差 %.1f 公分'%(e*100))
    def join(X): o=np.cumsum([0]+[len(c['V']) for c in X]);return np.vstack([c['F']+k for c,k in zip(X,o)])
    fa,fb=join(A),join(B);r=np.linalg.norm(np.abs(va).max(0));s=150/r
    for nm,a in(('正面',0),('侧面',pi/2),('斜着',pi/4),('另一斜',-pi/4)):
        p,q=(sil(v,f,a,np.array([-r,va[:,2].min()-.02]),s,(301,int((np.ptp(va[:,2])+.06)*s)+2)) for v,f in((va,fa),(vb,fb)));k=(p&q).sum()/max((p|q).sum(),1)
        if k<.93: R.append(f'{nm}轮廓只合 {k:.2f}')
    ga=sorted(groups(A),key=lambda g:-g[1])
    for g in groups(B):
        c=g[0]
        if c[:,2].min()>va[:,2].min()+.03:           # 悬空的一组：近看版同一处也是单独悬空的就算原样
            if any((h[0][:,2].min()>va[:,2].min()+.03) and np.abs(np.r_[h[0].min(0)-c.min(0),h[0].max(0)-c.max(0)]).max()<.04 for h in ga): continue
            R.append('悬空断开 '+('%s~%s'%(c.min(0).round(2).tolist(),c.max(0).round(2).tolist())).replace(' ',''))
    return R
if __name__=='__main__':
    d,*N=sys.argv[1:];k=0;N=N or sorted(os.path.basename(p)[:-4] for p in glob.glob(d+'/*.glb') if not p.endswith('_远.glb'))
    for n in N:
        R=check(d,n)
        if R: k+=1;print(n,'；'.join(R))
    print('查了',len(N),'不合格',k)
