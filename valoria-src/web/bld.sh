cd /home/claude/val/web; npx esbuild src/main.js --bundle --format=esm --outfile=public/main.js "$@" 2>&1 | grep -iE "error|warn" -A6
if [ "$BAKE" ]; then TL=150 QL=low VW=320 VH=200 node run.mjs main.js "nolight=1" 'await savefile("dump.json",JSON.stringify(dump())); return 1' && cd .. && python3 py/bake.py $NS; fi
