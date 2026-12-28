# waits for the build, then the steps after it: $1 = state
cd /tmp/h; until [ -e fin.done ]; do sleep 2; done
bash /tmp/bt/jsall.sh /tmp/h/site && python3 /tmp/bt/vegfix.py /tmp/bt/$1.pkl site/veg.png && bash /tmp/bt/regroup/run.sh /tmp/h/site/veg.png > /tmp/bt/regroup/run.log 2>&1 && cp /tmp/h/site/veg.png /tmp/h/gamedata/veg.png && node sz.js > sz.log 2>&1; python3 -W ignore sitefloor.py > sf.log 2>&1; python3 things.py > th.log 2>&1; grep -c fgate site/things.js; python3 /tmp/bt/homefix.py; node ui.js | tail -n 1; grep -c Traceback /tmp/h/*.log | grep -v ":0"; echo AFTERDONE
