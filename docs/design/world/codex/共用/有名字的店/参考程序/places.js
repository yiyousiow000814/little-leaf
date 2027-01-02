// 各个地方交回来的家具，都从这里转过去。只看型号后面的 @：
// @云 jia_yun  @雪 jia_xue  @沙 sha_furn+sha_big  @红 ho_furn  @星 xing  @眠 @晴 cunjia+cunjia2  @叶 leaf+leafbig  @麦 mai+maibig
// @岛 is_furn  @店 dian（有名字的店和大建筑专用）
// @枫 @樱 @鹤 在 room.js 的 PLACES；@桥 @鹿 在 more.js、deer.js、deer2.js；@海 和没有 @ 的在 room.js
import {setSeed} from './kit.js';
import {YUN,arcItem} from './jia_yun.js';
import {XUE} from './jia_xue.js';
import {furnSha} from './sha_furn.js';
import './sha_big.js';
import {furnHo} from './ho_furn.js';
import {furn2} from './xing.js';
import {CUN,SIGN} from './cunjia.js';
import {CUN2} from './cunjia2.js';
import {LEAF,LBIG,LTOP} from './leaf.js';
import {MAI,MBIG,MTOP} from './mai.js';
import {MAIB} from './maibig.js';
import {furnIs} from './is_furn.js';
import {DIAN} from './dian.js';
const PI=Math.PI;
// 颜色三排：木头、布、小东西
export const PALS={'@眠':[['#8a6a4c','#b08a5e','#6f5038'],['#3f5a70','#8c4a3a','#6f7a4a'],['#3f5f86','#b5533c','#d9a441','#7a8f5a','#e9dcc0','#6a4a5a']],
'@晴':[['#cdb48c','#a9835a','#8f8a80'],['#5f8f98','#c9654a','#e3c26a'],['#5b86a8','#d9654a','#e2b84c','#7fa07a','#f0e8d8','#8f7fae']],
'@村':[['#8a6a4c','#b08a5e','#6f5038'],['#3f5a70','#8c4a3a','#6f7a4a'],['#3f5f86','#b5533c','#d9a441','#7a8f5a','#e9dcc0','#6a4a5a']],
'@叶':[['#c79f6b','#a97f52','#d8bd92'],['#86a88c','#d8b25e','#8fa6b8'],['#c8694f','#6f9a7a','#e0b252','#7d9cb8','#e0a594','#efe2c4']],
'@麦':[['#8f6a42','#a77b4c','#6f5236'],['#7f9a86','#a8583f','#c9b489'],['#b5523c','#e0b252','#6f8f6a','#8a6b52','#efe2c4','#6f8799']]};
export const placeOf=q=>{const k=(q.型号.match(/@[^@]+$/)||[''])[0];if(k)return k;const n=q.型号.split('_')[0];if(SIGN[n]||CUN2[n])return'@村';return LTOP[n]?'@叶':MTOP[n]?'@麦':''};
export const KT={云:{"绷着纸的大风筝和竹架": "kite", "挂着半成风铃的圆架": "chime", "绷着被面的圆绷架": "quilt", "挂满灯的木架": "lamp", "绳卷和备用桥板的架子": "bridge", "分信的格子柜": "mail", "灯的名册台和一排小灯": "star", "擦亮的船灯架": "ferry", "朝着山下看的望远镜": "stargazer", "一叠软垫和小台阶": "fly", "卷着的雾网和滴水漏斗": "fog", "一排量雨的铜筒": "rain", "育苗的层架": "seed", "纺车和一篮羊毛": "spin", "立着的织机": "weave", "一排帽子木模": "hat", "弯铜槽的木模和铁砧": "copper", "石片堆和小凿台": "slate", "绞绳的木轮和绳": "rope", "作业和模型的格子柜": "school", "蒸笼塔和大锅": "cake", "炒茶的锅灶和竹匾": "tea", "拆下来的旧缆车座椅": "cable", "摊着星图的圆桌": "student", "旧的小风琴": "music", "绣花的高背椅和小几": "elder", "叠起来的矮凳和小孩椅": "big", "还没拆完的箱子": "couple"},
雪:{"砌到一半的小炉和瓷砖架": "stove", "挂矿灯和旧名册的架子": "mine", "冰锯和冰夹架": "ice", "一排空壶和雪样筒": "snow", "一格一格的石头大柜": "ore", "奶酪架和压板": "cheese", "温着大铜壶的台子": "inn", "缆车票夹和小模型": "lift", "刨滑雪板的长台": "ski", "绑着弯木的雪橇架": "sled", "毛线大架子": "knit", "一排木靴楦的台子": "boot", "给小羊睡的木栏": "sheep", "劈柴墩和斧架": "wood", "挂满木铲的墙架": "shovel", "挂着黑麦饼的长杆": "rye", "木头大织机": "weave", "刻刀台和一群木头动物": "carve", "旧钟和绕好的钟绳": "bell", "一排盖着石头的菜缸": "pickle", "绳子和担架雪橇": "rescue", "孩子作业和雪花图的柜子": "teach", "红绿号志灯架": "train", "挂蜡烛的架子和蜡锅": "candle", "晾草的木格架": "herb", "画到一半的花柜和颜料": "paint", "两把并排的靠炉椅": "elder", "一整墙的小格子和名牌钩": "big", "小滑雪板和奖牌架": "kids"}};
const seed=t=>{let e=7;for(const c of t)e=(e*31+c.charCodeAt(0))%99991;setSeed(e)};
const mtn=(K,s,q,T_)=>{if(q.弧){const n=q.型号.replace(/@.*/,'').split('_').pop();seed(q.型号);if(s.top==null)s.top=2.9;return(K.arc||arcItem)(s,q.东西,q.弧.心?q.弧:{心:[0,-q.弧.外],...q.弧},q.高,Math.max(0,'ABC'.indexOf(n)),{th:0})}const[a,b,c,d]=q.范围,w=c-a,l=d-b,T={后:[a,b,0,w,l],前:[c,d,PI,w,l],左:[c,b,PI/2,l,w],右:[a,d,-PI/2,l,w]}[q.背靠||'后'],m=q.型号.replace(/@.*/,'').split('_'),i=/^\d+$/.test(m[1])?+m[1]:Math.max(0,'ABCDEF'.indexOf((m[1]||'A')[0])),f=K.BIG[T_[q.东西]]||K.F[q.东西]||K.F[m[0]];if(!f){console.log('Error 没有画：'+q.型号);return}
 seed(q.型号);if(s.top==null)s.top=q.高>1.9?2.9:2.6;s.at(T[0],T[1],q.底||0,T[2],()=>f(s,T[3],T[4],q.高,i,{th:0,q:{型:i,瓷砖:i,...q}}))};
