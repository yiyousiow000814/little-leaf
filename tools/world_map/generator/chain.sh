cd /tmp/h; python3 netpatch.py > np.log 2>&1; python3 netends.py >> np.log 2>&1
cd /tmp/h; while ! grep -q END2 e.log; do sleep 3; done
python3 gamedata.py > gd.log 2>&1; node bake.js > bk.log 2>&1; python3 regions.py > rg.log 2>&1; for t in ui ht tu hubt; do node $t.js > t_$t.log 2>&1; done; echo CHAIN > chain.done
