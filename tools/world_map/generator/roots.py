# the ancient tree's roots, computed exactly as site/bigtree.js draws them, so that ponds and huts can keep clear of them
def _hash(i,j,k):
    m=0xffffffff;s=lambda v:v-(1<<32) if v&(1<<31) else v
    h=((i*374761393)+(j*668265263)+(k*1274126177))&m;h=((h^(h>>13))*1274126177)&m;return ((h^(h>>16))&m)/4294967296
def _arm(x,y,a,ln,w0,w1,seed,wig):
    p=[];n=math.ceil(ln/14)
    for i in range(n+1): p.append((x,y,w0+(w1-w0)*(i/n)**.6));a+=(_hash(seed,i>>1,77)-.5)*wig;x+=math.cos(a)*ln/n;y+=math.sin(a)*ln/n
    return p
def tree_roots(X,Y):
    H_=lambda i,j:_hash(i,j,77);o=[]
    for i in range(15):
        a=i/15*6.2832+H_(i,1)*.25;L=300+330*H_(i,2);m=_arm(X+math.cos(a)*22,Y+math.sin(a)*22,a,L,30-8*H_(i,3),1.2,i+20,.34);o.append(m)
        for j in range(4): q=m[int(len(m)*(.22+.16*j))];o.append(_arm(q[0],q[1],a+(.75 if j%2 else -.75)+(H_(i,j+9)-.5)*.4,90+130*H_(i,j+5),q[2]*.55,.7,i*9+j+60,.4))
    return o
def root_poly(p): return unary_union([Polygon([(a[0]-(b[1]-a[1])/d*a[2]/2,a[1]+(b[0]-a[0])/d*a[2]/2),(b[0]-(b[1]-a[1])/d*b[2]/2,b[1]+(b[0]-a[0])/d*b[2]/2),(b[0]+(b[1]-a[1])/d*b[2]/2,b[1]-(b[0]-a[0])/d*b[2]/2),(a[0]+(b[1]-a[1])/d*a[2]/2,a[1]-(b[0]-a[0])/d*a[2]/2)]).buffer(.4) for a,b in zip(p,p[1:]) for d in(math.dist(a[:2],b[:2]) or 1,)])
