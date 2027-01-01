cd /tmp/lv; rm -f rc_done; rm -rf rb0; mv rb rb0; mkdir -p rb; export OMP_NUM_THREADS=1
W(){ p=$1; (timeout 5400 python3 exp.py $p) > rl/$p.log 2>&1; echo $? >> rl/$p.log; bash one2.sh $p; }
export -f W
mkdir -p oldrl; for p in $(tac places.txt | grep -v 麦丘村); do mv rl/$p.log oldrl/ 2>/dev/null; done
tac places.txt | grep -v 麦丘村 | xargs -P 4 -I{} bash -c 'W {}'; echo fin > rc_done
