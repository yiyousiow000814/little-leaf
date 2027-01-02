# 舟屋：前面（街那边）一间落地的屋子和楼梯；后面一半是水，船直接进来。楼上朝海是客厅
from core import PT,TI,r2,R4
import furn
furn.SETS['boat']=['晒鱿鱼的竹架','渔网架','挂桨的墙架','鱼筐','水缸']
STEP=(.2,.32)
def lay(s):
    o=s.o;R=s.R;W,D=s.W,s.D;s.st=[];U0,U1,V0,V1=-W/2+TI,W/2-TI,TI,D-TI;w=U1-U0;s.clr=(U0,V0,U1,V1);s.kind='回转';s.three=True;LAND,sl,sw=1.2,2.9,2.2
    sd=1 if o['door']<0 else -1;sg=sd                # 楼梯在门的另一边；船在门这一边
    X=(lambda a,b:(U0+a,U0+b)) if sg<0 else (lambda a,b:(U1-b,U1-a))      # 从楼梯那边的墙往另一边量
    fr=r2(R.uniform(2.75,3.25) if w<8 else R.uniform(3.0,3.5));b0=V0+fr+PT;b1=b0+LAND+sl;a,b=X(0,sw);s.stair=[a,b0+LAND,b,b1];home=not o['work'];rent=o['rent']
    def new():
        rooms,ds,walls=[],[],[]
        return rooms,ds,walls,(lambda n,q,**k:rooms.append(dict(名=n,r=R4(q),**k)) or rooms[-1]),(lambda *q:walls.append(R4(q))),(lambda ax,at,c,w_=.95,k='门':ds.append(dict(向=ax,在=r2(at),中=r2(c),宽=w_,高=2.15,种=k)))
    # 一楼
    rooms,ds,walls,A,wall,door=new();y=b0+LAND;bw=r2(max(2.3,min(2.9,w-sw-PT-2.15)))
    A('大家一起用的厨房' if rent else '厨房和饭桌' if home else '落地的作坊',[U0,V0,U1,y],k='living+kitchen' if home or rent else 'work',trade=o['work'])
    a,b=X(sw,sw+PT);wall(a,y,b,V1);p,q=X(sw+PT,w);wall(p,y,q,y+PT)
    pa,pb=X(sw+PT,w-bw);A('船屋',[pa,y+PT,pb,V1],k='boat');wc=(pa+pb)/2 if pb-pa<2.6 else X(sw+PT+1.0,0)[0] if sg<0 else X(0,sw+PT+1.0)[0]
    door('u',y+PT/2,wc,1.2,'推门');sa,sb=X(w-bw,w);A('船进来的水道',[sa,y+PT,sb,D],k='void');s.slip=dict(范围=R4([sa,y+PT,sb,D]),平台在='左' if sg<0 else '右')
    p,q=X(0,sw);deep=V1-b1-PT;bd=deep if deep<3.95 else 2.2;wall(p,b1,q,b1+PT);A('洗澡间',[p,b1+PT,q,b1+PT+bd],k='bath');dx=sum(X(sw,sw+PT))/2;door('v',dx,b1+PT+min(1.0,bd/2),.95)
    if deep-bd>1.5:wall(p,b1+PT+bd,q,b1+2*PT+bd);A('洗网和洗衣的小间',[p,b1+2*PT+bd,q,V1],k='laundry');door('v',dx,(b1+2*PT+bd+V1)/2,.95)
    s.floors.append(dict(rooms=rooms,ds=ds,walls=walls))
    # 二楼：街那边睡觉，海那边坐
    rooms,ds,walls,A,wall,door=new()
    nm=('客房','客房') if rent else ('卧室','小卧室')
    if w>=6.9:
        m=r2(w*(.5 if rent else R.uniform(.5,.56)));p,q=X(0,m-PT/2);A(nm[0],[p,V0,q,b0-PT],k='bed');p,q=X(m+PT/2,w);A(nm[1],[p,V0,q,b0-PT],k='bed1' if not rent else 'bed');p,q=X(m-PT/2,m+PT/2);wall(p,V0,q,b0-PT)
        for c in(m-.75,m+.75):door('u',b0-PT/2,sum(X(c,c))/2,.95)
    else:A(nm[0],[U0,V0,U1,b0-PT],k='bed');door('u',b0-PT/2,sum(X(w*.55,w*.55))/2,.95)
    wall(U0,b0-PT,U1,b0);A('楼梯口',[U0,b0,U1,b0+LAND],k='land');a,b=X(sw,sw+PT);wall(a,y,b,b1);pw=1.2;p,q=X(sw+PT,sw+PT+pw);A('过道',[p,y,q,b1],k='pass');pc=(p+q)/2
    x0=sw+2*PT+pw;rw=w-x0;p,q=X(x0,w);wall(p,y,q,y+PT);a,b=X(x0-PT,x0);wall(a,y,b,b1)
    if rw>=3.7:
        p,q=X(x0,w-1.6-PT);A('小卧室' if rent else '书房' if R.random()<.5 else '小卧室',[p,y+PT,q,b1],k='bed1' if rent or rooms[-1]['名']=='x' else 'study');rooms[-1]['k']='study' if rooms[-1]['名']=='书房' else 'bed1';door('u',y+PT/2,(p+q)/2,.95);a,b=X(w-1.6-PT,w-1.6);wall(a,y+PT,b,b1);p,q=X(w-1.6,w);A('厕所和洗手',[p,y+PT,q,b1],k='wc');door('u',y+PT/2,(p+q)/2,.95)
    else:
        m=y+PT+1.45;p,q=X(x0,w);A('厕所和洗手',[p,y+PT,q,b1],k='wc');door('u',y+PT/2,(p+q)/2,.95)
    wall(U0,b1,U1,b1+PT);ds.append(dict(向='u',在=r2(b1+PT/2),中=r2(pc),宽=1.2,高=2.15,种='通口'));V2=b1+PT
    side=2.75 if w>=7.9 else 0
    if side:
        p,q=X(0,w-side-PT);A('客厅',[p,V2,q,V1],k='living');p,q=X(w-side,w)
        if home and not rent:A('朝海的卧室',[p,V2,q,V1],k='bed')
        elif rent:A('看海的客房',[p,V2,q,V1],k='bed')
        else:A('厨房',[p,V2,q,V1],k='kitchen')
        a,b=X(w-side-PT,w-side);wall(a,V2,b,V1);door('v',(a+b)/2,V2+.8,.95);p,q=X(0,w-side-PT)
    else:p,q=U0,U1;A('客厅' if home or rent else '客厅和厨房',[U0,V2,U1,V1],k='living' if home or rent else 'living+kitchen')
    c=r2(sum(X(.95,.95))/2);o['balc']=c;rooms[-2 if side else -1]['foot']=[c-.5,V1-1.0,c+.5,V1]
    s.floors.append(dict(rooms=rooms,ds=ds,walls=walls));return s
