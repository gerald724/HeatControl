#!/bin/bash
cd /home/shares/HAB
while true;
do
    tail --lines=200 Arduino.log >Arduino.tmp
    printf "\033c"
    date
    echo  "Gerald:--------------------------------"
    grep --binary-files=text -s -v Invalid Arduino.tmp | grep --binary-files=text -s Gerald | tail --lines=3
    echo  "Bad:--------------------------------"
    grep --binary-files=text -s Bad Arduino.tmp | tail --lines=3
    echo  "Kochen:--------------------------------"
    grep --binary-files=text -s Kochen Arduino.tmp | tail --lines=3
    echo  "Wohnen:--------------------------------"
    grep --binary-files=text -s Wohnen Arduino.tmp | tail --lines=3
    echo  "Aussen:--------------------------------"
    grep --binary-files=text -s -v Invalid Arduino.tmp | grep --binary-files=text -s Aussen | tail --lines=2
    echo  "Luftdruck: --------------------------------"
    tail --lines=5 Weather.log
    inotifywait -q --event modify Arduino.log Weather.log
done

