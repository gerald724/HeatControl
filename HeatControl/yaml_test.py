import ConfigReader


def dump_params (par) :
    rooms = ["Bad", "Wohnen", "Kochen", "Gerald", "Aussen" ]
    vars = ["target_temp", "corridor", "cycletime", "night_start", "night_end", "night_diff", "heat_speed" ]
    print ("room    ", end='')
    for v in vars:
        print ("{0}\t".format(v), end='')
    print ("\n--------------------------------------------------------------------")
    for r in rooms :
        print ("{0}\t".format(r), end='')
        for v in vars:
            val = cr.getVar (v, r, 0)
            print ("{0}\t\t".format(val), end='')
        print ("")


cr = ConfigReader.ConfigReader("/mnt/HAB/*.yml")
dump_params (cr)
