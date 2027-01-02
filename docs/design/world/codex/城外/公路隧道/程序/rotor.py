# 风机的叶片：中心在原点，轴朝 Z，八片
if GEAR['风机']:
    R0={};G0=hexs('#9aa39a');_ob=mk.OB;mk.OB={}
    import mk as _mk
    tube('叶','漆',[np.array([0,0,-.10]),np.array([0,0,-.07]),np.array([0,0,.07]),np.array([0,0,.10])],[.05,.09,.09,.05],G0*.8,16)
    for k in range(8):
        a=k*np.pi/4;r=np.array([math.cos(a),math.sin(a),0]);t=np.array([-math.sin(a),math.cos(a),0]);z=np.array([0,0,1.]);V=[]
        for q,wd,tw in((.08,.05,.9),(.20,.07,.7),(.335,.08,.5)):d=t*math.cos(tw)+z*math.sin(tw);V+=[r*q-d*wd,r*q+d*wd]
        nn_=np.cross(r,t*math.cos(.7)+z*math.sin(.7))
        for sg_ in(-1,1):put('叶','漆',np.array(V)+nn_*.004*sg_,[(0,1,3),(0,3,2),(2,3,5),(2,5,4)],None,G0,nn_*sg_)
    o={}
    for (ob,mat),v in mk.OB.items():
        P,N,U,Cc=[np.concatenate([a[i] for a in v]) for i in range(4)];n_=len(P);o.setdefault('风机叶',{})[mat]=(P,N,U,np.c_[np.full(n_,.30),np.zeros(n_)],np.c_[Cc,np.full(n_,.72)])
    __import__('slim').save(OUT+'风机叶.glb',o,{},False);mk.OB=_ob
