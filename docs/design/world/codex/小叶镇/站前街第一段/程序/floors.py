# 地板、门前人行道高低：每间一条直线 gz(x)（相对地板）
import json,numpy as np
T={k['编号']:k for k in json.load(open('/tmp/k/twelve.json'))};J=json.load(open('/tmp/k/lines.json'));O={x['id']:x['corrected'] for x in json.load(open('/home/user/cx/game/town/leaf/thresholds.json'))}
FL={w:O.get(w,T[w]['位置']['一楼地板海拔']) for w in T};FL[17656]=61.06;FL[17657]=60.95
side={w:('8926.62' if w in(17655,17654,17653,17652,17651) else '8960.68') for w in T};base={'8926.62':17653,'8960.68':17449};out={};cf={}
for k,L in J.items():
    A=np.array([[q[0],q[2]] for q in L if abs(q[1]-3.15)<.01 and q[2]>0]);A=A[np.argsort(A[:,0])]
    if k=='8960.68':A=A[(A[:,0]<4.5)|(A[:,0]>9.5)]
    uu=np.arange(A[0,0],A[-1,0]+.01,.25);v=np.interp(uu,A[:,0],A[:,1]);g=np.exp(-(np.arange(-8,9)*.25/.8)**2);v=np.convolve(np.pad(v,8,mode='reflect',reflect_type='odd'),g/g.sum(),'valid');cf[k]=[list(uu),list(v)];print(k,'残差',np.abs(np.interp(A[:,0],uu,v)-A[:,1]).max())
for w,h in T.items():
    k=side[w];p=T[base[k]]['位置'];r=np.array(p['往右']);d=np.array(h['位置']['门面正中'])-np.array(p['门面正中']);u=float(d@r);hw=h['宽']/2;z=lambda x:float(np.interp(u+x,*cf[k]))+.019-FL[w]
    dx=[a['中'] for a in h['外观']['门'] if a['面']=='S'][0];out[w]=dict(floor=FL[w],door=round(z(dx),3),a=round((z(hw)+z(-hw))/2,4),b=round((z(hw)-z(-hw))/(2*hw),5),low=round(min(z(-hw),z(hw)),3),u=round(u,3),n=round(float(-d@np.array(p['往屋里'])),3),side=k);print(w,h['用途'],out[w])
json.dump(out,open('/tmp/k/floors.json','w'))
json.dump(cf,open('/tmp/k/side.json','w'))
