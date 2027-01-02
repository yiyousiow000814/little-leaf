# 检查两边开的窗板：每扇的高 = 窗洞的高；两边合起来正好盖住窗洞；打开贴墙时不压到隔壁的窗、门和墙角。
# 在 docs/design/world/codex 里跑：python3 共用/窗户/检查窗板.py      有错就列出来，退出码 1
import json,glob,sys
def houses(o):
    if isinstance(o,dict):
        if '编号' in o and isinstance(o.get('外观'),dict):yield o;return
        o=list(o.values())
    if isinstance(o,list):
        for v in o:yield from houses(v)
def gap(h,a,w):
    lw=w['窗板每扇'][0];c,f,l=w['中'],w['面'],w.get('层',1);lo=w.get('底',0);hi=lo+w['高'];at=w.get('墙在');G=[9.]
    for s in(-1,1):
        o=c+s*(w['宽']/2+lw+.02)
        if not w.get('块'):
            if f in'SN' and h.get('宽') and (at is None or abs(at-(0 if f=='S' else h.get('深',0)))<.3):G.append(h['宽']/2-s*o)
            if f in'EW' and h.get('深'):G.append(h['深']-o if s>0 else o)
        for q in(a.get('窗') or [])+(a.get('门') or []):
            if q is w or not isinstance(q,dict) or q.get('面')!=f or q.get('层',1)!=l or q.get('中') is None or not q.get('宽') or q.get('块')!=w.get('块'):continue
            if at is not None and q.get('墙在') is not None and abs(q['墙在']-at)>.3:continue
            b=q.get('底') or 0
            if b>=hi-.02 or b+q['高']<=lo+.02 or (q['中']-c)*s<=0:continue
            G.append((q['中']-o)*s-q['宽']/2-(q.get('窗板每扇') or [0])[0])
    return min(G)
n=0;bad=[]
for f in sorted(set(glob.glob('*/房子/*.json')+glob.glob('*/房子设计/房子/*.json')+glob.glob('*/房子设计/大房子*.json')+glob.glob('*/房子设计/大房子/*.json')+glob.glob('城外/房子/**/*.json',recursive=True))):
    for h in houses(json.load(open(f,encoding='utf-8'))):
        a=h['外观']
        for w in a.get('窗') or []:
            if not isinstance(w,dict) or not w.get('窗板') or '往上撑' in str(w['窗板']) or w.get('面') not in tuple('SNEW') or not w.get('宽'):continue
            n+=1;p=w.get('窗板每扇')
            if not p:bad.append((f,h['编号'],'没有写每扇的大小'));continue
            k=4 if w.get('窗板折') else 2
            if abs(p[1]-w['高'])>.005:bad.append((f,h['编号'],f"窗板高 {p[1]}，窗洞高 {w['高']}"))
            if abs(p[0]*k-w['宽'])>.01:bad.append((f,h['编号'],f"合起来宽 {p[0]*k:.2f}，窗洞宽 {w['宽']}"))
            if gap(h,a,w)<-.01:bad.append((f,h['编号'],f'打开压到别的东西 {gap(h,a,w):.2f} 米'))
print(f'窗板 {n} 组，有问题 {len(bad)}');[print(*b) for b in bad[:40]];sys.exit(bool(bad))
