# 走道的平台定了以后，重写临街那些门前的台阶；顺便查走道。men.py 地图夹 spec.json xue.json 0|1(写回)
import sys,json,numpy as np
sys.argv,A=[sys.argv[0],*sys.argv[1:4]],sys.argv
import jie;from jie import *
W=json.load(open(OUT))
def level(w,q,h):               # 走道上 q 这一点多高
    u=w['往'];F=w['段']
    if (q-F[0][0])*u<0:return h(q)
    for i,f in enumerate(F):
        if (q-f[1])*u<=0:
            if (q-f[0])*u>=0:return f[2]+.17*min(f[3],int(abs(q-f[0])/.3)+1)
            return f[2]
    top=w['末高'];return max(top,h(q)) if (q-w['到'])*u<=0 else h(q)
if __name__=='__main__':
    wmx=0;wmn=0;ch=0;big=[];bad=0;kk=[]
    for r in W:
        l,c,t,z,s,g=runs(Q[r['路']]);h=lambda q:float(np.interp(q,t,z));half=r['宽']/2;fw=r['人行道宽']
        for nm,sd in(('左',-1),('右',1),('全宽',0)):
            if not r.get(nm):continue
            for w in r[nm]:
                for q in np.arange(min(w['从'],w['到']),max(w['从'],w['到']),.5):
                    e=level(w,q,h)-h(q);kk.append(e);e<-.4 and print('低',r['名字'],r['路'],nm,round(q,1),round(e,2),w['从'],w['到'],w['末高'])
            for S_ in((-1,1) if sd==0 else (sd,)):
                for a,k in doors(l,c,half+fw,S_):
                    w=next((w for w in r[nm] if min(w['从'],w['到'])<=a<=max(w['从'],w['到'])),None)
                    if not w or S[k].get('高度还没定'):continue
                    hit=any(min(f[0],f[1])-.6<a<max(f[0],f[1])+.6 for f in w['段']);bad+=hit;hit and print('门',r['名字'],nm,k,round(a,1),[f for f in w['段'] if abs(f[0]-a)<5])
                    if hit:continue
                    v=level(w,a,h)+(.12 if sd and not r['中间斜道'] else .05);F=S[k]['外观']['门前'];d=S[k]['位置']['一楼地板海拔']-v;n=round(d/.17)
                    if F['比谁']!='最近的路':continue
                    if A[4]=='1':
                        F.update(比谁='走道的平台',平台海拔=round(v,2),高多少=round(d,2),台阶=abs(n) if abs(n)>1 else 0,往='上' if n>1 else '下' if n<-1 else '平')
                        e=F['离路边'];F['怎么走']='平着走进去' if abs(n)<=1 else '木台阶，每级高 0.17、深 0.3，宽 1.6' if 1<n<=max(6,int(e/.3)) else '木台阶贴着墙脚往旁边下去，每级高 0.17、深 0.3，宽 1.4，每 12 级一个平台，外边有木扶手' if n>1 else '从路上往下走的木台阶，每级高 0.17、深 0.3，宽 1.6，每 12 级一个平台，外边有木扶手'
                    ch+=1
                    if abs(d)>2:big.append((k,round(d,1)))
    print('走道比路高',np.percentile(kk,[0,1,50,99,100]).round(2),'门对着台阶',bad,'改门前',ch,'差两米以上',big)
    if A[4]=='1':json.dump(S,open(SP,'w'),ensure_ascii=False)
