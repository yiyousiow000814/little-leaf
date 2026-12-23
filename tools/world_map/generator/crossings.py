# wrapper: the rule set of crossings_new.py; if it stops, everything is put back and the earlier rules are used
import copy as _cp,traceback as _tb
_sv=(list(PT),list(BL),[dict(a) for a in AR],[dict(l) for l in LN],list(W['surf']['mk']),dict(NT))
try: exec(open('/tmp/h/crossings_new.py').read())
except Exception:
    _tb.print_exc();print('CROSSINGS NEW FAILED');PT[:]=_sv[0];BL[:]=_sv[1];AR[:]=_sv[2];LN[:]=_sv[3];W['surf']['mk']=_sv[4]
    exec(open('/tmp/h/crossings_old.py').read())
