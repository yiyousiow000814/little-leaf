# TUN=名字 bash all2.sh：模型、外面、检查一次做完，只印不合格
export TUN; python3 mod.py > /tmp/mod_$TUN.log 2>&1 || tail -4 /tmp/mod_$TUN.log; python3 env.py>/tmp/env_$TUN.log 2>&1 || tail -3 /tmp/env_$TUN.log; python3 check.py|tail -${N:-8}; python3 crack.py|grep -v "看得穿 0 "
