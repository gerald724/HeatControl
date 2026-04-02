#!/bin/bash
#cd /home/shares/HAB

read -s -p "Enter Password:" passw
while true;
do
    printf "\033c"
    date
    echo $sqlcmd
    mysql --host=192.168.178.34 --port=3307 --user=guestHAB --password=1234_aAaAaA --database=localHAB -e'select * from RoomParams;'
    read -p "Room Name: " roomname

    case $roomname in 
	g) roomname="Gerald";;
	k) roomname="Kochen";;
	w) roomname="Wohnen";;
	b) roomname="Bad";;
    esac
    echo $roomname

    read -p "Value Name: " valuename
    case $valuename in 
	tt) valuename="target_temp";;
	co) valuename="corridor";;
	cy) valuename="cycletime";;
	ns) valuename="night_start";;
	ne) valuename="night_end";;
	nd) valuename="night_diff";;
	hs) valuename="heat_speed";;
    esac
    echo $valuename

    read -p "Value: " value

    sqlcmd="update RoomParams set $valuename=$value where rname='$roomname';"
    mysql --host=192.168.178.34 --port=3307 --user=localHAB -p$passw --database=localHAB -e"$sqlcmd"
done

