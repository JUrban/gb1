. /project/data/agents/probe/env.sh
i=$1
for ph in main a1 shuffle top warm_p1l3 l3 cold; do
  $P $D/runs.py $ph $i 4 || echo FAILED $ph $i
  if [ $ph = warm_p1l3 ]; then while [ $(ls $D/warm/*_p1l3_conv.pt 2>/dev/null | wc -l) -lt 5 ]; do sleep 10; done; fi
done
echo QUEUE $i DONE
