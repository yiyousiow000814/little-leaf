bash /tmp/tn/mk/go.sh "$@" 2>&1 | grep -E "SHADER|SCRIPT" -A4|head
python3 - "$@" <<'P'
import sys
from PIL import Image
for i,n in enumerate(sys.argv[1:]):Image.open(f'/tmp/tn/gd/图_{n}.png').convert('RGB').save(f'/tmp/tn/v{i}.jpg',quality=90)
P
