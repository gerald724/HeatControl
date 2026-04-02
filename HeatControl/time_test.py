import datetime
import ConfigReader

cr = ConfigReader("/mnt/HAB/dev/HeatControl/*.yaml")
default =   datetime.datetime.strptime("7:00", "%H:%M")
start = cr.getVal("start_time", "Hallo", default) 
print (start)
