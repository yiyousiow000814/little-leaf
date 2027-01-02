# bash 全部补.sh 船夹 放稳后的夹子 存到的夹子 ：除了里面三份、Duet 在做的三条和天鹅船，每条补背面
for f in "$1"/模型/*.glb; do n=$(basename "$f" .glb); case $n in *_里面|千层湾_稻船|共用_救援船|极光湾*|小叶镇_天鹅船) continue;; esac; s=$f; [ -f "$2/$n.glb" ] && s=$2/$n.glb; if [ $n = 湖尾村_小渔船 ]; then echo "$s $3/$n.glb 网"; else echo "$s $3/$n.glb"; fi; done | xargs -P4 -L1 ${PY:-python3} 补背面.py
