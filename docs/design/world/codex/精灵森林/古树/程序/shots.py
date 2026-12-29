import json,numpy as np
d=json.load(open('/mnt/project-files/story/精灵古树_树形/定稿/位置.json'));C=np.array(d['中心'])
W=d['走法'];H=d['屋'];print(H[0]);v={}
def cam(n,p,off,up,side=0,lift=2):
    p=np.array(p,float);o=p[:2]-C[:2];o/=np.linalg.norm(o);t=np.array([-o[1],o[0]]);e=p[:2]+o*off+t*side;v[n]=[[e[0],p[2]+up,e[1]],[p[0],p[2]+lift,p[1]]]
def Y(n,f):
    m=max((np.array(y['中线']) for y in W if y['名']==n),key=len);return m[int(f*(len(m)-1)),1:]
def ho(n):return next(h for h in H if h['名字']==n)['地板中心']
cam('AMorn',Y('主路',.45),75,14,30);cam('BMorn',Y('树根的路3',.5),60,38,20)
hang=[h for h in H if '桥接到' in h];print(len(hang));cam('CMorn',np.mean([h['地板中心'] for h in hang[:3]],0),95,-6,60)
cam('DMorn',ho('鞋铺'),48,10,18);cam('EMorn',ho('果子灯房'),50,12,-18);cam('GMorn',ho('木作屋'),55,12,20)
k=[h for h in H if h['在']=='枝背' or h['编号']==124][0];cam('HMorn',k['地板中心'],30,28,55);cam('IMorn',Y('接到大枝',.5),110,30,40)
json.dump(v,open('/tmp/rig10/town/sylvan/views.json','w'))
# 吊着的屋:从侧面看一群
P=np.array([h['地板中心'] for h in hang]);n=[int((np.linalg.norm(P-p,axis=1)<70).sum()) for p in P];i=int(np.argmax(n));p=P[np.linalg.norm(P-P[i],axis=1)<70].mean(0);o=p[:2]-C[:2];o/=np.linalg.norm(o);t=np.array([-o[1],o[0]]);print(n[i],p-C)
for nm,s in(('CMorn',1),('JMorn',-1)):v[nm]=[[p[0]+t[0]*s*85+o[0]*25,p[2]-4,p[1]+t[1]*s*85+o[1]*25],[p[0],p[2]+7,p[1]]]
json.dump(v,open('/tmp/rig10/town/sylvan/views.json','w'))
