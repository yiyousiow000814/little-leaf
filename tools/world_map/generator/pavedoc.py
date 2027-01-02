# the paving handbook as Markdown: /tmp/h/pave/paving.md, and with the hidden valley in a part of its own
from pavespec import R,NOTES
W={'大马路':'9 到 15 米','街道':'6 到 9 米','巷子':'4 到 6 米','人行道':'2 到 3 米','步道':'3 到 4 米','广场':'看地方'}
def size(s):
    if not s['长']: return '整片'
    f=lambda v:f'{v*100:.0f}'
    return f"{f(s['长'])} × {f(s['宽'])} 厘米"
o=['# 各地区铺面手册','','路、人行道和广场用什么材料，街道家具是什么样子。地图照这份资料来画，以后搭真实场景也用它。全部是提案，可以改。','','## 全部地区都一样的','']
o+=['- '+t for t in NOTES['通用']]+['','### 从一个地区走到另一个地区','']+['- '+t for t in NOTES['换区']]
o+=['','### 路有多宽','','| 种类 | 宽 |','| --- | --- |']+[f'| {k} | {v} |' for k,v in W.items()]
for n,r in R.items():
    o+=['',f'## {n}','',r['感觉'],'','| 用在哪里 | 铺法 | 一块多大 | 颜色 | 缝 | 样子 |','| --- | --- | --- | --- | --- | --- |']
    for k,s in r['面'].items(): o.append(f"| {k} | {s['铺法']} | {size(s)} | {'、'.join(f'`{c}`' for c in s['颜色'])} | `{s['缝']}` | {s['说明']} |")
    o+=['']+[f'- **{k}**：{r[k]}' for k in('路缘石','水沟盖','护栏','路灯','长椅','垃圾桶','台阶','桥面','停车场','风吹日晒','修补')]
s='\n'.join(o)+'\n'
open('/tmp/h/pave/paving.md','w').write(s);print(len(s))
