import pickle,sys
from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype(next(f for f in __import__('glob').glob('/usr/share/fonts/**/*CJK*',recursive=True)+__import__('glob').glob('/usr/share/fonts/**/*.ttf',recursive=True)),s)
def draw(o,cx,cy,r,out,lab=True,N=1300):
    k=N/2/r;im=Image.new('RGB',(N,N),'#cfe0a8');d=ImageDraw.Draw(im);T=lambda c:[((x-cx+r)*k,(y-cy+r)*k) for x,y,*_ in c];f=F(17)
    def pg(g,**a):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon':d.polygon(T(q.exterior.coords),**a)
    C={'garden':'#bcd98f','yard':'#e6d6b0','court':'#e6d6b0','walk':'#d8b48a','quay':'#c9bda8','water':'#a8dbe6','beach':'#f0e4b8','cliff':'#8a7f70'}
    for i,a in o['areas'].items():
        if a['g'].area>20000:continue
        pg(a['g'],fill=C.get(a['k'],'#d9cdb6' if a['k'][:2]=='dv' else '#d3dcb5'),outline='#999')
    for key,v in o['surf'].items():
        for m,l in (v.items() if isinstance(v,dict) else [(key,v or [])]):
            for g in l:pg(g,fill={'w':'#c9b89a','f':'#c9b89a'}.get(key,'#b9bcbb'),outline='#776')
    if lab:
        for i,a in o['areas'].items():
            c=a['g'].representative_point()
            if abs(c.x-cx)<r and abs(c.y-cy)<r:d.text(T([(c.x,c.y)])[0],f"{a['k']}{i}",fill='#205020',font=F(12))
    for i,b in o['blds'].items():
        pg(b['g'],fill='#5d7f97',outline='#234')
        c=b['g'].centroid;d.text(T([(c.x,c.y)])[0],str(i),fill='white',font=f,anchor='mm')
        if b.get('door'):x,y=T([b['door']])[0];d.ellipse([x-6,y-6,x+6,y+6],fill='#e04020')
    for i,l in o['lines'].items():
        d.line(T(l['l'].coords),fill='#8a4a20',width=2)
    for i,p in o['pts'].items():
        if abs(p[1]-cx)<r and abs(p[2]-cy)<r:
            import math
            x,y=T([p[1:3]])[0];a=p[3] or 0;u=(math.cos(a),math.sin(a));w=(-u[1],u[0])
            if p[0][:5]=='cgate' or p[0]=='bgate':
                L=(1.75*p[4] if p[0]!='bgate' else .6)*k;d.line([(x-u[0]*L,y-u[1]*L),(x+u[0]*L,y+u[1]*L)],fill='#e00000' if p[0]!='bgate' else '#0040e0',width=6)
            elif p[0] in('car','car2','car_r','car_g','car_w','car_b','car_y','car_v'):
                d.polygon([(x+u[0]*p_*k+w[0]*q_*k,y+u[1]*p_*k+w[1]*q_*k) for p_,q_ in((-2.2,-.9),(2.2,-.9),(2.2,.9),(-2.2,.9))],outline='#111',fill='#f0f0f0')
            elif p[0]=='gdoor':d.line([(x-u[1]*1.2*k,y+u[0]*1.2*k),(x+u[1]*1.2*k,y-u[0]*1.2*k)],fill='#ffd000',width=5)
            else:d.ellipse([x-3,y-3,x+3,y+3],fill='#803090')
            if lab:d.text((x+4,y-5),p[0],fill='#803090',font=F(11))
    im.save(out)
if __name__=='__main__':
    o=pickle.load(open(sys.argv[1],'rb'))
    for n,x,y in(('a',6795,1228),('b',6706,1184),('c',6847,1262),('d',6845,1305),('e',6800,1325)):draw(o,x,y,32,f'/tmp/xk/{n}.png')
