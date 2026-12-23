"""Pure candidate receipt/descriptor boundary only. Not an authority broker or a way to run anything."""
from pathlib import Path
import json,hashlib,re,math
from validate_candidate import verify,need,load,h,PACK,SEAL
D=Path(__file__).resolve().parent
DESCRIPTOR='a9b366227c2c152bbe5a22967fa17c9482885eea41c3adc9c98b41affc9ad40d'
SCHEMA='LL723C1-isolated-result-v1'
def input_descriptor(b):
 need(type(b) is bytes and len(b)<16384 and h(b)==DESCRIPTOR)
 return load(b)
def captime(*,provider_issued,provider_expires,now_epoch,elapsed_browser_ms,elapsed_container_ms,elapsed_host_ms):
 # The caller supplies actual protected-run and independent monotonic measurements, NEVER child fields.
 for n in [provider_issued,provider_expires,now_epoch,elapsed_browser_ms,elapsed_container_ms,elapsed_host_ms]:need(type(n) in (int,float) and math.isfinite(n))
 need(provider_expires==provider_issued+600 and provider_issued<=now_epoch<provider_expires)
 need(0<=elapsed_browser_ms<36500 and 0<=elapsed_container_ms<44000 and 0<=elapsed_host_ms<45000 and elapsed_browser_ms<=elapsed_container_ms<=elapsed_host_ms)
def check_shape(out):
 need(type(out) is bytes and 0<len(out)<=10000);z=load(out)
 need(type(z) is dict and set(z)=={'schema','browser','software','capability','receiptLine'})
 need(z['schema']==SCHEMA and z['browser']=='Chrome/154.0.8037.97' and z['capability'] is True)
 need(type(z['software']) is str and re.fullmatch('[ -~]{1,256}',z['software']) and re.search('swiftshader|llvmpipe|softpipe|software rasterizer',z['software'],re.I))
 s=z['receiptLine'];need(type(s) is str and len(s.encode('utf8'))<=8192 and re.fullmatch('[ -~]+',s))
 return s.encode('ascii')
def receipt_layer(out,pack,seal,descriptor):
 # ONLY a trusted future broker, after actual fresh once-only admission, immutable input verification,
 # sandbox/capability and release success, may call this. The child cannot self-authorize.
 cfg=input_descriptor(descriptor);need(cfg['fixed_site']['pack']['sha256']==PACK and cfg['receipt']['seal_sha256']==SEAL)
 b=check_shape(out);need(verify(b,pack,seal,expect_web=True));return True

def finalize(out,pack,seal,descriptor,*,clock,child_exit,clean):
 # Call only from the existing trusted host after all prior gates, durable once admission and all cleanup succeeded.
 # These observations are host-owned arguments, not fields accepted from a child envelope.
 need(type(child_exit) is int and child_exit==0 and clean is True)
 captime(**clock)
 return receipt_layer(out,pack,seal,descriptor)
