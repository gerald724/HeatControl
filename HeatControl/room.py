from datetime import datetime, timedelta
from habutil.tempsensor2 import TempSensor as TempSensor2
from habutil import PowerRelais
from habutil.HeatControlRule import get_time_rules_for_room
from TimeRules.BerlinTimeZone import now_berlin

class Room :
    """ room class owns the sensor and the actor and does the control work """
    
    def __init__(self, db, name, s_pin, a_pin, ino):
        self.name = name
        self.db = db
        self.sensor = TempSensor2 (s_pin, ino)
        self.actor = PowerRelais.PowerRelais (a_pin)
        self.heattime = 0
        self.heat_speed = db.get_heat_speed(name)       # Grad pro Stunde
        self.current_temp = 20.0
        self.cycle_start = None
        self.cycle_len = 30         # Minuten
        self.corridor = self.heat_speed * self.cycle_len / 60.0        # Grad, ab dem es sich lohnt, die Heizung auf volle Leistung zu schalten, anstatt nur teilweise zu heizen
        self.rules = []      
        
    def load_rules(self, look_ahead_hours=24):
        cur = self.db.conn.cursor()
        jetzt = now_berlin()  # MEZ
        self.rules = get_time_rules_for_room(cur, self.name, jetzt, jetzt + timedelta(hours=look_ahead_hours))

    # ermittelt die Zieltemperatur für die nächsten 48 Stunden und berechnet, ob bereits jetzt eine Anhebung der Temperatur notwendig ist, um die Zieltemperatur zum richtigen Zeitpunkt zu erreichen
    def get_target_temperature(self, look_ahead_hours=24):
        self.load_rules(look_ahead_hours)
        max_target = 0.0
        jetzt = now_berlin()  # MEZ
        for minutes_ahead in range(0, 60*look_ahead_hours, self.cycle_len): # bis zu look_ahead_hours Stunden in die Zukunft schauen, in Schritten von cycle_len
            target_temp = self.get_target_temperature_at(jetzt + timedelta(minutes=minutes_ahead))
            now_needed = target_temp - (self.heat_speed * (minutes_ahead / 60.0))
 #           print (f"Target temperature for room {self.name} at {(jetzt + timedelta(minutes=minutes_ahead)).strftime('%d.%m. %H:%M')}: {target_temp} -> {now_needed}°C")
            if now_needed > max_target:
                max_target = now_needed
        return max_target

    # ermittelt die Zieltemperatur für einen bestimmten Zeitpunkt auf Basis der gültigen Regeln
    def get_target_temperature_at(self, at_time):
        ret = 12.0
        for rule in self.rules:
            if rule.applies_at(at_time):
                ret = rule.temperatur
                break
        return ret
    
    def check_new_cycle (self):
        if self.cycle_start is None or (now_berlin() - self.cycle_start).total_seconds() > self.cycle_len * 60 or self.rules_changed():
            self.start_cycle()
            self.cycle_start = now_berlin()

    def rules_changed(self):
        cur = self.db.conn.cursor()
        cur.execute('SELECT MAX(last_modified) FROM time_rules WHERE target = %s', (self.name,))
        row = cur.fetchone()
        if row is not None:
            last_modified = row[0]
            last_modified = last_modified.replace(tzinfo=self.cycle_start.tzinfo) if last_modified is not None else None
            return last_modified is not None and (self.cycle_start is None or last_modified > self.cycle_start)
        return False

    def start_cycle (self) :
        self.cycle_start = now_berlin()

        values = self.sensor.read ()
        temp = float(values[0])
        hum = float(values[1])
        diff = 0
        tt = 0
        if (self.actor.enabled()):
            tt = self.get_target_temperature()
            if (temp < 5) :
                temp = tt             # Sonderfall: Sensor funktioniert nicht -> besser nicht heizen, als dauerheizen -> Heizung aus
            diff = tt - temp
            if (diff < 0) :                          # it's already too warm
                self.heattime = 0                      # don't heat during this cycle
                self.actor.set_state (False)        # switch heating off
            elif (diff > self.corridor) :    # it's by far too cold
                self.heattime = self.cycle_len      # completely heat during this cycle 
                self.actor.set_state (True)         # switch heating on
            else :
                if (self.corridor > 0) :
                    self.heattime = self.cycle_len * diff / self.corridor
                else :
                    self.heattime = 0;
                self.actor.set_state (True)              # switch heating on
        print ("{0},T: CY_NEW,{1},{2:.2f},{3:.2f},{4:.2f}%,{5:.2f}".format(self.cycle_start.strftime("%d.%m.%Y %H:%M:%S"),self.name, temp, tt,self.heattime/self.cycle_len*100,hum))
        self.db.create_cycle(self.name, diff, self.heattime, self.cycle_len, self.corridor, temp, hum)

        
    def loop_routine (self) :
        curtime = now_berlin()

        if (self.cycle_start is None or self.rules_changed() or curtime > self.cycle_start + timedelta(minutes = self.cycle_len)) :
            self.start_cycle()
        else :
            elapsed  = (curtime - self.cycle_start).total_seconds() / 60
            if (elapsed > self.heattime) :
                self.actor.set_state (False)    # switch heating off
    