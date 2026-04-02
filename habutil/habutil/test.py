from datetime import datetime
import sys
import NetDrive
import ConfigReader


def dump_params (par) :
    rooms = ["Bad", "Wohnen", "Kochen", "Gerald", "Aussen" ]
    vars = ["target_temp", "corridor", "cycletime", "t:night_start", "t:night_end", "night_diff", "heat_speed" ]
    print ("room    ", end='')
    for v in vars:
        print ("{0}\t".format(v), end='')
    print ("\n--------------------------------------------------------------------")
    for r in rooms :
        print ("{0}\t".format(r), end='')
        for v in vars:
            if v[:2] == "t:" :
                val = cr.getTimeVar(v[2:],r, datetime(1970,1,1,6))
                print ("{0}\t\t".format(val.strftime("%H:%M")), end='')
            else :
                val = cr.getVar (v, r, 0)
                print ("{0}\t\t".format(val), end='')
        print ("")



nd = NetDrive.NetDrive ({"Windows": "//KleinNAS/", "Linux": "/mnt/"})
cr = ConfigReader.ConfigReader ("HAB/*.yml", nd)
dump_params (cr)
for dir in sys.path :
    print ("dir: {0}".format(dir))


