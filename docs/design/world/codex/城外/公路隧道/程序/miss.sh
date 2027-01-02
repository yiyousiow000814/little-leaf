# bash miss.sh 机位…：21 条里照片比模型旧的，补拍（4 条并行）；印还缺几张
cd /home/user/tn/mk; C="$@"; need(){ for k in $(cat /tmp/all); do m=""; for a in $C; do [ ../t/$k/gd/图_$a.png -nt ../t/$k/out/洞身.glb ] || m="$m $a"; done; [ -n "$m" ] && echo "$k$m"; done; }
need | xargs -P4 -L1 bash shoot.sh > /tmp/miss.log 2>&1; echo "还缺 $(need | wc -w)"; need | head
