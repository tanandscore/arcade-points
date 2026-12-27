# allbots.sh "<indices>" out : one line a mission
for i in $1; do bash botrun.sh $i; done > $2 2>&1; echo END >> $2
