import pickle
def canyenc(path='/tmp/h/cany.pkl'):
    C=pickle.load(open(path,'rb'))
    def enc(c):
        o=[];a=b=0
        for x,y in c:
            x=round(x*10);y=round(y*10);o+=[x-a,y-b];a,b=x,y
        return o
    pl=lambda G:[[enc(r.coords) for r in(p.exterior,*p.interiors)] for p in getattr(G,'geoms',[G]) if p.geom_type=='Polygon']
    x0,y0,x1,y1=C['layers'][0].bounds
    return dict(b=[round(x0)-30,round(y0)-30,round(x1)+30,round(y1)+30],cy=0,y=[pl(g) for g in C['layers']],sh=pl(C['shadow']),ds=pl(C['dshadow']),cr=[[enc(c),round(r,2)] for c,r in C['cracks']],gr=pl(C['grass']),lg=pl(C['ledge']),tg=pl(C['topg']),md=pl(C['meadow']),m2=pl(C['mead2']),r2=pl(C['rock2']),to=pl(C['topo']),bed=pl(C['bed']),st=enc(C['stream'].coords))
