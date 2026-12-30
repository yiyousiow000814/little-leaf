# 高度照线上（Codex 文件夹的高度和楼板都是照这份对过的），只加新小路那一条
import json,shutil
S='/tmp/h/site/';L='/tmp/x/site/'
a=json.load(open(L+'heights.json'));b=json.load(open(S+'heights.json'))
a['road']=a['road'][:3408]+b['road'][3408:] if len(b['road'])>3408 else a['road']
json.dump(a,open(S+'heights.json','w'),ensure_ascii=False,separators=(',',':'));shutil.copy(L+'height.png',S+'height.png')
G='/tmp/h/gamedata/';shutil.copy('/tmp/x/h372.png',G+'高度图_16位.png');shutil.copy('/tmp/x/wh372.png',G+'水面高度图_16位.png');shutil.copy('/tmp/x/hh372s.json',G+'房子高度.json')
print(a['road'][-1],len(a['road']))
