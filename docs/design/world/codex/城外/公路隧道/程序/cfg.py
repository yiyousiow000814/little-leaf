"""每条隧道的参数。TUN=名字 python3 mod.py"""
import os
T={
 '环林公路_2739':dict(road=1969,a=2739.,b=2949.,org=(4140.,2860.),口=('东口','西口'),NS=[(50,1),(100,-1),(155,1)],EX=[25,75,128,182],名='环林一号隧道'),
 '东望公路_140':dict(road=2520,a=140.,b=570.,名='东望一号隧道'),
}
KEY=os.environ.get('TUN','环林公路_2739');Q=T[KEY]
ROOT='/home/user/tn/t/'+KEY+'/';OUT=ROOT+'out/';os.makedirs(OUT,exist_ok=True)
