from datetime import datetime, timedelta, time, timezone

from TimeRules.Holidays import get_all_holidays

def dbTimestamp(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")

global_db = None

def get_database():
    global global_db
    return global_db

class RuleDatabase:
    def __init__(self, db=None):
        self.conn = db.conn if db is not None else None
        global global_db
        if global_db is None:
            global_db = self
        
    def initialize(self):
        self.holidays = self.get_holidays()

    def get_calendar_settings(self):
        return 7, time(0,0,0), time(23,59,59)
    
    def occupied(self, event):
        raise NotImplementedError()

    def get_holidays(self):
        return self.holidays

    def get_agent_status(self, agent_name):
        raise NotImplementedError()
    
    def get_holidays(self, start_date, end_date):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS holidays (
                datum TEXT,
                name TEXT NOT NULL)
            """
        )
        cur.execute("SELECT datum, name FROM holidays")
        rows = cur.fetchall()
        return get_all_holidays(rows, start_date, end_date)
