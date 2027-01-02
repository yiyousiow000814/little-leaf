# 绿洲：出全部模型、拼场景。结果写进 r_all.txt
cd /tmp/t; rm -f r_all.txt; ST=oas bash par.sh '月台_|护栏|栏杆影|铁轨|圆顶|布棚|灯罩' '土墙|门窗|木柱|椰枣|花' '屋里|宽台阶' '土桥|踏步|椅子|院子和广场|电梯零件' > r_a1.txt 2>&1; (python3 scene_r.py oasis; bash cp_oas.sh) > r_a2.txt 2>&1; (cat r_a1.txt r_a2.txt; echo fin) > r_all.txt
