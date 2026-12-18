import platform

bRaspi = platform.system() == "Linux"

if bRaspi :
    import RPi.GPIO as GPIO
    import board
    import adafruit_dht
else :
    print ("TempSensor: Modul INIT")

import time
import datetime
import sys

class TempSensor :
    def __init__(self,pin,powpin) :
        self.pin = pin
        self.powpin = powpin
        self.last_vals = (22,0)
        self.errcount = 0
        if bRaspi :
            GPIO.setmode(GPIO.BCM) # GPIO Nummern statt Board Nummern
            if (self.powpin > 0) :
                GPIO.setup(powpin, GPIO.OUT) # GPIO Modus zuweisen
                GPIO.output(self.powpin, GPIO.HIGH) # an
                time.sleep(4)
            if (self.pin > 0) :
                print ("Real TempSensor: PIN INIT{0}".format(pin))
                pin_obj = getattr(board, f"D{self.pin}")   # BCM pin -> board.Dxx
                self.dhtDevice = adafruit_dht.DHT22(pin_obj, use_pulseio=False)
                if self.dhtDevice is None :
                    print ("TempSensor: Fehler bei der Initialisierung des DHT22 Sensors an PIN {0}".format(pin))
                else:
                    print ("TempSensor: DHT22 Sensor an PIN {0} initialisiert".format(pin))
        else :
            print ("TempSensor: PIN INIT{0}".format(pin))


    def __del__(self) :
        if (self.pin > 0) :
            print ("TempSensor: PIN EXIT{0}".format(self.pin))
        if bRaspi :
            self.dhtDevice.exit()


    def read (self) :
        if (self.pin == 0) :
            return self.last_vals
        
        if (self.powpin > 0 and bRaspi) :
                GPIO.output(self.powpin, GPIO.HIGH) # an
                time.sleep(4)
        try:
            if bRaspi :
                ret =(self.dhtDevice.temperature, self.dhtDevice.humidity)
            else :
                ret = (20.2, 51.7)
            self.last_vals = ret
            self.errcount = 0
            
        except RuntimeError as e:
            self.errcount += 1
            print ("{2}:ERR{0}: {1}".format(self.errcount, e, datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")), file=sys.stderr)
            pass
            
        if bRaspi :
            GPIO.output(self.powpin, GPIO.LOW) # aus
        return self.last_vals
        
