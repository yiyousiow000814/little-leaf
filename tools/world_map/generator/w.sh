cd /tmp/h; python3 build.py > b.log 2>&1 && python3 export.py > e.log 2>&1; echo END >> b.log; tail -2 e.log >> b.log
