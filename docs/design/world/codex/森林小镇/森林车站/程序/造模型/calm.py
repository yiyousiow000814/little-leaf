# 大面安静：全游戏做模型时共用的几个数（2027-01-01）。放在 from lkit import * 后面执行
# 缝：只比石头、木板深一点点；一块和一块的颜色差很小
import parts as _pt,inspect as _in,lkit as _lk
CALM=dict(块差=.95,木缝=.80)          # 块差：每块颜色的随机差乘多少；缝：缝的颜色 = 材料颜色 x 多少
_v0=_pt.vary
def vary(c,a=.03):return _v0(c,a*CALM['块差'])
# 缝的面：颜色跟石头一样，另外记号（kd .4321 缝、.4331 缝边；墙是 .2321、.2331），出 glb 时写进第二套 UV 的 y，深多少由材质的 q_line、q_joint 决定
_s=_in.getsource(_pt.paving)+_in.getsource(_pt.masonry)
for _a,_b in((", k * .93, .4, o)",", k, .4331, (0, 1, 0))"),("c * .62, .2,","c, .4321,"),("dp = .0035, .006, .010","dp = .004, .007, .004"),("- .011","- .005"),("k * .95, .2, np","k, .2331, np"),("c * .5, .2,","c, .2321,"),("bv, pr = .006, .014, rng.uniform(.0, .008)","bv, pr = .004, .012, rng.uniform(.0, .005)")):
    assert _a in _s,_a;_s=_s.replace(_a,_b)
exec(_s,_pt.__dict__)
for _m in(_pt,_lk):_m.vary=vary;_m.paving=_pt.paving;_m.masonry=_pt.masonry
paving,masonry=_pt.paving,_pt.masonry
