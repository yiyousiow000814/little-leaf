# hand corrections of the ground (exec'd in wl.py and export.py right after H is loaded). Each: outline, target height, width of the soft edge
def _level(P,z,soft):
    from PIL import ImageDraw as _D,Image as _I
    im=_I.new('L',(H.shape[1],H.shape[0]),0);_D.Draw(im).polygon([(x/6,y/6) for x,y in P],fill=1);m=np.asarray(im)>0
    d=ndi.distance_transform_edt(~m)*6;w=np.clip(1-d/soft,0,1);w=(w*w*(3-2*w)).astype(np.float32);t=z+(ndi.gaussian_filter(H,6)-z)*.05;H[:]=H*(1-w)+t*w
_level([(15560,8480),(15565,8360),(15640,8230),(15680,8130),(15800,8110),(15880,8180),(15880,8300),(15800,8400),(15740,8520),(15640,8560)],31,70)      # 盐湾: the salt flat

def _talus(x0,y0,x1,y1,s_=.72,it=170):                       # no ground steeper than this: cuts the cliff that the levelled town left in the snow peak
    a,b,c,d=[int(v/6) for v in(x0,y0,x1,y1)];q=H[b:d,a:c].astype(np.float32).copy();yy,xx=np.mgrid[b:d,a:c];k=6*s_*(1+.16*np.sin(np.arctan2(yy*6-5820,xx*6-23130)*17)+.1*np.sin(xx*.09)*np.sin(yy*.07)).astype(np.float32)
    for _ in range(it):
        p=np.pad(q,1,mode='edge')
        for i,j,w in((0,1,1),(2,1,1),(1,0,1),(1,2,1),(0,0,1.414),(0,2,1.414),(2,0,1.414),(2,2,1.414)): np.minimum(q,p[i:i+q.shape[0],j:j+q.shape[1]]+k*w,out=q)
    H[b:d,a:c]=q
_talus(22200,5000,24900,7100)
