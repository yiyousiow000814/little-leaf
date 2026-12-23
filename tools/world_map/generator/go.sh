# go.sh <point>: build again from that point and wait
cd /tmp/h; : > b.log; echo > go_$1; for i in $(seq 1 2300); do sleep .25; grep -q '^END' b.log && break; done; grep "NO \|rror\|File\|END" b.log e.log | cut -c1-300
