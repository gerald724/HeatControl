#!/usr/bin/env python
import os
import sys
from habutil import PowerRelais
from room import Room
import time
import datetime
from habutil import MySQLdatabase
import socket
import traceback


def main(): 
    myhost = socket.gethostname()
    print('HeatControl starting on ' + myhost)
    db = MySQLdatabase.HeatControlDataBase()
    try:
        if (myhost == "HeatControl") :
            bad = Room (db, "Bad", 2, -16, 17)         # Board Pins 3, 36, 11
            kochen = Room (db, "Kochen", 3,-20, 27)    # Board Pins 5, 38, 13
            wohnen = Room (db, "Wohnen", 4, -21, 22)   # Board Pins 7, 40, 15
            
        else :
            gerald = Room (db, "Gerald", 3, 18, 2)  # GPIO3: braunes Kabel an Temp-Sensor weiss; 
                                                        # GPIO2: rotes Kabel an Sensor rot
                                                        # GPIO18 Aktor braunes Kabel + irgendwo Power und Ground 
            aussen = Room (db, "Aussen", 27, 0, 17)  # GPIO27: weisses Kabel an Temp-Sensor blau
                                                        # GPIO17: schwarzes Kabel an Temp-Sensor rot  
    except Exception as error: # work on python 3.x
        timestamp = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        print(f"{timestamp}: Exception occurred: {error}", file=sys.stderr)
        traceback.print_exc()        

    while True:
        if (myhost == "HeatControl") :
            bad.loop_routine ()
            kochen.loop_routine ()
            wohnen.loop_routine ()
        else :
            gerald.loop_routine ()
            aussen.loop_routine ()

        sys.stdout.flush()    
        time.sleep(5)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        # here you put any code you want to run before the program 
        # exits when you press CTRL+C
        print ("Interrupted by user")
        
    except Exception as e: # work on python 3.x
        # this catches ALL other exceptions including errors.
        # You won't get any error messages for debugging
        # so only use it once your code is working
        timestamp = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        print ("{0}:Exception occurred: {1}".format(timestamp, str(e)), file=sys.stderr)
        traceback.print_exc()        

    finally:
        PowerRelais.cleanup() # this ensures a clean exit  
