from datetime import datetime
import locale
import os
import sys

from habutil.MySQLdatabase import HeatControlDataBase
from TimeRules.Database import RuleDatabase

# Fix Tkinter initialization in virtual environment on Windows
if hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix:
    # We're in a virtual environment
    tcl_dir = os.path.join(sys.base_prefix, 'tcl')
    if os.path.exists(tcl_dir):
        os.environ['TCL_LIBRARY'] = os.path.join(tcl_dir, 'tcl8.6')
        os.environ['TK_LIBRARY'] = os.path.join(tcl_dir, 'tk8.6')

import tkinter as tk
from tkinter import Frame, ttk
from tkinter import font as tkfont
from tkcalendar import Calendar, DateEntry
from HeatControlUI.icons.icons import get_room_icons

from HeatControlUI.RoomFrame import RoomFrame
from HeatControlUI.RaspiFrame import RaspiFrame

def on_tab_changed(event):
    selected_tab = event.widget.select()
    tab_frame = event.widget.nametowidget(selected_tab)
    
    # Check if it's the first selection (add a flag to your frames)
    if hasattr(tab_frame, '_initialized') and not tab_frame._initialized:
        tab_frame._initialized = True
        # Do first-time initialization
        if hasattr(tab_frame, 'on_first_show'):
            tab_frame.on_first_show()
    if hasattr(tab_frame, 'on_every_show'):
        tab_frame.on_every_show()

if __name__ == "__main__":
    locale.setlocale(locale.LC_TIME, 'German')
    db = HeatControlDataBase(bForce=True)

    root = tk.Tk()
    default_font = tkfont.nametofont("TkDefaultFont")
    default_font.configure(size=16)  # Increase from default 9    root.title("Heat Control UI")
    root.geometry("800x1000")
    root.title("Heat Control UI")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    notebook = ttk.Notebook(root)
    notebook.grid(row=0, column=0, sticky='nsew')

    icons = get_room_icons()
    rooms = {"Wohnen" : icons['Wohnen'], "Kochen": icons['Kochen'], "Bad": icons['Bad'], "Gerald": icons['Gerald'], "Aussen": icons['Aussen']}
    raspis = {"openhabian": icons['raspberry1'], "HeatControl": icons['raspberry2']}

    rule_db = RuleDatabase(db)
    for room_name in rooms.keys():
        frame = RoomFrame(notebook, name=room_name, db=db)
        notebook.add(frame, text=room_name, image=rooms[room_name], compound='left')
    for raspi_name in raspis.keys():
        frame = RaspiFrame(notebook, name=raspi_name, db=db)
        notebook.add(frame, text=raspi_name, image=raspis[raspi_name], compound='left')
    notebook.enable_traversal()
    notebook.bind('<<NotebookTabChanged>>', on_tab_changed)

    root.mainloop()