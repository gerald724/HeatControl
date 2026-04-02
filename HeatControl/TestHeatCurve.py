import sys
import datetime
import room
import MySQLdatabase
import ConfigReader

db = MySQLdatabase.HeatControlDataBase()
conf = ConfigReader.ConfigReader("/mnt/HAB/*.yml")
if (len (sys.argv) < 2) :
    room = room.Room (db, conf, "Gerald", 0, 0, 0)
else :
    room = room.Room (db, conf, sys.argv[1], 0, 0, 0)
    
tm = datetime.datetime.now()

print ("Uhrzeit  Solltemp.(Grad)")

for i in range (0, 24) :
    tm = tm.replace(hour = i)
    print ("{0}: {1:.1f}".format(tm.strftime("%H:%M:%S"), room.get_target_temp_at (tm)))
    
    
