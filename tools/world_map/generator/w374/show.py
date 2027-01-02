import pickle,sys;sys.path[:0]=['/tmp/xk','/tmp/h']
from draw import draw
from shapely.geometry import box,Point
from PIL import Image
def look(f,sel,out,r=24,N=640):
    d=pickle.load(open(f,'rb'));W=d['W'];ims=[]
    for i in sel:
        c=W['blds'][i]['g'].centroid;b=box(c.x-r,c.y-r,c.x+r,c.y+r)
        o=dict(blds={k:x for k,x in W['blds'].items() if x['g'].intersects(b)},areas={k:a for k,a in enumerate(W['areas']) if a['g'].intersects(b)},lines={k:l for k,l in enumerate(W['lines']) if l['l'].intersects(b)},pts={k:p for k,p in enumerate(W['pts']) if abs(p[1]-c.x)<r and abs(p[2]-c.y)<r},surf={k:[g for g in (sum(v.values(),[]) if isinstance(v,dict) else v) if hasattr(g,'intersects') and g.intersects(b)] for k,v in W['surf'].items() if k in 'mwf'})
        draw(o,c.x,c.y,r,'/tmp/xk/t.png',lab=False,N=N);ims.append(Image.open('/tmp/xk/t.png').convert('RGB'))
    n=3;I=Image.new('RGB',(N*n+8*n,(N+8)*((len(ims)+n-1)//n)),'white')
    for j,m in enumerate(ims):I.paste(m,((j%n)*(N+8),(j//n)*(N+8)))
    I.save(out)
if __name__=='__main__':
    d=pickle.load(open(sys.argv[1],'rb'));m=[i for i in d['moved'] if next(r[0] for r in d['rows'] if r[1]==i)!='鹿鸣原'];print(m);look(sys.argv[1],m[:12],'/tmp/xk/s1.png')