// @店：有名字的店和大建筑专用的一件一件
const dian=(s,q)=>{const[a,b,c,d]=q.范围,w=c-a,l=d-b,T={后:[a,b,0,w,l],前:[c,d,Math.PI,w,l],左:[c,b,Math.PI/2,l,w],右:[a,d,-Math.PI/2,l,w]}[q.背靠||'后'];seed(q.型号);const f=DIAN[q.东西];if(!f)throw new Error('没有画 '+q.型号);s.at(T[0],T[1],q.底||0,T[2],()=>f(s,T[3],T[4],q.高))};
// 整件自己画完的，回 true
export function whole(s,q,k){if(k=='@沙')furnSha(s,q);else if(k=='@红')furnHo(s,q);else if(k=='@星')furn2(s,q);else if(k=='@云')mtn(YUN,s,q,KT.云);else if(k=='@雪')mtn(XUE,s,q,KT.雪);else if(k=='@岛')furnIs(s,q);else if(k=='@店')dian(s,q);else return false;return true}
// 在 room.js 的 put 里面画的，回 true
export function part(s,q,k,L,D,hh,n,nm,o){
 if(k=='@眠'||k=='@晴'||k=='@村'){const f=CUN2[n]||((q.招牌||k=='@村')&&SIGN[n])||CUN[n];if(!f)return false;f(s,L,D,q.高,o.wd,o.C);return true}
 if(k!='@叶'&&k!='@麦')return false;
 const big=q.招牌&&(LBIG[LTOP[nm]]||MBIG[MTOP[nm]]);if(big){big(s,L,D,q.高,o.wd,o.CS);return true}
 const f=(k=='@麦'&&(MAI[n]||MAIB[n]))||LEAF[n];if(!f)return false;f(s,L,D,hh,o);return true}
