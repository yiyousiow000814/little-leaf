# 全部重算一遍：re1.sh 一批一批；最后合并、修盲道、算东口
cd /tmp/x/v6
( W=102.4,262,b python3 -W ignore geo6.py > log_b.txt 2>&1 ) & bash runw.sh a c d >/dev/null; wait
bash runw.sh e f g h >/dev/null; bash runw.sh i j k > /dev/null
python3 -W ignore merge_b.py | cut -c1-60; cd ../pk; python3 merge.py | tail -c 20; python3 -W ignore tactfix.py abcdefghijk; cd ../v6; python3 -W ignore geo_z.py >/dev/null; python3 -W ignore pokeadd.py; cd ../pk; python3 -W ignore tactfix2.py abcdefghijkz; for w in a b c d e f g h i j k; do python3 -W ignore tactck.py $w; done; cd ../v6; python3 -W ignore checkmarks.py | tail -1; python3 -W ignore lamps.py | tail -4 | cut -c1-200; python3 -W ignore edgefile.py | tail -1 | cut -c1-80; grep -h "补小洞\|Error" log_?.txt | tr '\n' ' '; echo REDONE
