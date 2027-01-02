# TUN=名字 bash all.sh：重算模型和环境，只印出错的
cd "$(dirname "$0")"; (python3 mod.py > /tmp/mod_$TUN.log 2>&1 || tail -4 /tmp/mod_$TUN.log) & (python3 env.py > /tmp/env_$TUN.log 2>&1 || tail -4 /tmp/env_$TUN.log); wait; python3 check.py; grep "挡路\|穿过\|陷进" /tmp/mod_$TUN.log
