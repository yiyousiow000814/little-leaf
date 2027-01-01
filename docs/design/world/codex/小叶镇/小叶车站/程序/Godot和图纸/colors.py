import json,struct,glob,csv,numpy as np
H=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)])/255
hx=lambda c:'#%02x%02x%02x'%tuple(int(round(float(x)*255)) for x in np.clip(c,0,1))
def rd(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    for m in J['meshes']:
        for p in m['primitives']:
            A=J['accessors'][p['attributes']['COLOR_0']];v=J['bufferViews'][A['bufferView']]
            c=np.frombuffer(B,'u2',offset=v.get('byteOffset',0)+A.get('byteOffset',0),count=A['count']*4).reshape(-1,4)[:,:3]/65535.
            yield J['materials'][p['material']]['name'],np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
if __name__=='__main__':
    for f in sorted(glob.glob('src/站_*.glb')):
        for mt,c in rd(f):
            q=(c*14).round().astype(int);u,i,n=np.unique(q,axis=0,return_inverse=True,return_counts=True);i=i.ravel();print(f[8:-4],mt,' '.join('%s:%d%%'%(hx(c[i==k].mean(0)),n[k]*100/len(c)) for k in np.argsort(-n)[:9] if n[k]/len(c)>.015))
