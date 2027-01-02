# 茶亭：每件东西的细部。ROOM=T8 / T9
import os
os.environ.update(GAME='1',OPEN='0')
s=open('detail.py').read()
def S(a,b,n=1):
    global s
    assert a in s,a;s=s.replace(a,b) if n==0 else s.replace(a,b,n)
S("build();bpy.context.view_layer.update()","""build();bpy.context.view_layer.update()
exec(open('cut9.py').read());HID='2012';_c={};NO9=[]
for k,o in PL:r=RG[o.name];_c[r]=_c.get(r,0)+1;NO9.append(f'{RID}{r}-{_c[r]:03d}')""")
S("no.setdefault(k,[]).append(f'{RN}-{i+1:03d}')","no.setdefault(k,[]).append(NO9[i])")
S("SK=('门套',","SK=('楼梯','栏杆','顶','店窗','滑轨','动_门槛','门套',");S("DF='/室内/k/kinds.json'","DF='/室内/k/kinds9.json'")
exec(compile(s,'detail9','exec'))
