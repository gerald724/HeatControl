passw=Python_73-pI
sqlcmd="update RoomParams set target_temp=24 where rname='Bad';"
mysql --host=192.168.178.34 --port=3307 --user=localHAB -p$passw --database=localHAB -e"$sqlcmd"
sqlcmd="update RoomParams set target_temp=22 where rname='Kochen';"
mysql --host=192.168.178.34 --port=3307 --user=localHAB -p$passw --database=localHAB -e"$sqlcmd"
sqlcmd="update RoomParams set target_temp=22 where rname='Wohnen';"
mysql --host=192.168.178.34 --port=3307 --user=localHAB -p$passw --database=localHAB -e"$sqlcmd"
