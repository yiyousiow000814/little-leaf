REG='沙漠绿洲';O=(14228,85.95,8192);RNG=330.;NEAR=(-100,100,-100,80);GRA,GRB='#ecd09a','#dfba80';ROADC='#cdb088';WALKC='#dcc095'
HOLE=[(-40,29.,-28,-1)];ROADHOLE=[(-60,60,-31,45)]
HILLS=((620,-30,70,'#f2dcb0',4),(540,-30,40,'#ecd09c',8));WALLS=['#e3bd88','#ddb07a','#ecd0a0','#e6c594','#d8a56f'];ROOFS=['#dcb482','#d3a470','#e3c393'];SHUT='#4f8f94';GONE={109,110,111,112,113,114,115,116,16610,16611}
NEWR=[((-62,62),(-46,-20.3),lambda X:1.42+.35*np.clip((-X-26)/12,0,1),14),((-60,-30),(-20.3,5),lambda X:0*X-.10,14),((30,46),(-20.3,5),lambda X:0*X-.45,14),((-200,200),(5.3,40.5),lambda X:0*X-1.38,16)]
def rule(X,Z,h):
    h=h.copy();best=np.full(X.shape,1e9);out=h.copy()
    for (a,b),(c,d),T,w in NEWR:
        q=np.hypot(np.maximum(np.maximum(a-X,X-b),0),np.maximum(np.maximum(c-Z,Z-d),0));t=np.clip(1-q/w,0,1);t=t*t*(3-2*t);k=(q<best)&(t>0);out[k]=(T(X)*t+h*(1-t))[k];best=np.minimum(best,q)
    k=(X>-40.4)&(X<30.3)&(Z>-20.7)&(Z<.5);out[k]=np.minimum(out[k],-.45);k=(X>-38.)&(X<40.4)&(Z>-28.95)&(Z<-19.);out[k]=np.minimum(out[k],.9);k=(np.abs(X)<65.2)&(Z>-.3)&(Z<35.7);out[k]=np.minimum(out[k],-1.38)
    return out
PLATES=lambda:[]
STN=lambda x,z:-60<x<60 and -34<z<45
NOTREE=lambda x,z:True
TREES=[]
