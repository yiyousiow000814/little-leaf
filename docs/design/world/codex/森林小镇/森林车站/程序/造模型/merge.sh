# 新出的森林模型换进场景用的文件夹
cd /tmp/t/gdc; for f in src_new/*.glb; do case $f in *大树*) ;; *) cp $f src_forest/;; esac; done; cp 动/* src_forest/lift/; cp pack.json signs.json lift_move.json src_forest/
