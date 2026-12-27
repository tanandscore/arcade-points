# bakeq.sh a|b : two of these share the list between them
cd /home/claude/val/web; K=$1; mkdir -p /tmp/bq; while read i id; do [ "$i" -lt "${2:-12}" ] && continue; [ "$i" -gt "${3:-67}" ] && continue; mkdir /tmp/bq/$id 2>/dev/null || continue; bash bakef.sh $i $id 30 > /tmp/bq/$id.txt 2>&1; echo "$id $(tail -1 /tmp/bq/$id.txt)" >> /tmp/bq/log; done < /tmp/ids.txt; echo "END $K" >> /tmp/bq/log
