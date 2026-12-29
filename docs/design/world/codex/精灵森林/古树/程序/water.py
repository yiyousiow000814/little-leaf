# ==== 树里的瀑布:水从树干上一个往里凹的大洞里涌出来,先贴着树皮流一段,到树股最鼓的地方整片掉下去,落进树脚的水池
if 'WF' not in globals():WF,WH=106.,158.
_o=cyl(np.array([float(env(WF,WH))]),np.array([WF]),np.array([WH]))[0];_out=np.r_[_o[:2]-axis(np.array(WH)).reshape(-1)[:2],0.];_out/=np.linalg.norm(_out);_tn=np.array([-_out[1],_out[0],0.])
if (cyl(np.array([150.]),np.array([WF+5]),np.array([WH]))[0]-cyl(np.array([150.]),np.array([WF]),np.array([WH]))[0])@_tn<0:_tn=-_tn
_a=np.linspace(0,tau,41)[:-1];_B=np.column_stack([14.5*np.cos(_a)*(1+.13*np.sin(2*_a+.6)+.07*np.sin(5*_a)),9.5*np.sin(_a)*(1+.16*np.cos(3*_a+1))+3.5*np.cos(_a)+1.5])
CARVE.append((_o,_tn,_out,_B,-26.,24.))
def hole():
    f_=WF+np.degrees(_B[:,0]/float(env(WF,WH)));h_=WH+_B[:,1];R0=cyl(env(f_,h_)+.6,f_,h_);rows=[R0]
    c=_o+np.array([0,0,1.5])
    for k,(dp,sc) in enumerate(((2.5,1.0),(6,.93),(12,.8),(20,.62),(30,.38),(36,.05))):
        q=c+_tn*(_B[:,:1]*sc)+np.array([0,0,1.])*((_B[:,1:]-1.5)*sc)-_out*dp;w=min(1,dp/8.);rows.append((R0-_out*dp)*(1-w)+q*w)
    cs=['8a6a45','6d5236','4d3b2a','33291f','241e19','1b1714'];n=len(_B)
    for a,b,c_ in zip(rows[:-1],rows[1:],cs):
        cc=mesh.rgb(c_);a,b=a+O3,b+O3
        for i in range(n):
            j=(i+1)%n;v=[a[i],a[j],b[j],b[i]]
            for t in((0,1,2),(0,2,3),(0,2,1),(0,3,2)):mesh.groups['Props'].append((v[t[0]],v[t[1]],v[t[2]],cc))
hole()
