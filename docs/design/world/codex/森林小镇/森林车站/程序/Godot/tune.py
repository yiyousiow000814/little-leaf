# 一份参数，三组：白天屋外、白天和晚上屋里、晚上屋外。程序和 Codex 都读这一份
import json,sys
屋外=dict(smode=1,lit_k=[1.26,1.10,.86],q_sun=.84,shade_sky=[.385,.45,.51],shade_low=[.68,.62,.55],q_up=1.19,q_edge=[.05,.95],blur=3.,q_line=1.,q_joint=.55,q_rail=.45,q_rim=.22,q_wood=1.,q_haze=.22,q_hz=[170.,300.],q_cloud=0.,q_cov=.47,q_off=[0.,0.],q_detail=.5,q_fade=.8,q_leaf=.6,q_sat=.66,q_eave=.5,q_side=.9,q_gold=1.,q_air=.095,sun=[292,40],pan=60.)
屋里=dict(q_win=1.,q_pool=.8,q_foot=1.5)
Q=dict(屋外,**屋里)
时刻={'早上':dict(q_haze=.42,q_hz=[40.,170.],q_hazec=[.74,.74,.68],sun=[98,24],sun_k=[1.06,.94,.74],day_sky=[.90,.95,1.04],hour=8.,sky=dict(c0=[1.,.945,.86],c1=[.985,.93,.86],c2=[.84,.90,.93],c3=[.61,.80,.92],c4=[.42,.66,.86],c5=[.26,.49,.76],cloud_lit=[1.,.965,.90],cloud_mid=[.95,.92,.90],cloud_low=[.78,.81,.88],fog=[.97,.92,.86])),
'傍晚':dict(sun=[272,13],sun_k=[1.12,.74,.42],day_sky=[.70,.64,.80],hour=17.7,q_air=.10,sky=dict(c0=[1.,.80,.55],c1=[1.,.735,.53],c2=[.965,.665,.57],c3=[.74,.60,.70],c4=[.48,.53,.75],c5=[.27,.36,.63],cloud_lit=[1.,.80,.62],cloud_mid=[.90,.62,.58],cloud_low=[.56,.48,.64],fog=[.96,.70,.55]))}
时刻['晚上']=dict(sun=[215,42],sun_k=[.15,.225,.44],day_sky=[.125,.20,.41],hour=21.,q_rail=0.,q_pool=1.5,stars=1.,q_gold=0.,q_haze=.30,q_hz=[60.,200.],sky=dict(c0=[.20,.29,.46],c1=[.165,.25,.42],c2=[.125,.20,.37],c3=[.09,.155,.315],c4=[.065,.12,.265],c5=[.04,.075,.19],cloud_lit=[.33,.41,.58],cloud_mid=[.235,.31,.48],cloud_low=[.15,.21,.37],fog=[.19,.27,.43]))
_z=时刻['早上']
时刻['早上']=dict(_z,sun=[108,27],q_pool=0.,q_glow=.12,q_win=1.12)
时刻['傍晚']=dict(时刻['傍晚'],west=-25.)
if __name__=='__main__':json.dump([['调' if not k else k,dict(Q,**(时刻[k] if k else {}))] for k in (sys.argv[1:] or [''])],open('/tmp/t/gdc/试.json','w'),ensure_ascii=False)
