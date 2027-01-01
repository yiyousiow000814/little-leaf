# 每种东西只画一次：按房间顺序，第一次出现的那间画。逐件清单都出好以后跑
import csv,glob,json
D={};n={}
for r in 'R1 R2 R3 R4 R5 R6 S1 S2 S3 S4 S5 S6 K1 T1 T2 T3 T4'.split():
    for g in glob.glob(f'/室内/k/give/图纸/{r}_*逐件清单.csv'):
        for q in csv.DictReader(open(g,encoding='utf-8-sig')):D.setdefault(q['模型文件'][3:-5],r)
    n[r]=sum(v==r for v in D.values())
json.dump(D,open('/室内/k/kinds.json','w'),ensure_ascii=False);print(len(D),n);assert all(n.values())
