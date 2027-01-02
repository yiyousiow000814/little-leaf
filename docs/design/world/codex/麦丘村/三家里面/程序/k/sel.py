# ROOM=R1 选哪间房
import os
RM=os.environ.get('ROOM','R2')
if RM[0]=='R':import house82
if RM=='R2':
    from room import *
    from shell import WIN,DOOR,SIDE,ROOMS,NAME,holes,wat
    LAMPS=[(2.40,2.02,H-.158-.90,7)];RID='R2';FMK=.9;NOHIT=('门框',)
else:
    import importlib;_m=importlib.import_module('room'+(RM if RM[0] in 'KST' else RM[1]));globals().update({k:v for k,v in vars(_m).items() if not k.startswith('__')})
RN=NAME[RID];KW=[k for k,(f,c,z,w,h,b) in WIN.items() if any(k==q[0] for s in'SNWE' for q in holes(RID,s))]
