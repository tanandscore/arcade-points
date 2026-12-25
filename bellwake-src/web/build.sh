set -e; cd /home/claude/bell/web; npx esbuild src/main.js --bundle --minify --format=esm --outfile=public/main.js 2>&1 | grep -iE "error|warn" -A8 || true
mkdir -p public/v; [ -f public/vo.bin ] && mv public/vo.bin ../vo/vo.bin; rm -f public/v/*; split -b 1500000 -d -a 2 --additional-suffix=.bin ../vo/vo.bin public/v/
B=$(cat $(find public -type f ! -name index.html ! -name main.js) | wc -c); V=$(cat public/main.js index.src.html public/c/* | md5sum | cut -c1-8); sed "s/@B@/$B/;s/@V@/$V/g" index.src.html > public/index.html; echo bytes $B v $V
