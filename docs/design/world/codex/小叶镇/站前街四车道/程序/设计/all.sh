cd /tmp/x/v6
( python3 -W ignore geo5b.py > log_5.txt 2>&1 ) & ( W=102.4,262,b python3 -W ignore geo6.py > log_b.txt 2>&1 ) & bash runw.sh a e >/dev/null; wait; python3 -W ignore merge_b.py|cut -c1-60
bash runw.sh c d f i >/dev/null; bash runw.sh g h j k >/dev/null
grep -h "Error\|没地方\|放不下" log_?.txt; tail -qn1 log_?.txt | cut -c1-60
