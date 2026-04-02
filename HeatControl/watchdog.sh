#!/bin/bash

function ensureRunning () 
{
	if ps -f -C python3 | grep $1.py >/dev/null
	then
		echo "$1 läuft"
	else
		echo "$1 läuft nicht"
		python3 $1.py 1>>log/trace_$host.log 2>>log/error_$host.log &
        if ps -f -C python3 | grep $1.py >/dev/null
        then
            echo "$1 erfolgeich gestartet"
        else
            echo "$1 konnte nicht gestartet werden"
        fi
	fi
}

cd $(dirname $0)
host=$(hostname)
echo $host
while true
do
	date
    ensureRunning HeatControl
    if [ "$host" = "geraldsraspi" ];	then
        ensureRunning Weatherlog
	fi
	if [ "$1" != "nocron" ];	then
		exit 0
	fi
	sleep 30
done

