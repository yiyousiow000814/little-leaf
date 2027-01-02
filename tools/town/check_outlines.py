"""Read-only #740 export audit. Run from repo root with a git revision and an output directory."""
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import shapely as sh
from shapely.geometry import shape


def audit(rev, dest):
    src='docs/design/world/codex'
    def git(*args):
        return subprocess.check_output(['git',*args])
    files=git('ls-tree','--name-only','-r','-z',rev,'--',src).decode().split('\0')
    paths=sorted(k for k in files if k.endswith('/地图/路面.geojson'))
    issue=[]
    total=Counter()
    for k in paths:
        place=k.split('/')[-3]
        rows=json.loads(git('show',rev+':'+k))['features']
        total[place]=len(rows)
        for idx,row in enumerate(rows,1):
            geom=shape(row['geometry'])
            if geom.is_valid:continue
            reason=sh.is_valid_reason(geom)
            parts=re.fullmatch(r'(.+)\[([^ ]+) ([^]]+)\]',reason)
            kind,x,y=parts.groups() if parts else (reason,'','')
            # Record only the first reported defect of each feature. No writing
            # back to source; even a zero-area contact can stop polygon unions.
            issue.append([place,idx,row['properties'].get('material',''),kind,x,y])
    counts=Counter(line[0] for line in issue)
    dest.mkdir(parents=True,exist_ok=True)
    for name,columns,data in (
        ('outline',['地区','路面要素序号（从1起）','材质','校验结果','X','Y'],issue),
        ('by_place',['地区','路面要素总数','未通过数'],[[k,n,counts[k]] for k,n in total.items()])):
        with (dest/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
            writer=csv.writer(fp,lineterminator='\n')
            writer.writerow(columns)
            writer.writerows(data)
    print(len(paths),sum(total.values()),len(counts),len(issue),counts.most_common(6))
    print(Counter(item[3] for item in issue))


if __name__=='__main__':
    audit(sys.argv[1],Path(sys.argv[2]))
