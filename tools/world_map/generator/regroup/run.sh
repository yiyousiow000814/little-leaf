# wild trees gathered at brooks, field edges and in small woods (user 2026-12-28 15:51); $1 = veg.png, changed in place. Runs after vegfix.py
set -e
cd /tmp/bt/regroup; cp "$1" veg.png; python3 -W ignore gload.py > gload.log 2>&1; python3 -W ignore regroup.py > regroup.log 2>&1; python3 -W ignore chk.py > chk.log 2>&1; python3 -W ignore fin.py > fin.log 2>&1; cp veg_new.png "$1"; cat regroup.log chk.log fin.log
