from datetime import datetime
from datetime import timedelta
from tempsensor2 import TempSensor as TempSensor2
from habutil import PowerRelais

# classless helper function
# returns a tuple:
# - boolean: am I in night now
# - float: hours until next change to opposite
# parameters:
# - tstart: datetime (only time-part is used) time, when night starts
# - tend:   datetime (only time-part is used) time, when night ends
def nightCalculator (tstart, tend, t_at = None):
    if t_at == None :
        t_at = datetime.now()
    t_at = t_at.replace (year=1900, month=1, day=1)
    if (t_at > tstart or t_at < tend) :
        bNight = True
        delta = tend - t_at
    else :
        bNight = False
        delta = tstart - t_at
    hDiff = delta.seconds / 3600
    return (bNight, hDiff) 

class Room :
    """ room class owns the sensor and the actor and does the control work """
    
    def __init__(self, db, conf, name, s_pin, a_pin, ino):
        self.name = name
        self.db = db
        self.conf = conf
        self.sensor = TempSensor2 (s_pin, ino)
        self.actor = PowerRelais.PowerRelais (a_pin)
        self.cyclestart = 0
        self.heattime = 0
        self.heatspeed = 0
        self.update_params()
        

    def get_target_temp_at (self, reqTime):
        (bNight, hours_left) = nightCalculator (self.night_start, self.night_end, reqTime)
        if bNight :
            # Nachtphase
            reduction = self.night_diff
            if (self.heatspeed > 0) :
                # Implementierung einer Vorausschau: am Ende der Nachtphase soll target wieder erreicht sein
                # heatspeed gibt an, wieviel Grad Erwärmung pro Stunde erreicht werden können.
                reduction = self.heatspeed * hours_left * -1
#               print ("{0} Grad * {1} Stunden = {2} Reduktion".format(self.heatspeed, night_hours_left, reduction))
                if reduction < self.night_diff:
                    reduction = self.night_diff
#               print ("-> Reduktion = {0}".format(reduction))
#               print ("-> Target = {0}".format(self.target_temp + reduction))
            # ohne Vorausschau wird die verringerte Nachttemperatur angegeben
            return self.target_temp + reduction
        else :
            # Tagphase - immer target
            return self.target_temp

    def get_target_temp (self):
        return self.get_target_temp_at (self.cyclestart)
    
    
    def update_params (self):
        try:
            self.target_temp = self.conf.getVar ("target_temp", self.name, 18)
            self.corridor = self.conf.getVar ("corridor", self.name, 2)
            self.cyclelen = self.conf.getVar ("cyclelen", self.name, 30)
            self.night_start = self.conf.getTimeVar ("night_start", self.name, 20)
            self.night_end = self.conf.getTimeVar ("night_end", self.name, 7)
            self.night_diff = self.conf.getVar ("night_diff", self.name, -5)
            self.heatspeed = self.conf.getVar ("heat_speed", self.name, 0.5)
        except:
            self.db.create_error (self.name, "Cannot read room params from Config-File")
          
        
    def start_cycle (self) :
        self.cyclestart = datetime.now()
        self.update_params()

        values = self.sensor.read ()
        temp = float(values[0])
        hum = float(values[1])
        diff = 0
        if (self.actor.enabled()):
            if (temp < 5) :
                temp = self.get_target_temp()             # Sonderfall: Sensor funktioniert nicht -> besser nicht heizen, als dauerheizen -> Heizung aus
            diff = self.get_target_temp() - temp
            if (diff < 0) :                          # it's already too warm
                self.heattime = 0                      # don't heat during this cycle
                self.actor.set_state (False)        # switch heating off
            elif (diff > self.corridor) :    # it's by far too cold
                self.heattime = self.cyclelen      # completely heat during this cycle 
                self.actor.set_state (True)         # switch heating on
            else :
                if (self.corridor > 0) :
                    self.heattime = self.cyclelen * diff / self.corridor
                else :
                    self.heattime = 0;
                self.actor.set_state (True)              # switch heating on
        print ("{0},T: CY,{1},{2:.2f},{3:.2f},{4:.2f}%,{5:.2f}".format(self.cyclestart.strftime("%d.%m.%Y %H:%M:%S"),self.name, temp, self.get_target_temp(),self.heattime/self.cyclelen*100,hum))
#        print ("{0},T: CY,{1},{2},{3},{4},{5}".format(self.cyclestart.strftime("%d.%m.%Y %H:%M:%S"),self.name, temp, self.get_target_temp(),self.heattime, self.cyclelen))
        self.db.create_cycle(self.name, diff, self.heattime, self.cyclelen, self.corridor, temp, hum)

        
    def loop_routine (self) :
        curtime = datetime.now()

        if (self.cyclestart == 0 or curtime > self.cyclestart + timedelta(minutes = self.cyclelen)) :
            self.start_cycle()
        else :
            elapsed  = (curtime - self.cyclestart).total_seconds() / 60
            if (elapsed > self.heattime) :
                self.actor.set_state (False)    # switch heating off
