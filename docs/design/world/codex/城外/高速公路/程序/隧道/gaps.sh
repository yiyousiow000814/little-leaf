# TUN=名字 bash gaps.sh：分成一段一段一起查 浮着、空白牌；只印不合格的和合计。全部写在 缝.txt
cd "$(dirname "$0")"; O=${TNOUT:-工作目录/高速/out/}$TUN; D=$(mktemp -d); N=$(python3 -c "import json;print(max(4,round(json.load(open('$O/尺寸和位置.json'))['长']/48)))")
DK=$(python3 -c "import json;j=json.load(open('$O/尺寸和位置.json'));print('|'.join(sorted({str(int(x/j['长']*$N)+i) for x in j['逃生门'] for i in(0,1,2)})))")
{ [ -n "$DK" ] && echo "逃生门|门扇|门臂|^(洞身|牌子).*_($DK)\$ 逃生门|门扇|门臂"; for n in 左 右; do for k in $(seq $N); do echo "${n}_($((k-1))|$k|$((k+1)))\$ ${n}_$k\$"; done; done; PA=$(python3 -c "import json;print(*json.load(open('$O/尺寸和位置.json'))['洞口'])"); set -- $PA "$1"; echo "^(洞口|路边|护坡|盖土)_$1|^洞身.*_1\$ 路边 盖土,洞身,洞口,护坡"; echo "^(洞口|路边|护坡|盖土)_$2|^洞身.*_$N\$ 路边 盖土,洞身,洞口,护坡"; } > $D/l
nl $D/l | xargs -P $(nproc) -L1 sh -c 'timeout 170 python3 gaps.py '"$O/灯和牌子.glb $O/栏杆.glb $O/洞身.glb $O/洞口.glb $O/盖土.glb"' --块 "$1" --只看 "$2" --靠着 "${3:-洞身,凹洞,盖土,洞口,路边,护坡}" > '$D'/o$0 2>&1 || echo "没跑完 $1" >> '$D'/o$0'
cat $D/o* > $O/缝.txt; grep -h "不合格\|没跑完\|Error" $O/缝.txt | sort | uniq | head -${3:-16}; grep -h 拆成 $O/缝.txt | awk -F'[ ，]+' '{a+=$2;b+=$5;c+=$8} END{print "拆成",a,"件，浮着",b,"组，空白牌",c,"块"}'
