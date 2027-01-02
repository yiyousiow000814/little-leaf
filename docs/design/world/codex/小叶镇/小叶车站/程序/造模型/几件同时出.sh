# 几个部件同时出：bash par.sh '正则1' '正则2' …；只印出错和用时
cd /tmp/t; t=$SECONDS; i=0; rm -f r_par*.log; for k in "$@"; do i=$((i+1)); ONLY="$k" timeout 900 python3 glb_${ST:-sea}.py /tmp/t/${ST:-sea}out/m > r_par$i.log 2>&1 & done; wait; grep -h -A9 "Traceback\|Error" r_par*.log | tail -8; echo 用时 $((SECONDS-t)) 秒 | tee r_par.txt
