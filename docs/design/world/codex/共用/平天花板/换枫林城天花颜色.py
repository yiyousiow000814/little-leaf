# 在 docs/design/world/codex/ 里跑一次：python3 共用/平天花板/换枫林城天花颜色.py
# 只换 枫林城/房子设计/房子/*.json 里 天花 的两个颜色，别的一个字都不动。再跑一次不会变。应该是 794、787、784 户
import glob,re,collections
T={'#7d5a42':'#b8926a','#8f6a4c':'#bf9a73','#a57f5c':'#c7a47e'};n=collections.Counter()
for f in sorted(glob.glob('枫林城/房子设计/房子/*.json')):
    s=open(f,encoding='utf-8',newline='').read()
    def k(m):n[m[2]]+=1;return f'{m[1]}"{T[m[2]]}"{m[3]}"{T[m[2]]}"'
    t=re.sub(r'("天花": ?\[)"(#7d5a42|#8f6a4c|#a57f5c)"(, ?)"\2"',k,s)
    if t!=s:open(f,'w',encoding='utf-8',newline='').write(t)
print(dict(n))
