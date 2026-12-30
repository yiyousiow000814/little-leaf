import numpy as np,glob,os
for f in glob.glob('out/*.npz'):
    k=f[4:-4];o=f'out/{k}.mesh'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f):continue
    d=np.load(f);n=len(d['v']);fc=k[0]=='f' and k[1:].isdigit()
    def sw(a):a=np.array(a,'f').reshape(n//3,3,-1);return a[:,[0,2,1]] if fc else a
    v,no,uv=sw(d['v']),sw(d['n']),sw(d['uv']);c=sw(d['c']);u2=sw(d['u2']) if 'u2' in d else np.zeros((n//3,3,2),'f')
    open(o,'wb').write(np.int32(n).tobytes()+b''.join(np.ascontiguousarray(a,'<f4').tobytes() for a in(v,no,uv,c,u2)))
