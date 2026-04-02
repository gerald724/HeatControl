from tkinter import Frame, Label, Spinbox, messagebox
from datetime import datetime, timedelta
from Chart import TemperatureChart

def TimeSpinBox (parent, **kwargs):
    """Create a Spinbox for time selection in HH:MM format"""
    spinbox = Spinbox(parent,
                      values=tuple(f"{h:02d}:{m:02d}" for h in range(24) for m in range(0, 60, 15)),
                      width=8,
                      wrap=True,
                      **kwargs)
    return spinbox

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
        if 'data' in kwargs:
            self.data = kwargs.pop('data')
        if 'db' in kwargs:
            self.db = kwargs.pop('db')
        super().__init__(parent, *args, **kwargs)
        bg_color = self.room_colors[self.name]

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=1)
        self.columnconfigure(3, weight=1)
        self.columnconfigure(4, weight=1)
        self.configure(padx=10, pady=10, bg=bg_color)

        self.param_names = ['target_temp', 'night_start', 'night_end', 'night_diff']
        column_names = ["", "Zieltemperatur", "Beginn der Nacht", "Ende der Nacht", "Nacht-Absenkung"]
        for label_text in column_names:
            label = Label(self, text=label_text, bg=bg_color)
            label.grid(row=0, column=column_names.index(label_text), padx=5, pady=5)

        self.row_names = ["Generell", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        for label_text in self.row_names:
            label = Label(self, text=label_text+':', bg=bg_color)
            label.grid(row=self.row_names.index(label_text)+1, column=0, padx=5, pady=5)

        self.widgets = [[] for _ in range(len(self.row_names))]

        font = ('Arial', 16)

        if self.name != "Aussen":
            for r in range(len(self.row_names)):
                w = Spinbox(self, from_=15.0, to=30.0, increment=0.5, width=5, font=font)
                w.grid(row=r+1, column=1, padx=5, pady=5)
                self.widgets[r].append(w)
                w = TimeSpinBox(self, font=font)
                w.grid(row=r+1, column=2, padx=5, pady=5)
                self.widgets[r].append(w)
                w = TimeSpinBox(self, font=font)
                w.grid(row=r+1, column=3, padx=5, pady=5)
                self.widgets[r].append(w)
                w = Spinbox(self, from_=-10.0, to=0.0, increment=0.5, width=5, font=font)
                w.grid(row=r+1, column=4, padx=5, pady=5)
                self.widgets[r].append(w)

        self.chart = TemperatureChart(self)
        self.chart.grid(row=len(self.row_names)+1, column=0, columnspan=5, sticky="nsew")
        label = Label(self, text="Zeitraum in Tagen für Diagramm:", bg=bg_color)
        label.grid(row=len(self.row_names)+2, column=0, columnspan=3, sticky='w')
        self.chart_range_spin = Spinbox(self, from_=0.5, to=100, increment=0.5, width=5, font=font, command=self.load_data)
        self.chart_range_spin.delete(0, 'end')
        self.chart_range_spin.insert(0, '0.5')
        self.chart_range_spin.grid(row=len(self.row_names)+2, column=3, padx=5, pady=5, sticky='w')
        self._initialized = False

    def on_first_show(self):
        self.load_data()

    def load_data(self):
        if self.name != "Aussen":
            for r in range(len(self.row_names)):
                day = self.row_names[r]
                if day == "Generell":
                    day = None

                for param_name in self.param_names:
                    self.widgets[r][self.param_names.index(param_name)].delete(0, 'end')
                    value = self.data.get(room=self.name, day=day, hard=True, key=param_name)
                    if value is not None:
                        self.widgets[r][self.param_names.index(param_name)].insert(0, str(value))
        days = float(self.chart_range_spin.get())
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


    def save_data(self):
        for r in range(len(self.row_names)):
            day = self.row_names[r]
            if day == "Generell":
                day = None

            for param_name in self.param_names:
                value = self.widgets[r][self.param_names.index(param_name)].get()
                if value == '':
                    if r == 0:
                        messagebox.showerror("Fehler", f"Genereller Wert für {param_name} im Raum {self.name} fehlt.")
                        return False
                    self.data.delete_key(room=self.name, day=day, key=param_name)
                else:
                    if param_name in ['target_temp', 'night_diff']:
                        value = float(value)
                    self.data.set(room=self.name, day=day, key=param_name, value=value)
        return True
        
        

        # Additional initialization can be added here if needed