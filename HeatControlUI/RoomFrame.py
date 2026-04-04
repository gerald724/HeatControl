import threading
from tkinter import Frame, Label, Spinbox, messagebox, ttk
from HeatControlUI.HeatControlRule import HeatControlRule, get_time_rules_for_room
from TimeRules.Database import get_database
from TimeRules.Holidays import get_all_holidays
from TimeRules.language import MONTHS
from datetime import datetime, time, timedelta
from Chart import TemperatureChart
from TimeRules.WeekCanvas import WeekCanvas
from TimeRules.widgets.RepeatButton import RepeatButton

class RoomFrame(Frame):
    room_colors = {
        'Wohnen': "#DF5A9C",
        'Kochen': "#5DB859",
        'Bad': "#3CA3C2",
        'Gerald': "#F0C140",
        'Aussen': "#A9A9A9",
        }
    
    def __init__(self, parent, *args, **kwargs):
        if 'name' in kwargs:
            self.name = kwargs.pop('name')
        if 'db' in kwargs:
            self.db = kwargs.pop('db')

        self.rule_db = get_database()
        super().__init__(parent, *args, **kwargs)
        bg_color = self.room_colors[self.name]
        self.configure(bg=bg_color)
        self.rowconfigure(1, weight=1)
        row = 0
        self.columnconfigure(0, weight=1)

        self.focus_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        weekday = self.focus_date.weekday()  # Monday is 0 and Sunday is 6
        self.focus_date -= timedelta(days=weekday)

        font = ("TkDefaultFont", 10)
        header = ttk.Frame(self)
        header.grid(row=row, column=0, columnspan=1, sticky="ew")
        row += 1
        header.columnconfigure(99, weight=1)        # spacer column for scroll buttons to be right aligned

        self.week_label = ttk.Label(header, text=MONTHS[self.focus_date.month - 1] + self.focus_date.strftime(' %Y (KW%W)'), font=(None, 14))
        self.week_label.grid(row=0, column=0, sticky="w", padx=8, pady=6)

        self.prev_button = RepeatButton(header, text="<", command=self.prev_week, repeat_command=self.prev_week_title_only)
        self.prev_button.grid(row=0, column=100, padx=8)
        self.next_button = RepeatButton(header, text=">", command=self.next_week, repeat_command=self.next_week_title_only)
        self.next_button.grid(row=0, column=101, padx=8)


        self.calendar = WeekCanvas(self, bg='#d0d0d0', targets=[self.name], root_window=self.master.master, 
                                   day_count=7, start_time=time(5,0,0), end_time=time(22,0,0), start_date=self.focus_date, rule_class=HeatControlRule)
        self.calendar.grid(row=row, column=0, columnspan=1, sticky="nsew", padx=0, pady=5)
        row += 1
#        self.bind("<Configure>", self.on_resize)

        self.chart = TemperatureChart(self)
        self.chart.grid(row=row, column=0, columnspan=1, sticky="nsew")
        row += 1
        self._initialized = False
#        if self.name == "Wohnen":
#            timer = threading.Timer(0.2, self.draw)         # der Canvas muss erst in der Loop seine finalen Koordinaten bekommen, um korrekt zu zeichnen
#            timer.start()

    def next_week(self):
        self.focus_date += timedelta(days=7)
        self.draw()

    def next_week_title_only(self):
        self.focus_date += timedelta(days=7)
        self.draw_title()

    def prev_week(self):
        self.focus_date -= timedelta(days=7)
        self.draw()

    def draw(self):
        self.draw_title()
        self.draw_holidays()
        self.draw_rules()

    def prev_week_title_only(self):
        self.focus_date -= timedelta(days=7)
        self.draw_title()

    def draw_title(self):
        self.week_label['text'] = MONTHS[self.focus_date.month - 1] + self.focus_date.strftime(' %Y (KW%W)')

    def draw_rules(self):
        cur = self.rule_db.conn.cursor()
        rules = get_time_rules_for_room(cur, self.name, self.focus_date, self.focus_date + timedelta(days=6))
        for rule in rules:
            rule.draw(self.calendar)

    def on_resize(self, event):
        self.draw()

    def draw_holidays(self):
        holidays = self.rule_db.get_holidays(self.focus_date.date(), (self.focus_date + timedelta(days=6)).date())
        for h in holidays:
            self.calendar.draw_holiday(h[0], h[1])

    def on_first_show(self):
        self.load_data()

    def load_data(self):
        if self.name != "Aussen":
            self.calendar.draw(self.focus_date)
            self.draw_rules()
            self.draw_holidays()

        days = 7
        limit = datetime.now() - timedelta(hours=int(days * 24))
        valuepoints = int(days * 48) # 48 data points per day (every 30 minutes)
        grouping = max(1, int(round(valuepoints / 100)))  # Aim for around 100 points in the chart
        # Spaltennamenr: time,room,delta,heattime,cyclelen,corridor,temp,humidity
        print(f"Loading chart data for room {self.name}, valuepoints {valuepoints}, grouping {grouping}")
        if grouping > 1:
            query = f'SELECT MIN(time) as time, AVG(temp) as avg_temp, AVG(delta) as avg_delta ' \
                    f'FROM (SELECT (ROW_NUMBER() OVER (ORDER BY time) - 1) DIV {grouping} as group_num, ' \
                    f'time, temp, delta FROM Cycles WHERE time >= "{limit}" AND room="{self.name}") as grouped ' \
                    f'GROUP BY group_num ORDER BY time DESC'
        else:
            query = f'SELECT time, temp, delta from Cycles WHERE room="{self.name}" AND time > "{limit}" ORDER BY time DESC'
        rows = self.db.Select(query)
        if rows is None:
            messagebox.showerror("Fehler", f"Datenbankabfrage für Raum {self.name} fehlgeschlagen.")
            rows = []
        self.chart.update_chart([row[0] for row in rows], [row[1] for row in rows], [row[1]+row[2] for row in rows])
