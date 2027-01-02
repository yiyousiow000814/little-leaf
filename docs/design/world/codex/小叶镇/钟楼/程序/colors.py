# 色号表：从成品模型里读。python3 colors.py <出.csv> <出.png>
import struct,json,sys,glob,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
CN=dict(plaster='外墙灰泥',plaster_inside='屋里灰泥、天花板',stone='石头',wood='木头',paint='油漆（门、窗框、窗板）',tile='瓦',bronze='铜',iron='铁',lead='铅皮、檐沟',paving='石板地',brick='一楼红砖地',glass='玻璃（颜色在着色器里）',dial='钟面乳白玻璃',dark='洞里的暗处',flower='花')
ON=dict(tower='塔身',roof_tiles='瓦面',stairs_floors='楼板、楼梯、钟架',clockwork='机芯',pendulum='钟摆',bell='大钟',vane='风向标',door_left='门（左）',hand_hour='时针',hand_minute='分针',paving='广场铺地',bench='长椅',ring_bench='六角长椅',flowerbed_1='花坛1',flowerbed_3='花坛3',tree_1='树1的树干和石边')
hx=lambda c:'#%02x%02x%02x'%tuple(int(round(max(0,min(1,x))*255)) for x in c[:3]);R=[]
for f in ON:
    d=open(f'/tmp/pk/leaf_clock/model/{f}.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);B=d[28+n:]
    get=lambda a,k,t:np.frombuffer(B,t,J['accessors'][a]['count']*k,J['bufferViews'][J['accessors'][a]['bufferView']]['byteOffset']).reshape(-1,k)
    for p in J['meshes'][0]['primitives']:
        m=J['materials'][p['material']]['name'];c=get(p['attributes']['COLOR_0'],4,'<f4')[:,:3];P=get(p['attributes']['POSITION'],3,'<f4');I=get(p['indices'],1,'<u4').reshape(-1,3)
        if m=='glass':continue
        ar=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1);fc=c[I[:,0]];q=np.round(fc*12).astype(int);u,iv=np.unique(q,axis=0,return_inverse=True);iv=iv.ravel();W=np.bincount(iv,ar);tot=W.sum();done=np.zeros(len(u),bool);k=0
        for j in np.argsort(-W):                      # 颜色差得远的分开列（墨绿、白、深蓝……）
            if done[j] or W[j]<.02*tot and k:continue
            g=(np.abs(u-u[j]).max(1)<=2)&~done;done|=g;s=g[iv];
            if ar[s].sum()<.015*tot:continue
            l=fc[s].sum(1);o=np.argsort(l);cs=np.cumsum(ar[s][o])/ar[s].sum();pick=lambda t:fc[s][o[min(len(o)-1,np.searchsorted(cs,t))]]
            nm='石缝底下的灰泥' if hx(pick(.5)) in('#8f8172','#8f8271') else '土' if hx(pick(.5))=='#7a6148' else CN[m]
            R.append((ON[f],nm,m,hx(pick(.97)),hx(np.average(fc[s],axis=0,weights=ar[s])),hx(pick(.03)),round(100*ar[s].sum()/tot)));k+=1
            if k==4:break
open(sys.argv[1],'w').write('﻿物件,材料,材质名,最浅,主要,最深,占这种材料的面积%\n'+'\n'.join(','.join(map(str,r)) for r in R)+'\n')
Fo=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s);h=46;half=(len(R)+1)//2;im=Image.new('RGB',(2040,90+half*h+30),'#fbf7ec');d=ImageDraw.Draw(im);d.text((30,18),'钟楼 8：色号（材质自己的颜色，sRGB，没有光和影子）  三格：最浅、主要、最深',font=Fo(30),fill='#27404a')
for i,r in enumerate(R):
    x=30+(i//half)*1005;y=80+(i%half)*h;d.text((x,y+8),f'{r[0]}  {r[1]}',font=Fo(21),fill='#27404a')
    for j in range(3):d.rectangle([x+430+j*180,y+4,x+484+j*180,y+h-6],fill=r[3+j],outline='#9a927f');d.text((x+492+j*180,y+10),r[3+j],font=Fo(21),fill='#27404a')
im.save(sys.argv[2]);print(len(R),'行')
