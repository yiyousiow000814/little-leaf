cd /tmp/h; rm -f q.done; cp world_pre.pkl world.pkl; python3 joints.py > j.log 2>&1; echo EXIT >> j.log; python3 quickpatch.py >> j.log 2>&1; echo OK > q.done
