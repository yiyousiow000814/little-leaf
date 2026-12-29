"""Compare 56 districts and Cape at identical X/Z anchors, including side gates."""
from pathlib import Path
from collections import Counter
import csv
import sys

def read(file):
    rows=csv.reader(file.read_text(encoding='utf-8-sig').splitlines())
    next(rows)
    result={}
    for row in rows:
        key=tuple(row[i] for i in [0,1,3,5,7])
        if key in result:raise ValueError(('ambiguous',key))
        result[key]=row
    return result

def compare(previous,folder):
    old=read(previous)
    new=read(folder/'entrances.csv')
    if old.keys()!=new.keys():
        raise ValueError(('different entrances',list(old.keys()^new.keys())[:10]))
    gone=[]; moved=[]
    for key in sorted(new):
        before,after=old[key],new[key]
        if before[2]=='pass' and after[2]!='pass':gone.append(key)
        if before[2]!=after[2] or before[6]!=after[6] or before[-1]!=after[-1]:
            moved.append([*key,before[6],after[6],before[2],before[-1],after[2],after[-1]])
    print('entries',len(old),'changes',len(moved),'states',Counter((r[7],r[9])for r in moved))
    with (folder/'revision.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('区 房号 类型 东 南 旧门高程 新门高程 旧结果 旧阻挡 新结果 新阻挡'.split())
        w.writerows(moved)
    # Never silently discard a baseline pass, even if replaying the old
    # geometry also exposes the same obstruction in a full physics batch.
    if gone:raise SystemExit('Review previous passes against original batches: '+str(gone))

if __name__=='__main__':
    compare(Path(sys.argv[1]),Path(__file__).resolve().parents[2]/'docs/design/godot3d/homes/doorway')
