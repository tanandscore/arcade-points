set -e; cd /home/claude/dwtown/web; cat p_head.js p_world.js p_dust.js p_audio.js p_game.js p_main.js > main.js
npx esbuild main.js --bundle --minify --format=esm --outfile=public/main.js 2>&1 | grep -iE "error|warn" -A6 || true
cp ../gl/town.bin.gz public/town.bin; cp ../gl/town.json public/; cp ../gl/char/*.glb public/c/; cp ../gl/h/*.glb public/c/
B=$(cat public/town.bin public/town.json public/c/*.glb | wc -c); V=$(cat public/main.js public/town.bin public/c/*.glb index.src.html | md5sum | cut -c1-8); sed "s/@B@/$B/;s/@V@/$V/g" index.src.html > public/index.html; echo bytes $B v $V
