from tkinter import ttk, Spinbox, StringVar

from TimeRules.ColorScale import ColorScale
from TimeRules.TimeRule import TimeRule

def get_time_rules_for_room(cur, room_name, from_date, to_date):
    cmd = "SELECT id, target, start, end, repeat_days, valid_to, comment, priority, " + HeatControlRule().get_db_column_names() + " FROM time_rules"
    cmd += " WHERE target=%s AND (((start BETWEEN %s AND %s) OR (end BETWEEN %s AND %s) OR (start <= %s AND end >= %s))"
    cmd += " OR (repeat_days IS NOT NULL AND start <= %s AND (valid_to IS NULL OR valid_to >= %s)))"
    cur.execute(cmd, (room_name, from_date, to_date, from_date, to_date, from_date, to_date, from_date, to_date))
    rows = cur.fetchall()
    rules = []
    for row in rows:
        rule = HeatControlRule()
        rule.from_row(row)
        rules.append(rule)
    rules.sort(key=lambda r: (r.priority, r.start))
    return rules


class HeatControlRule(TimeRule):
    def __init__(self):
        super().__init__()
        self.temperatur = 21.0

    @staticmethod
    def get_db_column_definition():
        return "temperatur REAL NOT NULL,"
    
    @staticmethod
    def get_db_column_names():
        return "temperatur"
    
    @staticmethod
    def get_db_column_placeholders():
        return " %s"
    
    def from_row_additional(self, additional_data):
        self.temperatur = additional_data[0]

    def to_db_row_additional(self):
        return (self.temperatur,)
    
    def display_text(self):
        return f'{self.temperatur:.1f}°C'

    def create_ui(self, parent, font=None):
        frame = ttk.Frame(parent)
        label = ttk.Label(frame, text="Temperatur:", font=font)
        label.grid(row=0, column=0, sticky='w')
        self.entry = Spinbox(frame, font=font, from_=5.0, to=30.0, increment=0.5, format="%.1f", width=10, command=self.update_value)
        self.entry.delete(0, 'end')
        self.entry.insert(0, str(self.temperatur))
        self.entry.grid(row=0, column=1, sticky='ew')
        frame.columnconfigure(1, weight=1)
        return frame
    
    def get_color(self):
        scale = ColorScale(minAngle=240, maxAngle=500, minValue=15.0, maxValue=25.0)
        return scale.valueToColor(self.temperatur)
    
    def update_value(self):
        try:
            self.temperatur = float(self.entry.get())
        except ValueError:
            pass

