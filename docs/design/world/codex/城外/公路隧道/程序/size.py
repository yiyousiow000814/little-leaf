"""一条隧道的模型，大小花在哪里：python3 size.py 名字"""
import sys,json,struct,collections
R=collections.Counter();A=collections.Counter()
for f in('洞身','灯和牌子','洞口和翼墙','盖土','挡光壳','远处'):
    b=open(f'/home/user/tn/t/{sys.argv[1]}/out/{f}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n])
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            for k,i in list(p['attributes'].items())+[('I',p['indices'])]:
                s=j['bufferViews'][j['accessors'][i]['bufferView']]['byteLength'];R[f,nd['name'].split('_')[0]]+=s;A[k]+=s
print({k:round(v/1e6,2) for k,v in A.items()})
for k,v in R.most_common(18):print(k,round(v/1e6,2))
