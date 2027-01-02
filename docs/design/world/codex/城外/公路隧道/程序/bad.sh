# 从 /tmp/all.log 只挑不合格的
grep -v "没有地面 0 碰到 0\|盖土进到洞里 0\| 0 \[\]\| {}\|漏光 0\|洞顶最近\|godot-cpu\|^$\|^DONE\|洞身_1 " /tmp/all.log | awk '/洞身_/{split($0,a,/[\[,\]]/);d=a[2]-a[4];e=a[3]-a[5];if(d<0)d=-d;if(e<0)e=-e;if(d<2&&e<2)next}{print substr($0,1,180)}'; echo "走完 $(grep -c 走道左 /tmp/all.log) 条"
