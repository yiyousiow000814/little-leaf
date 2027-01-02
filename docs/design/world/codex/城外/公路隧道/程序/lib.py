"""把各条隧道的重复零件合成一份：共用/零件.glb，和每条自己的 零件.bin（每件 20 个小数：3×4 位置，颜色 1,1,1,1，灯、天、0、0）、零件.json"""
import pickle,json,os,sys,numpy as np,slim
R='/home/user/tn/';L=[]
for k in open('/tmp/all').read().split():
    f=f'{R}t/{k}/out/零件.pkl'
    if not os.path.exists(f):continue
    T=pickle.load(open(f,'rb'));B=[];J=[];n=0
    for t in T:
        for i,q in enumerate(L):
            if (q['名'],q['材质'])==(t['名'],t['材质']) and len(q['p'])==len(t['p']) and np.abs(q['p']-t['p']).max()<slim.TOL.get(t['名'],.004) and np.abs(q['c']-t['c']).max()<.10 and np.abs(q['l']-t['l']).max()<.35 and (t['材质']!='牌' or np.abs(q['u']-t['u']).max()<1e-3):break
        else:i=len(L);L.append(t)
        sg=sorted({a for a,*_ in t['件']})
        for s in sg:
            I=[(M,a) for g,M,a in t['件'] if g==s];J.append([f'件{i}_{t["名"]}',t['材质'],s,n,len(I)]);n+=len(I);B+=[np.r_[M.ravel(),1,1,1,1,a,0,0] for M,a in I]
    np.array(B,np.float32).tofile(f'{R}t/{k}/out/零件.bin');json.dump(J,open(f'{R}t/{k}/out/零件.json','w'),ensure_ascii=False,separators=(',',':'))
o={f'件{i}_{t["名"]}':{t['材质']:(t['p'],t['n'],t['u'],t['l']*[1,1],t['c'])} for i,t in enumerate(L)}
p=R+'gd/公路隧道/共用/零件.glb';slim.save(p,o,{},False);print('共用零件',len(L),'种',os.path.getsize(p)//1024,'KB')
