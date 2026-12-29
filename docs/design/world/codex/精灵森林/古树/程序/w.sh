cd /tmp/w; for i in $(seq 108); do tail -1 go.log | grep -q "^END" && break; sleep 1; done; grep "rror\|line\|检查\|没接\|缺\|太陡\|头接\|fixt" go.log; sleep 1; python3 jiancha.py
