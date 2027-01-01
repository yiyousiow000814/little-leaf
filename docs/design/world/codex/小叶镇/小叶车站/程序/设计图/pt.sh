cd /tmp/t; for v in "$@"; do CFG=c_小叶车站 timeout 900 python3 town_s.py 小叶镇 $v 1.5 36 > ol_$v.txt 2>&1; done; echo done > pt.done
