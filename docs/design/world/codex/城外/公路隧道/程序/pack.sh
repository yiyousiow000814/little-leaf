# bash pack.sh 名字…：抄到交付的文件夹，再核对
D=/mnt/project-files/story/公路隧道; cd /home/user/tn
cp gd/公路隧道/共用/*.gd gd/公路隧道/共用/*.gdshader gd/公路隧道/共用/零件.glb $D/给Codex/公路隧道/共用/
for k in "$@"; do mkdir -p $D/给Codex/公路隧道/$k; cp -r t/$k/gd/公路隧道/$k/. $D/给Codex/公路隧道/$k/; cp t/$k/out/地图要让开的.json $D/给Codex/地图要让开的_$k.json; find $D/给Codex/公路隧道/$k -name "*.import" -delete; done
cp 说明.md $D/; cp 图纸/G-0*.png 图纸/公路隧道_图纸.pdf 图纸/色号.csv $D/图纸/; cp mk/*.py mk/*.sh $D/程序/; cp gd/环境/* $D/程序/测试环境/
sleep 10; for k in "$@"; do diff -rq -x '*.import' -x 牌子.png t/$k/gd/公路隧道/$k $D/给Codex/公路隧道/$k; done; echo 核对完; du -sh $D/给Codex
