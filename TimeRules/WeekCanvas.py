import tkinter as tk
from PIL import Image, ImageTk
from datetime import datetime, date, time, timedelta

from BerlinTimeZone import berlin_at, berlin_at, now_berlin
from TimeRules.TimeRule import WorkTimeRule
from language import DAYS

def hexNum(str):
    return int('0x'+str, 16)

def timeDiff(t1, t2):
    dt1 = timedelta(hours=t1.hour, minutes=t1.minute, seconds=t1.second)
    dt2 = timedelta(hours=t2.hour, minutes=t2.minute, seconds=t2.second)
    return dt1 - dt2

class WeekCanvas(tk.Canvas):
    def __init__(self, master, **kwargs):
        if 'day_count' in kwargs:
            self.day_count = kwargs['day_count']
            del kwargs['day_count']
        if 'start_time' in kwargs:
            self.start_time = kwargs['start_time']
            del kwargs['start_time']
        if 'end_time' in kwargs:
            self.end_time = kwargs['end_time']
            del kwargs['end_time']
        if 'wte' in kwargs:
            self.wte = kwargs['wte']
            del kwargs['wte']
        super().__init__(master, **kwargs)

        self.master = master
        self.left_ruler = 60
        self.top_ruler = 30
        self.slot_minutes = 20
        self.chiro_index = 0            # only used in MultiWeekCanvas

        image = Image.open('ico.png')
        image = image.resize((self.left_ruler, self.left_ruler))
        self.logo = ImageTk.PhotoImage(image)

        # Create a tooltip label (hidden by default)
        self.tooltip = tk.Label(self, bg="yellow", relief="solid", bd=1, padx=4, pady=2, font=(None, 12))
        self.tooltip.place_forget()
        self.selected_worktime_rule = WorkTimeRule()

        self.drag_start_time = None
        # Bind hover events for rectangle
        self.bind("<Motion>", self.on_motion)
        self.bind("<Leave>", self.on_leave)
        if not self.wte:
            self.bind("<Button-3>", self.on_copy)
        else:
            self.bind("<ButtonPress-1>", self.on_left_press)
            self.bind("<ButtonRelease-1>", self.on_left_release)
            self.bind("<Double-Button-1>", self.on_double_click)
            self.is_dragging = False
            self.press_x = None
            self.press_y = None
        self.tooltip_activated = False
        self.bind("<Configure>", self.on_resize)

    def set_chiro_index(self, index):
        self.chiro_index = index

    def on_copy(self, event):
        dt = self.get_date_from_position(event.x, event.y)
        self.master.clipboard_clear()
        self.master.clipboard_append(dt.strftime("%Y-%m-%d %H:%M"))

    def on_left_press(self, event):
        self.drag_start_time = self.get_date_from_position(event.x, event.y)
        self.press_x = event.x
        self.press_y = event.y
        self.is_dragging = False

    def on_left_release(self, event):
        if self.is_dragging:
            drag_end_time = self.get_date_from_position(event.x, event.y, round_up=True)
            self.wte.new_rule(self.drag_start_time, drag_end_time)
            self.drag_start_time = None
            self.delete("drag_rect")
            self.is_dragging = False
        else:           # simple click without drag - check if worktime rule was clicked
            overlapping = self.find_overlapping(event.x, event.y, event.x, event.y)
            for item in overlapping:
                tags = self.gettags(item)
                if "worktime_rule" in tags:
                    rule_id = int(tags[1])
                    self.selected_worktime_rule.load_from_db(rule_id)
                    self.selected_worktime_rule.update_selection(self)
                    break

    def on_motion(self, event):
        if self.tooltip_activated:
            # Check if the mouse is over any rectangle
            x, y = event.x, event.y
            dt = self.get_date_from_position(x, y)
            tooltip_text = dt.strftime('%A, %d.%m.%Y %H:%M')

            color = 'lightgreen'
            overlapping = self.find_overlapping(x, y, x, y)
            if len(overlapping) == 1:   # only the white time grid    
                tooltip_text += self.get_free_slots_tooltip(dt, y)
            for item in overlapping:
                tags = self.gettags(item)
                if "ooo" in tags:
                    # Show tooltip
                    title = tags[1]   # die Arbeitszeit rectangle haben immer 2 Tags: "ooo" und "Titel"
                    tooltip_text += f"\n{title}"
                    color = "#e0e0e0"
                if "event" in tags:
                    # Show tooltip
                    title = tags[1]   # die Event rectangle haben immer 2 Tags: "event" und "Titel"
                    tooltip_text += f"\n{title}"
                    color = "#f0b6b6"
            self.tooltip.config(text=tooltip_text, bg=color)
            x = event.x + 10
            out = self.winfo_width() - (x + self.tooltip.winfo_reqwidth())
            if out < 0: # tooltip would be out of the window
                x += out
            self.tooltip.place(x=x, y=event.y + 10)
        else:
            self.tooltip.place_forget()

        if self.wte:
            if self.drag_start_time is not None and not self.is_dragging:
                # Start drag only if mouse moved more than 3 pixels
                if abs(event.x - self.press_x) > 3 or abs(event.y - self.press_y) > 3:
                    self.is_dragging = True
            if self.is_dragging:
                self.drag_end_time = self.get_date_from_position(event.x, event.y, round_up=True)
                self.update_drag_rectangle()

    def get_free_slots_tooltip(self, dt, y):
        return ''

    def on_double_click(self, event):
        # Cancel any drag operation
        self.drag_start_time = None
        self.is_dragging = False
        self.delete("drag_rect")
        
        # Check if double-click is on an existing rect
        overlapping = self.find_overlapping(event.x, event.y, event.x, event.y)
        for item in overlapping:
            tags = self.gettags(item)
            if "worktime_rule" in tags:
                rule_id = int(tags[1])
                self.wte.load_rule(rule_id)
                self.wte.edit_rule()
                break

    def on_leave(self, event):
        self.tooltip.place_forget()

    def update_drag_rectangle(self):
        # Remove existing drag rectangle if any
        self.delete("drag_rect")
        if self.drag_start_time and self.drag_end_time:
            start = min(self.drag_start_time, self.drag_end_time)
            end = max(self.drag_start_time, self.drag_end_time)
            rects = self.calculate_slot_rects(start, end)
            for rect in rects:
                self.create_rectangle(rect[0], rect[1], rect[2], rect[3], outline="blue", width=3, dash=(6, 3), tags="drag_rect")

    def on_resize(self, event):
        # update the size of the canvas
        w = self.winfo_width()
        h = self.winfo_height()
        self.x_factor = w / 1200
        self.y_factor = h / 1200
        self.width = w
        self.height = h - self.top_ruler  # account for header height
        self.col_width = (w - self.left_ruler) / self.day_count

    def calculate_y(self, only_time):
        if isinstance(only_time, datetime):
            only_time = only_time.time()
        elif isinstance(only_time, int):
            only_time = time(only_time, 0)
        y0 = self.top_ruler + (self.height - self.top_ruler) * (timeDiff(only_time, self.start_time) / timeDiff(self.end_time, self.start_time))
        return int(y0)

    def get_date_from_position(self, x, y, round_up=False):
        week_day = int((x - self.left_ruler) / self.col_width)
        only_time_minutes = ((y - self.top_ruler) / (self.height - self.top_ruler)) * (timeDiff(self.end_time, self.start_time).total_seconds() / 60)
        only_time_minutes -= only_time_minutes % self.slot_minutes
        if round_up:
            only_time_minutes += self.slot_minutes
        only_time = (berlin_at(date.today(), self.start_time) + timedelta(minutes=only_time_minutes)).time()
        date_time = self.display_start + timedelta(days=week_day, hours=only_time.hour, minutes=only_time.minute)
        return date_time
    
    def calculate_time_position(self, date_time=None, only_time=None, week_day=None):
        if date_time is not None:
            week_day = (date_time - self.display_start).days
