import tkinter as tk
from PIL import Image, ImageTk
from datetime import datetime, date, time, timedelta

from BerlinTimeZone import berlin_at, berlin_at, now_berlin
from WeekCanvas import WeekCanvas
from TimeRules.TimeRule import TimeRule
from language import DAYS

def hexNum(str):
    return int('0x'+str, 16)

def timeDiff(t1, t2):
    dt1 = timedelta(hours=t1.hour, minutes=t1.minute, seconds=t1.second)
    dt2 = timedelta(hours=t2.hour, minutes=t2.minute, seconds=t2.second)
    return dt1 - dt2

class MultiWeekCanvas(WeekCanvas):
    def __init__(self, master, chiro_list, **kwargs):
        super().__init__(master, **kwargs)
        self.chiro_list = chiro_list
        self.initialized = False
        self.configure(bg='lightgrey')

    def draw(self, display_start):
        super().draw(display_start)
        self.on_resize(None)

    def on_resize(self, event):
        # update the size of the canvas
        w = self.winfo_width()
        h = self.winfo_height()
        self.x_factor = w / 1200
        self.y_factor = 1.0
        self.header_height = 20
        self.schedule_height = 20
        self.separator = 5

    def get_date_from_position(self, x, y, round_up=False):
        week = (y - self.top_ruler) // self.week_height
        week_day = int((x - self.left_ruler) / self.col_width)
        x_day_start = self.left_ruler + week_day * self.col_width
        calendar_time = timeDiff(self.end_time, self.start_time) * ((x - x_day_start) / self.col_width)
        only_time = (berlin_at(date.today(), self.start_time) + calendar_time).time()
        date_time = self.display_start + timedelta(days=week * 7 + week_day, hours=only_time.hour, minutes=only_time.minute)
        return date_time
    
    def calculate_time_position(self, date_time=None, only_time=None, week_day=None):
        if not hasattr(self, 'display_end')  or date_time > self.display_end:
            return -1, -1
        weeks_from_start = (date_time - self.display_start).days // 7
        week_day = (date_time - self.display_start).days % 7
#            if not 0 <= week_day < self.day_count + 1:
#                raise ValueError("date_time is out of the displayed week")
        only_time = date_time.time()
        if only_time < self.start_time:
            only_time = self.start_time
        if only_time > self.end_time:
            only_time = self.end_time
        x0 = int(self.left_ruler + week_day * self.col_width + self.col_width * (timeDiff(only_time, self.start_time) / timeDiff(self.end_time, self.start_time)))
        y0 = self.top_ruler + weeks_from_start * self.week_height + self.chiro_index * (self.schedule_height + self.separator) + self.header_height
        return x0, int(y0)

    def draw_grid(self):
        self.week_height = self.header_height + (self.schedule_height + self.separator) * len(self.chiro_list)
        self.height = self.winfo_height() - self.top_ruler  # account for header height
        self.weeks = self.height // self.week_height
        self.width = self.winfo_width()
        self.col_width = (self.width - self.left_ruler) / self.day_count
        self.initialized = True
        if hasattr(self, 'display_start'):
            self.display_end = self.display_start + timedelta(days=7 * self.weeks)
        self.draw_top_ruler('%A')

        for week in range(self.weeks):
            y = self.top_ruler + (week+1) * self.week_height
            self.create_line(0, y, self.width, y, fill="#a0a0a0", tags="grid", width=1)
            for chiro_index, chiro in enumerate(self.chiro_list):
                y_chiro = self.top_ruler + week * self.week_height + self.header_height + chiro_index * (self.schedule_height + self.separator)
                self.create_rectangle(self.left_ruler, y_chiro, self.width, y_chiro + self.schedule_height, fill='white', tags="grid")
            for day in range(self.day_count):
                dt = self.display_start + timedelta(days=week * 7 + day)   # current day date
                x = self.left_ruler + day * self.col_width
                self.create_text(x + (self.col_width // 2), y - self.week_height+10, text=dt.strftime("%d.%m"), tags="grid", font=(None, round(12 * self.y_factor)))
                if day == 0:
                    self.create_text((self.left_ruler // 2), y - (self.week_height // 2), text=dt.strftime("KW %W"), tags="grid", font=(None, round(12 * self.y_factor)))

    def get_free_slots_tooltip(self, dt, y):
        chiro_index = ((y - self.top_ruler) % self.week_height - self.header_height) // (self.schedule_height + self.separator)
        return self.chiro_list[chiro_index].get_free_slots_tooltip(dt)

    def calc_occupation_indent(self, start, end):
        return 0

    def calculate_slot_rects(self, dfrom, dto, indent_occupied=False):
        # determine which day column (0..4)
        dIter = max(dfrom, berlin_at(self.display_start, self.start_time))
        dto = min(dto, self.display_end)
        rects = []
        while dIter.date() < dto.date():
            x0, y0 = self.calculate_time_position(date_time=dIter)
            dIter = berlin_at(dIter.date(), self.end_time)
            x1, y1 = self.calculate_time_position(date_time=dIter)
            rects.append( (x0, y0, x1, y1 + self.schedule_height) )
            dIter = berlin_at(dIter.date() + timedelta(days=1), self.start_time)
        if dIter < dto:
            x0, y0 = self.calculate_time_position(date_time=dIter)
            x1, y1 = self.calculate_time_position(date_time=dto)
            rects.append( (x0, y0, x1, y1 + self.schedule_height) )
        return rects


    def draw_time(self):
        x0, y0 = self.calculate_time_position(date_time=now_berlin())
        if x0 >=0:
            self.create_line(x0, y0, x0, y0 + self.week_height, tags='current time', fill='red', width=3)
            self.create_oval(x0-5, y0-5, x0+5, y0+5, fill='red', width=0)

    def create_labled_rectangle(self, x0, y0, x1, y1, label, **kwargs):
        self.create_rectangle(x0, y0, x1, y1, **kwargs)
#        self.create_text(x0 + round(5 * self.x_factor), y0 + round(3 * self.y_factor), anchor="nw", text=label, width=self.col_width - round(20 * self.y_factor), font=(None, round(10 * self.y_factor)))

    def draw_holiday(self, day, name):
        color = "#A322C4"
        rects = self.calculate_slot_rects(berlin_at(day, self.start_time), berlin_at(day, self.end_time))
        for rect in rects:
            self.create_rectangle(rect[0], rect[1], rect[2], rect[3], fill=color, tags=("holiday", name), outline="#5b5b5b")
            self.create_text(rect[0] + round(self.col_width / 2), rect[1] + self.schedule_height//2, anchor="center", text=name, width=rect[2]-rect[0], fill='white', font=(None, self.schedule_height - 4))


