# bakem.sh <index> <id> <rays>
cd /home/claude/val/web; TL=300 QL=low VW=320 VH=200 node run.mjs main.js "nolight=1" "await mission($1,0); await savefile(\"dump$2.json\",JSON.stringify(dump())); return [LV.s.dens,LV.s.lw,LV.s.g.userData.vb,LV.lamps.length]" && cd .. && python3 py/bake3.py ${3:-32} $2 && python3 py/lpack.py web/public/light$2 && rm -f /tmp/dump$2.json
