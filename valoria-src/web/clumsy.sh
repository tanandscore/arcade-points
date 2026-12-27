B="$(cat bot.txt)"; for m in $1; do TL=200 QL=low VW=320 VH=200 node run.mjs main.js "nolight=1" "$B return await clumsy($m)" 2>&1 | grep -v "^    at" | tail -4 | cut -c1-1800; done
