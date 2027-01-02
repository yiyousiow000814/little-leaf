# TUN=名字 bash look.sh 出.jpg 每行几张 角度…：拍照再拼成一张；有错就不拼
cd "$(dirname "$0")"; o=$1; n=$2; shift 2; rm -f $o; e=$(bash go.sh "$@" | grep -v -i "audio"); echo "$e" | head -12; echo "$e" | grep -q "照片没有更新\|ERROR" && exit 1
cd ${GD:-工作目录/高速/gd}; python3 "$OLDPWD/sheet.py" $o $n $(for i in "$@"; do echo 图_$i.png; done)
