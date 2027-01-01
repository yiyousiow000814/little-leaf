import struct,numpy as np
def exr(p):
    b=open(p,'rb').read();mp=bool(struct.unpack('<I',b[4:8])[0]&0x1000);i=8;HS=[]
    while 1:
        H={}
        while b[i]:
            j=b.index(0,i);n=b[i:j].decode();k=b.index(0,j+1);s=struct.unpack('<i',b[k+1:k+5])[0];H[n]=b[k+5:k+5+s];i=k+5+s
        i+=1
        if not H:break
        HS.append(H)
        if not mp:break
    out={};T=[]
    for H in HS:
        assert H['compression'][0]==0;ch=[];c=H['channels'];k=0
        while c[k]:j=c.index(0,k);ch.append((c[k:j].decode(),struct.unpack('<i',c[j+1:j+5])[0]));k=j+17
        x0,y0,x1,y1=struct.unpack('<4i',H['dataWindow']);w,h=x1-x0+1,y1-y0+1;T.append((ch,w,h,np.frombuffer(b,'<u8',h,i)));i+=8*h
    for ch,w,h,off in T:
        for n,t in ch:out[n]=np.empty((h,w),'f4')
        for y in range(h):
            o=int(off[y])+8+(4 if mp else 0)
            for n,t in ch:q='<f2' if t==1 else('<f4' if t==2 else '<u4');out[n][y]=np.frombuffer(b,q,w,o);o+=w*(2 if t==1 else 4)
    return out
