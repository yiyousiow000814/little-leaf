# the drawing programs of the live map plus the changes of this version -> $1
for f in paint sprites world marks; do cp /tmp/x/site_src/$f.js $1/; done
python3 /tmp/bt/js154.py $1; python3 /tmp/bt/js157.py $1; python3 /tmp/bt/js156.py $1; python3 /tmp/bt/js158.py $1; python3 /tmp/bt/js159.py $1; python3 /tmp/bt/js160.py $1; python3 /tmp/bt/js161.py $1; python3 /tmp/bt/js162.py $1; python3 /tmp/bt/js163.py $1; python3 /tmp/bt/js164.py $1; python3 /tmp/bt/js165.py $1; python3 /tmp/bt/js166.py $1; for f in paint sprites world marks; do node --check $1/$f.js; done
