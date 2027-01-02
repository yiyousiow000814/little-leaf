# bash all2.sh 机位…：21 条重做：模型和检查（4 条并行）→ 合零件 → 拍照、走一遍；只印不合格的
cd /home/user/tn/mk; export CAMS="$*"; rm -f /tmp/a2_*
m(){ export TUN=$1;L=../log/$1.log;python3 mod.py >$L 2>&1;for p in env site_ leak near seg;do python3 $p.py >>$L 2>&1;done;grep "漏光\|有洞\|洞里 \|最近\|米 右\|洞身_\|互相\|陷进\|叠在\|挡路\|Error" $L|sed "s/^/$1 /">/tmp/a2_m_$1; }
p(){ export TUN=$1;bash shoot.sh $1 $CAMS;python3 walk.py;(cd ../t/$1/gd;timeout 60 /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --headless --path . -s res://环境/走.gd 2>&1|grep "走 \|ERROR"|grep -v "RID\|resources still\|Pages"|sed "s/^/$1 /"); }
export -f m p
if [ -z "$NOMOD" ];then xargs -a /tmp/all -P4 -I{} bash -c 'm {}' 2>/dev/null;python3 lib.py;fi
xargs -a /tmp/all -P4 -I{} bash -c 'p {} > /tmp/a2_p_{} 2>&1'
cat /tmp/a2_m_* /tmp/a2_p_* > /tmp/all.log;bash bad.sh;echo FIN
