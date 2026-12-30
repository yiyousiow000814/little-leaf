import pickle,sys,copy;sys.path.insert(0,'/tmp/xk')
import move374 as M;from PIL import Image,ImageDraw,ImageFont;import glob
from shapely.geometry import Point;from shapely.ops import nearest_points,unary_union
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont_jp.otf',s)
o=pickle.load(open('/tmp/xk/v.pkl','rb'));n=copy.deepcopy(o);M.apply(n);w=unary_union(o['surf']['w'])
nm={12031:'11 号 住家',12020:'12 号 杂货铺',12030:'9 号 热食店',12022:'16 号 住家'}
def pan(o,cx,cy,rx,ry,k,mv):
    S=2;W,H=int(rx*2*k),int(ry*2*k);im=Image.new('RGB',(W*S,H*S),'#cfdfa9');d=ImageDraw.Draw(im);K=k*S
    T=lambda c:[((p[0]-cx+rx)*K,(p[1]-cy+ry)*K) for p in c]
    def pg(g,c,l=None):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon':d.polygon(T(q.exterior.coords),fill=c,outline=l)
    col={'garden':'#b9d58d','yard':'#e4d6b4','court':'#e4d6b4','walk':'#cdb393','quay':'#c9bda8','elc':'#dbd9c6'}
    for ks in(('court','yard','garden','elc','quay'),('dvc','dvf','dvl','dvg','dvb','dvd'),('walk',)):
        for a in o['areas'].values():
            if a['k'] in ks:pg(a['g'],col.get(a['k'],'#cfc6b8'),'#a89f86')
    for g in o['surf']['m']+o['surf']['f']:pg(g,'#b7babb')
    for g in o['surf']['w']:pg(g,'#d8ccb4','#a09478')
    for l in o['lines'].values():
        if l['k']=='fence':d.line(T(l['l'].coords),fill='#8a5a34',width=5)
    for i,b in o['blds'].items():
        pg(b['g'],'#d9774a' if i in M.MV else '#6f8da3','#33475a')
        if i in M.MV:
            c=b['g'].centroid
            d.text(T([(c.x,c.y)])[0],nm[i],fill='white',font=F(15*S),anchor='mm')
            p,q=nearest_points(Point(b['door']),w);L=p.distance(q);a,e=T([(p.x,p.y),(q.x,q.y)])
            if L>.5:d.line([a,e],fill='#c02020',width=5)
            d.ellipse([a[0]-9,a[1]-9,a[0]+9,a[1]+9],fill='#c02020')
            t=f'{L:.1f} 米' if L>.5 else '0 米';x,y=(a[0]+e[0])/2+16,(a[1]+e[1])/2;bx=d.textbbox((x,y),t,font=F(17*S),anchor='lm');d.rounded_rectangle([bx[0]-6,bx[1]-6,bx[2]+6,bx[3]+6],8,fill='white');d.text((x,y),t,fill='#c02020',font=F(17*S),anchor='lm')
    return im
def sheet(cx,cy,rx,ry,k):return [pan(q,cx,cy,rx,ry,k,None) for q in(o,n)]
P=[sheet(6790,1229,24,24,16),sheet(6697,1178,24,14,16),sheet(6848,1263,24,15,16)]
Wd=P[0][0].width;g=24;top=90;H=top+sum(p[0].height+g for p in P);I=Image.new('RGB',(Wd*2+g*3,H),'white');d=ImageDraw.Draw(I)
for j,t in enumerate(('改前','改后')):d.text((g+j*(Wd+g)+Wd/2,45),t+'（平面设计图，门到人行道）',font=F(40),fill='#222',anchor='mm')
y=top
for p in P:
    for j,im in enumerate(p):I.paste(im,(g+j*(Wd+g),y))
    y+=p[0].height+g
I.save('/tmp/xk/plan.jpg',quality=88);print(I.size)
