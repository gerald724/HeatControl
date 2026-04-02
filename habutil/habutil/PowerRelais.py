import platform

bRaspi = platform.system() == "Linux"
bRaspi = True

if bRaspi :
    import RPi.GPIO as GPIO
else :
    print ("PowerRelais: Modul INIT")

class PowerRelais :
    def __init__(self, pin) :
        if (pin < 0):
            self.invert = True    # manche Relais schalten genau anders herum 
            self.pin = -pin
        else:
            self.invert = False
            self.pin = pin
        
        self.state = False
        if (bRaspi and self.pin > 0) :
            GPIO.setmode(GPIO.BCM) # GPIO Nummern statt Board Nummern
            GPIO.setup(self.pin, GPIO.OUT) # GPIO Modus zuweisen
        else :
            print ("PowerRelais: PIN INIT{0}".format(pin))
        
    def get_state (self) :
        return self.state

    def set_state (self, state) :
        if (self.pin > 0) :
            if (bRaspi) :
                if state :
                    GPIO.output(self.pin, GPIO.HIGH if not self.invert else GPIO.LOW) # an
    #                    print ("Schalte Pin {0}  AN".format(self.pin))
                else :
                    GPIO.output(self.pin, GPIO.LOW if not self.invert else GPIO.HIGH) # aus
    #                    print ("Schalte Pin {0}  AUS".format(self.pin))
            else :
                print ("PowerRelais: PIN {0} Switch to {1}".format(self.pin, state))
            self.state = state

    def enabled (self) :
        return self.pin > 0


def cleanup () :
    print ("PowerRelais: Modul cleanup")
    if bRaspi :
        GPIO.cleanup ()
