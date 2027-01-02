"""每个材质多少顶点、面、MB：python3 size2.py 名字 [文件]"""
import sys,json,struct,collections
R={}
for f in(sys.argv[2:] or ['洞身','灯和牌子','洞口和翼墙','栏杆']):
    b=open(f'/home/user/tn/t/{sys.argv[1]}/out/{f}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n])
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            k=(f,nd['name'].split('_')[0],j['materials'][p['material']]['name']);a=R.setdefault(k,[0,0,0]);a[0]+=j['accessors'][p['attributes']['POSITION']]['count'];a[1]+=j['accessors'][p['indices']]['count']//3;a[2]+=sum(j['bufferViews'][j['accessors'][i]['bufferView']]['byteLength'] for i in list(p['attributes'].values())+[p['indices']])/1e6
for k,v in sorted(R.items(),key=lambda t:-t[1][2])[:24]:print(*k,v[0],v[1],round(v[2],2))
