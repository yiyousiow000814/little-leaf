"""Use a shared camera window for both clips. Only spatial crops, no frame interpolation."""
from CompareService import ff,g,u,label,root
import csv,subprocess
with (root/'Saved/FxReference/one/service.csv').open() as f:
    positions=list(csv.reader(f))
parts=[(0,137,14,'清洁工上岗'),(119,143,2,'顾客进门与落座'),(262,46,10,'服务员接单'),
       (1777,154,10,'转向、取餐与上菜'),(2160,111,10,'端饮品回桌'),(3177,88,2,'起身去结账'),
       (3285,151,10,'收盘后送洗'),(3314,153,2,'顾客离店'),(3457,151,10,'返回餐桌')]
labels=[]
inputs=[]
chain=[]
total=0
# Sequentially trim both sources, using the same reference positions for both.
for i,(a,n,col,title) in enumerate(parts):
    seq=[]
    for k in range(a,a+n):
        x,y=map(float,positions[k][col:col+2])
        cx=640+55.15*(x-y-1.35)
        cy=472+27.58*(x+y-10.25)-73
        seq.append((max(0,min(832,round(cx-224))),max(0,min(520,round(cy-140)))))
    # Apply identical frame-indexed crops.
    for j,movie in enumerate([g,u]):
        inputs+=['-ss',f'{a/30:.7f}','-threads','2','-i',movie]
        def expression(axis):
            def tree(start,end):
                if end-start==1:return str(seq[start][axis])
                if len({row[axis] for row in seq[start:end]})==1:return str(seq[start][axis])
                mid=(start+end)//2
                return f"if(lt(n,{mid}),{tree(start,mid)},{tree(mid,end)})"
            return tree(0,n)
        chain.append(f"[{2*i+j}:v]trim=end_frame={n},setpts=N/(30*TB),crop=448:280:'{expression(0)}':'{expression(1)}':exact=1,scale=768:480:flags=lanczos,setsar=1[k{2*i+j}]")
    chain.append(f'[k{2*i}][k{2*i+1}]hstack[m{i}]')
    labels.append(label(title,'(w-tw)/2',15,23,'fff3ce',f'between(n,{total},{total+n-1})'))
    total+=n
chain.append(''.join(f'[m{i}]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=1:a=0,pad=1536:540:0:60:0x233e36,drawbox=766:60:4:480:0x233e36:fill,'+','.join([label('Godot   原版',24,13,24,'deebd8'),label('UE5   迁移版',1318,13,24,'deebd8'),*labels])+'[movie]')
graph=root/'Saved/Review/Walk.ffgraph'
graph.write_text(';'.join(chain),encoding='utf8')
subprocess.run([ff,'-v','error','-y',*inputs,'-/filter_complex',graph.name,'-map','[movie]','-an','-preset','fast','-threads','8','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','Walk-Focus.mp4'],check=True)
check=subprocess.check_output([ff,'-v','error','-xerror','-progress','pipe:1','-i','Walk-Focus.mp4','-f','null','-'],text=True)
assert f'frame={total}' in check.splitlines()
print('PASS',total)
