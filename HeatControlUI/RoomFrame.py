import threading
from tkinter import Frame, Label, Spinbox, messagebox, ttk
from habutil.HeatControlRule import HeatControlRule, get_time_rules_for_room
from TimeRules.Database import get_database
from TimeRules.Holidays import get_all_holidays
from datetime import datetime, time, timedelta
from HeatControlUI.Chart import TemperatureChart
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

        header = ttk.Frame(self)
        header.grid(row=row, column=0, columnspan=1, sticky="ew")
        row += 1
        header.columnconfigure(99, weight=1)        # spacer column for scroll buttons to be right aligned

        self.week_label = ttk.Label(header, text=self.focus_date.strftime('%B %Y (KW%W)'), font=(None, 14))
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
        self.calendar.draw(self.focus_date)
        self.load_data()

    def next_week_title_only(self):
        self.focus_date += timedelta(days=7)
        self.draw_title()

    def prev_week(self):
        self.focus_date -= timedelta(days=7)
        self.calendar.draw(self.focus_date)
        self.load_data()

    def draw(self):
        self.draw_title()
        self.draw_holidays()
        self.draw_rules()

    def prev_week_title_only(self):
        self.focus_date -= timedelta(days=7)
        self.draw_title()

    def draw_title(self):
        self.week_label['text'] = self.focus_date.strftime('%B %Y (KW%W)')

    def draw_rules(self):
        cur = self.rule_db.conn.cursor()
        rules = get_time_rules_for_room(cur, self.name, self.focus_date, self.focus_date + timedelta(days=7))
        for rule in reversed(rules):        # the rules are sorted by priority and start time, so we have to draw them in reverse order to have the higher priority rules on top
            rule.draw(self.calendar)

    def on_resize(self, event):
        self.draw()

    def draw_holidays(self):
        holidays = self.rule_db.get_holidays(self.focus_date.date(), (self.focus_date + timedelta(days=7)).date())
        for h in holidays:
            self.calendar.draw_holiday(h[0], h[1])

    def on_first_show(self):
        self.load_data()

    def load_data(self):
        days = 7
        end = self.focus_date + timedelta(days=days)
        if self.focus_date > datetime.now():
            rows = []
        else:
            where_clause = f'room="{self.name}" AND time >= "{self.focus_date}" AND time <= "{end}"'
            valuepoints = days * 48 # 48 data points per day (30 min intervals)
            if valuepoints > 500:
                grouping = int(round(valuepoints / 100))
                print(f"Loading chart data for room {self.name}, valuepoints {valuepoints}, grouping {grouping}")
                query = f'SELECT MIN(time) as time, AVG(temp) as avg_temp, AVG(delta) as avg_delta, AVG(heatrate) as avg_heatrate ' \
                        f'FROM (SELECT (ROW_NUMBER() OVER (ORDER BY time) - 1) DIV {grouping} as group_num, ' \
                        f'time, temp, delta, heattime/cyclelen as heatrate FROM Cycles WHERE {where_clause}) as grouped ' \
                        f'GROUP BY group_num ORDER BY time DESC'
            else:
                print(f"Loading chart data for room {self.name}, valuepoints {valuepoints}")
                query = f'SELECT time, temp, delta, heattime/cyclelen from Cycles WHERE {where_clause} ORDER BY time DESC'
            start = datetime.now()
            rows = self.db.Select(query)
            duration = (datetime.now() - start).total_seconds()
            print(f"Chart data for room {self.name} loaded in {duration:.2f} seconds")
            if rows is None:
                messagebox.showerror("Fehler", f"Datenbankabfrage für Raum {self.name} fehlgeschlagen.")
                rows = []
                                # times,                  temperature               heat rate                      target temperature (delta)
        self.chart.update_chart([row[0] for row in rows], [row[1] for row in rows], [row[3]*100 for row in rows], [row[1]+row[2] for row in rows])
