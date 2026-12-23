cd /tmp/h; : > e.log; rm -f chain.done fin.done; python3 export.py > e.log 2>&1; echo END2 >> e.log; bash chain.sh; python3 pack.py > pack.log; echo OK > fin.done
