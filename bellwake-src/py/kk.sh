cd /home/claude/bell/py
for n in "$@"; do timeout 60 python3 look.py ../web/public/c/${n%:*}.glb /tmp/k_${n%:*}.jpg ${n#*:} >/dev/null 2>&1; done; python3 -c "
import sys
from PIL import Image
L=[a.split(':')[0] for a in sys.argv[1:]]; I=[Image.open(f'/tmp/k_{n}.jpg').resize((1000,365)) for n in L]; W=Image.new('RGB',(2000,366*((len(L)+1)//2))); [W.paste(i,((k%2)*1000,(k//2)*366)) for k,i in enumerate(I)]; W.save('/tmp/k.jpg')" "$@"
