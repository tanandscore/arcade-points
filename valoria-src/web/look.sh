# look.sh <index> <out> [dz] : a picture from inside every room
B="$(cat bot.txt)"; rm -f /tmp/lk*.jpg; TL=600 QL=mid VW=880 VH=495 node run.mjs main.js "" "$B await mission($1,0); ui.page(null);G.play=true; for(let z=${4:-0};z<Math.min(LV.zones.length,${5:-99});z++){ G.cp=z; const c=LV.cps[z]; story.reset(z); pl.tele(c[0]+Math.sin(c[3])*${3:-1},c[1],c[2]+Math.cos(c[3])*${3:-1},c[3]); cam.y=c[3];cam.p=.16;cam.fresh=0; for(let i=0;i<50;i++){await st();} FX.dark=0; lone_(); await pic('lk'+String(z).padStart(2,'0')); } return R_info.render.triangles" 2>&1 | tail -5
python3 - <<P
from PIL import Image,ImageDraw; import glob
F=sorted(glob.glob('/tmp/lk*.jpg')); n=len(F); c=3; W=Image.new('RGB',(660*c,371*((n+c-1)//c)))
for i,f in enumerate(F): W.paste(Image.open(f).resize((660,371)),(660*(i%c),371*(i//c)))
W.save('$2',quality=86); print(n)
P