#            if not 0 <= week_day < self.day_count + 1:
#                raise ValueError("date_time is out of the displayed week")
            only_time = date_time.time()
        if not 0 <= week_day <= self.day_count:
            return -1, -1
        if only_time < self.start_time:
            only_time = self.start_time
        if only_time > self.end_time:
            only_time = self.end_time
        x0 = int(self.left_ruler + week_day * self.col_width)
        y0 = self.calculate_y(only_time)
        return x0, int(y0)

    def show_slot(self, slot):
        rects = self.calculate_slot_rects(slot[1], slot[2])
        for rect in rects:
            # the calculated rect is the slot itself, as we want to compass it, we need to widen it a bit
            factor = 0.3
            width_addon = int((rect[2] - rect[0]) * factor)
            height_addon = int((rect[3] - rect[1]) * factor)
            oval = self.create_oval(rect[0] - width_addon, rect[1]- height_addon, rect[2] + width_addon, rect[3] + height_addon, outline="red", width=4)

    def draw(self, display_start):
        self.display_start = display_start
        self.display_end = self.display_start + timedelta(days=self.day_count)
        self.delete('all')
        self.slot_occupation = [[0 for x in range(24*3)] for y in range(self.day_count)]    # 3 slots per hour
        self.draw_grid()
        self.create_image(30, 30, image=self.logo)      # coordinates are the center of the image

    def draw_top_ruler(self, date_format="%A, %d.%m"):
        # vertical columns for days
        if not hasattr(self, 'col_width'):
            return
        for i in range(self.day_count):
            x0 = self.left_ruler + i * self.col_width
            x1 = x0 + self.col_width
            colDate = (self.display_start + timedelta(days=i))
            # day header
            self.create_rectangle(x0, 0, x1, self.top_ruler, fill="#e0e0e0", outline="", tags="toplevel")
            self.create_text((x0 + x1) / 2, 15, text=colDate.strftime(date_format), tags="toplevel", font=(None, round(12 * self.y_factor)))
            self.create_line(x0, 0, x0, self.height, fill="#d0d0d0", tags="toplevel")

    def draw_grid(self):
        self.draw_top_ruler()

        # horizontal hour lines and labels
        first_hour = self.start_time.hour + (1 if self.start_time.minute > 10 else 0)
        last_hour = self.end_time.hour - (1 if self.end_time.minute < 10 else 0)
        for h in range(first_hour, last_hour + 1):
            y = self.calculate_y(h)
            even = (h % 2 == 0)
            if even:
                next_y = self.calculate_y(h + 1)
                self.create_rectangle(0, y, self.width, next_y, fill="#f0f0f0", outline="", tags="toplevel")
            self.create_line(self.left_ruler, y, self.width, y, fill="#a0a0a0", tags="toplevel", width=1)
            self.create_text(self.left_ruler/2, y, text=f"{h}:00", anchor="center", tags="toplevel", font=(None, round(12 * self.y_factor)))
            for min in range(self.slot_minutes, 60, self.slot_minutes):
                y = self.calculate_y(time(h, min))
                self.create_line(self.left_ruler, y, self.width, y, fill='#d8d8d8' if even else "#e8e8e8", tags="toplevel")
                self.create_text(self.left_ruler, y, text=f"{h}:{min:02d}", anchor="e", tags="toplevel", font=(None, round(8 * self.y_factor)))

        # apply a tag to shift drawing of events

    def calc_occupation_indent(self, start, end):
        day_index = (start - self.display_start).days
        if day_index < 0 or day_index >= self.day_count:
            return 0
        start_slot = start.hour * 3 + start.minute // 20
        end_slot = end.hour * 3 + end.minute // 20
        indent = 0
        # calculate indent
        for i in range(start_slot, end_slot):
            indent = max(self.slot_occupation[day_index][i], indent)
        # mark slots as occupied
        for i in range(start_slot, end_slot):
            self.slot_occupation[day_index][i] += 1
        return indent * round(20 * self.x_factor)

    def calculate_slot_rects(self, dfrom, dto, indent_occupied=False):
        # determine which day column (0..4)
        x_pad = round(3* self.x_factor)
        y_pad = round(2* self.y_factor)
        dIter = max(dfrom, berlin_at(self.display_start, self.start_time))
        dto = min(dto, berlin_at(self.display_start + timedelta(days=self.day_count), self.end_time))
        rects = []
        while dIter.date() < dto.date():
            x0, y0 = self.calculate_time_position(date_time=dIter)
            if indent_occupied:
                x0 += self.calc_occupation_indent(dIter, dto)
            dIter = berlin_at(dIter.date(), self.end_time)
            x1, y1 = self.calculate_time_position(date_time=dIter)
            rects.append( (x0 + x_pad, y0 + y_pad, x1 - x_pad + self.col_width, y1 - y_pad) )
            dIter = berlin_at(dIter.date() + timedelta(days=1), self.start_time)
        if dIter < dto:
            x0, y0 = self.calculate_time_position(date_time=dIter)
            if indent_occupied:
                x0 += self.calc_occupation_indent(dIter, dto)
            x1, y1 = self.calculate_time_position(date_time=dto)
            rects.append( (x0 + x_pad, y0 + y_pad, x1 - x_pad + self.col_width, y1 - y_pad) )
        return rects

    def mark_non_working(self, chiro, start, end):
        rects = self.calculate_slot_rects(start, end)
        for pos in rects:
            tooltip = f'{chiro.name}: Keine Arbeitszeit'
            self.create_rectangle(pos[0], pos[1], pos[2], pos[3], fill=chiro.color, outline=chiro.color, stipple="gray50", width=1, tags=("ooo", tooltip))

    def draw_time(self):
        x0, y0 = self.calculate_time_position(date_time=now_berlin())
        if x0 >=0:
            self.create_line(x0, y0, x0 + self.col_width, y0, tags='current time', fill='red', width=3)
            self.create_oval(x0-5, y0-5, x0+5, y0+5, fill='red', width=0)

    def draw_event(self, event):
        rects = self.calculate_slot_rects(event.start, event.end)
        for rect in rects:
            # calculations for overlapping events and neccessary indent
            day_index = (event.start - self.display_start).days
            start_slot = event.start.hour * 3 + event.start.minute // 20
            end_slot = event.end.hour * 3 + event.end.minute // 20
            indent = 0
            for i in range(start_slot, end_slot):
                indent = max(self.slot_occupation[day_index][i], indent)
            for i in range(start_slot, end_slot):
                self.slot_occupation[day_index][i] += 1

            color = event.chiro.color   
            indent *= round(20 * self.x_factor)
            tooltip = f'{event.chiro.name}: {event.title}'
            self.create_labled_rectangle(rect[0] + indent, rect[1], rect[2], rect[3], event.title, fill=color, tags=("event", tooltip), outline="#5b5b5b")

    def create_labled_rectangle(self, x0, y0, x1, y1, label, **kwargs):
        self.create_rectangle(x0, y0, x1, y1, **kwargs)
        self.create_text(x0 + round(5 * self.x_factor), y0 + round(3 * self.y_factor), anchor="nw", text=label, width=self.col_width - round(20 * self.y_factor), font=(None, round(10 * self.y_factor)))

    def draw_holiday(self, day, name):
        color = "#A322C4"
        rects = self.calculate_slot_rects(berlin_at(day, self.start_time), berlin_at(day, self.end_time))
        for rect in rects:
            self.create_rectangle(rect[0], rect[1], rect[2], rect[3], fill=color, tags=("holiday", name), outline="#5b5b5b")
            self.create_text(rect[0] + round(self.col_width / 2), rect[1] + round(20 * self.y_factor), anchor="center", text=name, width=self.col_width - round(20 * self.y_factor), fill='white', font=(None, round(16 * self.y_factor)))

        
