sleep 3; while pgrep -f "batch3.sh f b d" >/dev/null || pgrep -f batch4.sh >/dev/null; do sleep 2; done
bash /tmp/x/batch3.sh i
