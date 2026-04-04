import tkinter as tk
from tkinter import Spinbox, ttk
from TimeRules.TimeRule import TimeRule
from TimeRules.widgets.StringsSelectionBox import StringsSelectionBox
from tkcalendar import DateEntry, Calendar

class RuleEditor:
    def __init__(self, targets, root_window, rule=None):
        self.targets = targets
        self.root_window = root_window
#        self.calendar_widget = calendar_widget
        self.rule = rule if rule else TimeRule()
        self.rule.create_table()

    def load_rule(self, rule_id):
        self.rule.load_from_db(rule_id)

    def new_rule(self, start, end):
        self.rule.clear()
        if len(self.targets) > 0:
            self.rule.start = start
            self.rule.end = end
            self.edit_rule()
        else:
            tk.messagebox.showinfo("Kein Target ausgewählt", "Bitte wählen Sie zuerst einen Target aus.")
    
    def edit_rule(self):
        window = tk.Toplevel()
        window.title(f"Regel {'hinzufügen' if self.rule.id is None else 'bearbeiten'} für " + ", ".join([t for t in self.targets]))
        x = window.winfo_pointerx()
        y = window.winfo_pointery()
        font = (None, 12)
        abs_coord_x = window.winfo_pointerx() - window.winfo_rootx()
        abs_coord_y = window.winfo_pointery() - window.winfo_rooty()        
        window.geometry(f"+{abs_coord_x}+{abs_coord_y}")
        header_frame = ttk.Frame(window)
        header_frame.grid(row=0, column=0, sticky='ew', pady=7)

        if self.rule.start.date() == self.rule.end.date():
            label = tk.Label(header_frame, text='Am ' + f'{self.rule.start.strftime("%A, %d.%m.%Y")} von {self.rule.start.strftime("%H:%M Uhr")} bis {self.rule.end.strftime("%H:%M Uhr")}', font=font)
            label.grid(row=0, column=0, sticky='ew')
        else:
            label = tk.Label(header_frame, text='von ' + f'{self.rule.start.strftime("%A, %d.%m.%Y   %H:%M Uhr")}', font=font)
            label.grid(row=0, column=0, sticky='w')
            label = tk.Label(header_frame, text='bis ' + f'{self.rule.end.strftime("%A, %d.%m.%Y   %H:%M Uhr")}', font=font)
            label.grid(row=1, column=0, sticky='w')

        widget_frame = ttk.Frame(window)
        widget_frame.grid(row=1, column=0, sticky='ew')
        self.param_ui = self.rule.create_ui(widget_frame, font=font)
        self.param_ui.grid(row=2, column=0, sticky='w', pady=5)
        if self.rule.start.date() == self.rule.end.date():
            days = self.rule.repeat_days if self.rule.repeat_days is not None else 0
            opts = {0: 'Keine Wiederholung', 7: 'Wöchentlich', 14: 'Alle 2 Wochen', 28: 'Alle 4 Wochen'}
            if days not in opts:
                rep_selected = 'Anzahl Tage ...'
            else:
                rep_selected = opts[days]
            self.repeat_selection = StringsSelectionBox(widget_frame, options=['Keine Wiederholung', 'Wöchentlich', 'Alle 2 Wochen', 'Alle 4 Wochen', 'Anzahl Tage ...'], 
                                                selected_options=[rep_selected], type='single', on_toggle_callback=self.on_repeat_toggle, font=font)
            self.repeat_selection.grid(row=3, column=0, sticky='w', pady=5, columnspan=2)

            self.repeat_frame = ttk.Frame(widget_frame)
            self.repeat_frame.grid(row=4, column=0, sticky='w', pady=5)
            label = tk.Label(self.repeat_frame, text='Wiederholen alle:', font=font)
            label.grid(row=0, column=0, sticky='w')
            self.repeat_entry = ttk.Entry(self.repeat_frame, width=5)
            self.repeat_entry.insert(0, str(days) if days > 0 else '')
            self.repeat_entry.grid(row=0, column=1, sticky='w')
            label = tk.Label(self.repeat_frame, text='Tage (leer = nicht wiederholen)', font=font)
            label.grid(row=0, column=2, sticky='w')
            if days < 1:
                self.repeat_frame.grid_remove()

            vt = self.rule.valid_to 
            self.valid_to_frame = ttk.Frame(widget_frame)
            self.valid_to_frame.grid(row=5, column=0, sticky='w', pady=5)
            options=['Unbegrenzt gültig', 'Gültig bis ...']
            opt = options[0] if vt is None else options[1]
            self.valid_selection = StringsSelectionBox(self.valid_to_frame, options=options, selected_options=[opt], type='single', on_toggle_callback=self.on_valid_toggle, font=font)
            self.valid_selection.grid(row=0, column=0, sticky='w', pady=5)
            self.valid_to_entry = DateEntry(self.valid_to_frame, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern='dd.mm.yyyy')
            self.valid_to_entry.set_date(self.rule.valid_to if self.rule.valid_to is not None else self.rule.start.date())
            self.valid_to_entry.grid(row=0, column=1, sticky='w')
            self.on_valid_toggle([opt])
            self.on_repeat_toggle([rep_selected])

        comment_frame = ttk.Frame(widget_frame)
        comment_frame.grid(row=6, column=0, sticky='ew', pady=5)
        label = tk.Label(comment_frame, text='Kommentar:', font=font)
        label.grid(row=0, column=0, sticky='w')
        self.comment_entry = tk.Text(comment_frame, height=3, font=font)
        self.comment_entry.insert(tk.END, self.rule.comment if self.rule.comment is not None else '')
        self.comment_entry.grid(row=0, column=1, sticky='ew', padx=3)

        label = tk.Label(comment_frame, text='Priorität:', font=font)
        label.grid(row=1, column=0, sticky='w')
        self.priority_entry = Spinbox(comment_frame, font=font, from_=1, to=7, increment=1, width=10)
        self.priority_entry.delete(0, 'end')
        self.priority_entry.insert(0, str(self.rule.priority) if self.rule.priority is not None else '')
        self.priority_entry.grid(row=1, column=1, sticky='w')

        btn_frame = ttk.Frame(window, borderwidth=2, relief='raised')
        btn_frame.grid(row=2, column=0, sticky='e', padx=3, pady=3)
        btn = ttk.Button(btn_frame, text="OK", command=self.on_ok)
        btn.grid(row=1, column=0)
        btn = ttk.Button(btn_frame, text="Abbruch", command=self.on_cancel)
        btn.grid(row=1, column=1)
        if self.rule.id is not None:
            btn = ttk.Button(btn_frame, text="Löschen", command=self.on_delete)
            btn.grid(row=1, column=2)

        window.bind('<Escape>', self.on_cancel)
        window.bind('<Return>', self.on_ok)
        self.editor = window
        self.editor.transient(self.root_window)
        self.editor.grab_set()
        self.root_window.wait_window(self.editor)

    def on_repeat_toggle(self, selected_options):
        match selected_options[0]:
            case 'Anzahl Tage ...':
                self.repeat_frame.grid()
            case _:
                self.repeat_frame.grid_remove()
        match selected_options[0]:
            case 'Keine Wiederholung':
                self.valid_to_frame.grid_remove()
            case _:
                self.valid_to_frame.grid()
    
    def on_valid_toggle(self, selected_options):
        match selected_options[0]:
            case 'Gültig bis ...':
                self.valid_to_entry.grid()
            case _:
                self.valid_to_entry.grid_remove()

    def on_ok(self, event=None):
        self.rule.comment = self.comment_entry.get("1.0", tk.END).strip()
        self.rule.update_value()
        self.rule.target = self.targets[0]
        self.rule.priority = int(self.priority_entry.get())
        if self.rule.start.date() == self.rule.end.date():
            match self.repeat_selection.selected_options[0]:
                case 'Keine Wiederholung':
                    self.rule.repeat_days = None
                case 'Wöchentlich':
                    self.rule.repeat_days = 7
                case 'Alle 2 Wochen':
                    self.rule.repeat_days = 14
                case 'Alle 4 Wochen':
                    self.rule.repeat_days = 28
                case 'Anzahl Tage ...':
                    try:
                        val = int(self.repeat_entry.get())
                        if val > 0:
                            self.rule.repeat_days = val
                        else:
                            self.rule.repeat_days = None
                    except ValueError:
                        self.rule.repeat_days = None
            match self.valid_selection.selected_options[0]:
                case 'Gültig bis ...':
                    self.rule.valid_to = self.valid_to_entry.get_date()
                case 'Unbegrenzt gültig':
                    self.rule.valid_to = None
            for target in self.targets:      # apply for all selected chiros
                self.rule.target = target
                self.rule.update_in_db()
                self.rule.id = None
        else:
            self.rule.update_in_db()
        self.editor.destroy()

    def on_cancel(self, event=None):
        self.editor.destroy()

    def on_delete(self):
        self.rule.delete_from_db()
        self.editor.destroy()

