#!/bin/bash
cd /mnt/HAB/dev/HeatControl/tools
while true;
do
    printf "\033c"
    date
    mysql --host=192.168.178.34 --port=3307 --user=guestHAB --password=1234_aAaAaA --database=localHAB -e'select * from Cycles where time>NOW()-20000 order by room, time;'
    sleep 120
done

