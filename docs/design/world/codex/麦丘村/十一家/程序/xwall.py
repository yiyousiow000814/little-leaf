_cw=cutwall
def cutwall(name,W,z0,z1,ops,col,mat,tf,top=None,step=.35):
    if name!='wall' or mat!='plaster':return _cw(name,W,z0,z1,ops,col,mat,tf,top,step)
    R_c=.03;W2_=W-2*R_c;o=_cw(name,W2_,z0,z1,ops,col,mat,tf,(lambda x:top(x)) if top else None,step);ze=top(W/2) if top else z1;P=[];U=[];F=[]
    for s in(-1,1):
        b=len(P);zs=np.linspace(z0,ze,10)
        for k in range(6):
            a=pi/2*k/5*.5
            for z in zs:x=s*(W/2-R_c+R_c*math.sin(a));P.append((x,R_c-R_c*math.cos(a),z));U.append((x,z))
        for k in range(5):
            for j in range(9):q=(b+k*10+j,b+(k+1)*10+j,b+(k+1)*10+j+1,b+k*10+j+1);F.append(q if s>0 else q[::-1])
    tris('wallc',P,F,col,mat,[U[q] for f in F for q in f],parent=tf,smooth=True);return o
