#!/bin/bash
# go.sh 大小 采样 视角...   画完自动拼一张 p.jpg
cd /tmp/t; s=$1; n=$2; shift 2
for v in "$@"; do (CFG=c_停车塔 timeout 560 python3 town_t.py 长桥镇 $v $s $n > o_$v.txt 2>&1 || tail -4 o_$v.txt) & done; wait
grep -l Traceback o_*.txt
