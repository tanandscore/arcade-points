# hq.sh "<m z dx cy>;..." out : close pictures at full quality
OUT="$2"; B="$(cat bot.txt)"; i=0; rm -f /tmp/hq*.jpg; IFS=';' read -ra SP <<< "$1"; L=""; for s in "${SP[@]}"; do set -- $s; L="$L[$1,$2,$3,${4:-0},'hq$i'],"; i=$((i+1)); done
TL=${TL:-560} QL=${Q:-high} VW=1280 VH=720 node run.mjs main.js "" "$B let M0=-1; for(const[m,z,dx,cy,n]of [$L]){ if(m!==M0){await mission(m,m?z:-1);M0=m;} ui.page(null);G.play=true;G.intro=0; G.cp=m?z:-1; const c=m?LV.cps[z]:[0,0,z,0]; if(m)story.reset(z); pl.tele(c[0]+Math.sin(c[3])*dx,c[1],c[2]+Math.cos(c[3])*dx,c[3]); cam.y=c[3]+cy;cam.p=.12;cam.fresh=0; for(let i=0;i<60;i++)await st(); for(const q of['hud','sub','hint','toast'])document.getElementById(q).style.display='none'; FX.dark=0; lone_(); await pic(n); } return window.err2||1" 2>&1 | tail -2
python3 - "$OUT" $i <<'P'
from PIL import Image; import sys
n=int(sys.argv[2]); W=Image.new('RGB',(1920,540*((n+1)//2)))
for i in range(n):
    try: W.paste(Image.open(f'/tmp/hq{i}.jpg').resize((960,540)),(960*(i%2),540*(i//2)))
    except Exception as e: print(e)
W.save(sys.argv[1],quality=90)
P
