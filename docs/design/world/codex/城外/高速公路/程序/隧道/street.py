# ================= 高速的路灯：洞口外面两边，越靠近洞口越密，往外慢慢拉开。位置、照到地上多亮，都在这里
LT=[10.,21.,34.,50.,70.,95.,125.];LU=13.40;LHH=10.9;LARM=2.75          # 离洞口多远；杆离中线（护栏外、水沟里边）；灯头高；伸出来多少
LTX=[165.,205.,245.,285.,325.,365.]          # 普通路段：每 40 米一对（标准路段用）
ROADL=[];_lq=[]
for p in PO:
    for t in LT+(LTX if BR0 and p.sg<0 else []):
        s=p.s-p.sg*t
        if not(-190<s<LEN+SPW-20):continue
        c_,n_,_=at(s)
        for e in(-1,1):
            q=c_[:2]+n_*e*LU;r=-n_*e;ROADL.append(dict(洞口=p.nm,离洞口=t,位置=[round(float(q[0]-OX),3),round(float(c_[2])-.06,3),round(float(q[1]-OZ),3)],朝路=[round(float(r[0]),4),round(float(r[1]),4)],在模型里=bool(t<EXT+.1),标准路段=bool(t>130)));_lq.append([q[0]-OX+r[0]*LARM,c_[2]+LHH,q[1]-OZ+r[1]*LARM,r[0],r[1]])
_lq=np.array(_lq)
def lampE(P,N):          # 灯正下方最亮，两盏中间暗下来；往上不照，杆背后只漏一点
    E=np.zeros(len(P))
    for L in _lq:
        v=L[:3]-P;r=np.linalg.norm(v,axis=1);k=(r<44)&(v[:,1]>1.)
        if k.any():
            w=v[k]/r[k][:,None];c=np.clip((w*N[k]).sum(1),0,1);b=-(v[k][:,0]*L[3]+v[k][:,2]*L[4]);b=np.clip(.62+b/7,.16,1)
            E[k]+=1.0*c*(LHH/r[k])**2.9*np.clip(w[:,1]*1.5,0,1)*np.clip(1-(r[k]/44)**2,0,1)*b
    return E
# 草地的深浅：一大片一大片，不是一个颜色
def tint(x,y,f=1.):
    x,y=np.asarray(x,float),np.asarray(y,float);a=np.sin(x*.093+1.3*np.sin(y*.061))*np.cos(y*.081+1.1*np.sin(x*.047));b=np.sin(x*.27+y*.19+2*np.sin(y*.11))*np.sin(y*.31-x*.13);v=(.62*a+.38*b)*f;f=np.asarray(f)*1.
    return np.stack([1+.085*v+.03*np.maximum(v,0),1+.045*v,1-.07*v],-1)

# 地面颜色：沙漠那条照大地图的颜色慢慢从草绿变成沙黄、红岩一层一层，跟高速两边、游戏原来的地接得上
if SAND:
    _im=np.array(Image.open('工作目录/资料/page/land.jpg').convert('RGB')).astype(float);_K=28008/_im.shape[1]
def GC(x,y,z,f=1.):
    tc=tint(x,y,f)
    if not SAND:return hexs('#83aa58')*tc
    i=np.clip((np.asarray(y)/_K).astype(int),0,_im.shape[0]-1);j=np.clip((np.asarray(x)/_K).astype(int),0,_im.shape[1]-1);c=_im[i,j];w=np.clip((c[...,0]-c[...,1]-4)/40,0,1)[...,None];ly=(.5+.5*np.sin(np.asarray(z)*1.1))[...,None]
    return hexs('#83aa58')*tc*(1-w)+(hexs('#dcb98a')*(1-.35*ly)+hexs('#c9875a')*.35*ly)*(1+(tc-1)*.5)*w
