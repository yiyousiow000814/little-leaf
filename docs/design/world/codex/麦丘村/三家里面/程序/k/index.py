# 图纸都画完以后：对一遍有没有漏，写「每件物品在哪一页」，每家合成 PDF
import csv,glob,json,re,os,sys
from PIL import Image
G='/室内/k/give/图纸/';HS={'11082':['R1','R2','R3','R4','R5','R6'],'11051':['S1','S2','S3','S4','S5','S6','K1'],'11084':['T1','T2','T3','T4']}
SK=('门套','门洞','门槛','梁','窗_白框','玻璃_窗','墙_','地_','顶_','踢脚','护墙板','玻璃','瓷砖','靠墙木条','门框','窗台','烟罩','梁_')
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
H={r:h for h,L in HS.items() for r in L};page={};bad=[];tot=0
for r in H:
    big=int(re.search(r'大件 (\d+) 小件 (\d+)',open(f'/室内/k/ld_{r}').read()).group(1));ks=[]
    for q in rd(glob.glob(f'{G}{r}_*每件物品的色号.csv')[0]):
        if q['物品'] not in ks:ks.append(q['物品'])
    for i,k in enumerate(ks):page[k]=(r,i+1 if i<big else big+(i-big)//4+1)
    n=len(glob.glob(f'{G}物品细部_{r}/*.png'));want=big+-(-(len(ks)-big)//4)
    if n!=want:bad.append(f'{r} 页数 {n} 应该 {want}')
part={q['物品'] for r in H for q in rd(f'{G}{r}_零件表.csv')};seen={};cnt={}
for r in H:
    for q in rd(glob.glob(f'{G}{r}_*逐件清单.csv')[0]):
        k=q['模型文件'][3:-5];tot+=1;seen.setdefault(k,{}).setdefault(r,[]).append(q['编号'])
        if '!!' in q['画在哪张图']:bad.append('没画到 '+q['编号'])
for k in seen:
    if not k.startswith(SK) and k not in page:bad.append('没有细部 '+k)
    if k not in part:bad.append('没有零件 '+k)
with open(G+'每件物品在哪一页.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['物品','模型文件','细部图','色号和零件','用在哪里'])
    for k,v in sorted(seen.items(),key=lambda z:page.get(z[0],('Z',0))):
        p=page.get(k);r=p[0] if p else next(x for x in H if x in v);w.writerow([re.sub(r'_[^_]*换.*$','',k).replace('动_',''),f'模型/{k}.gltf',f'物品细部_{p[0]}/细部_{p[1]:02d}.jpg' if p else '看房间的墙图',f'{r}_零件表.csv','；'.join(f'{H[x]} '+'、'.join(L) for x,L in v.items())])
print('摆了',tot,'件；不同的物品',len(seen),'；有细部图',len(page),'；零件表有',len(part));print('问题',len(bad),bad[:30])
if 'pdf' in sys.argv:
    for h,L in HS.items():
        P=[p for r in L for p in sorted(glob.glob(f'{G}{r}_[1-6]_*.png'))]+[p for r in L for p in sorted(glob.glob(f'{G}物品细部_{r}/*.png'))]
        I=(Image.open(p).convert('RGB') for p in P);a=next(I);a.save(f'{G}{h}_室内图纸.pdf',save_all=True,append_images=I,resolution=200,quality=82);print(h,len(P),'页',os.path.getsize(f'{G}{h}_室内图纸.pdf')>>20,'MB')
