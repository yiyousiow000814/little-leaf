# bash all.sh 名单文件 机位…：一批隧道一次跑完（4 条并行），全文写 /tmp/all.log，只印不合格的
L=$1; shift; cd /home/user/tn/mk; xargs -a $L -P4 -I{} bash one.sh {} "$@" > /tmp/all.log 2>&1; bash bad.sh
