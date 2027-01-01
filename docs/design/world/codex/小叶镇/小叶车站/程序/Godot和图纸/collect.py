# 找出做一座车站要的全部程序和数据：python3 collect.py 起点… -> 列表
import re,os,sys
def scan(st):
    seen=[];todo=list(st);data=set()
    while todo:
        f=todo.pop()
        if f in seen or not os.path.exists(f):continue
        seen.append(f);s=open(f,errors='ignore').read()
        for m in re.findall(r'(?:^|[;\n ])(?:import|from) ([\w, \u4e00-\u9fff]+)',s):
            for n in re.split(r'[, ]+',m):
                for d in('/tmp/t/','/tmp/t/kitst/','/tmp/','/tmp/t/gds/','/tmp/t/gdp/'):
                    p=d+n+'.py'
                    if n and os.path.exists(p):todo.append(p);break
        for p in re.findall(r"""['"](/(?:tmp|mnt/project-files)/[^'"{}%*]+)['"]""",s):
            if os.path.isfile(p):(todo.append(p) if p.endswith(('.py','.sh')) else data.add(p))
    return seen,sorted(data)
if __name__=='__main__':
    a,b=scan(sys.argv[1:])
    for f in a+b:print(os.path.getsize(f)//1024,f)
