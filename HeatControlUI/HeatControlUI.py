from datetime import datetime
import os
import sys

from  MySQLdatabase import HeatControlDataBase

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
from icons.icons import get_room_icons
from Params import Params

from RoomFrame import RoomFrame

def save_params():
    for room_frame in notebook.winfo_children():
        if not room_frame.save_data():
            return
    data.save()

def on_tab_changed(event):
    selected_tab = event.widget.select()
    tab_frame = event.widget.nametowidget(selected_tab)
    
    # Check if it's the first selection (add a flag to your frames)
    if hasattr(tab_frame, '_initialized') and not tab_frame._initialized:
        tab_frame._initialized = True
        # Do first-time initialization
        if hasattr(tab_frame, 'on_first_show'):
            tab_frame.on_first_show()

if __name__ == "__main__":
    db = HeatControlDataBase(bForce=True)

    root = tk.Tk()
    default_font = tkfont.nametofont("TkDefaultFont")
    default_font.configure(size=16)  # Increase from default 9    root.title("Heat Control UI")
    root.geometry("800x1000")
    root.title("Heat Control UI")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    data = Params('C:\\Users\\gklei\\Documents\\dev\\HeatControl\\HeatControlUI\\HeatControlParams.yml')
    notebook = ttk.Notebook(root)
    notebook.grid(row=0, column=0, sticky='nsew')

    icons = get_room_icons()
    rooms = {"Wohnen" : icons['Wohnen'], "Kochen": icons['Kochen'], "Bad": icons['Bad'], "Gerald": icons['Gerald'], "Aussen": icons['Aussen']}

    for room_name in rooms.keys():
        frame = RoomFrame(notebook, name = room_name, data=data, db=db)
        notebook.add(frame, text=room_name, image=rooms[room_name], compound='left')
    notebook.enable_traversal()
    notebook.bind('<<NotebookTabChanged>>', on_tab_changed)

    fr = Frame(root)
    fr.grid(row=1, column=0, sticky='ew')
    fr.columnconfigure(3, weight=1) # Make the save button align left   
    label = tk.Label(fr, text="Außer Haus von - bis:")
    label.grid(row=0, column=0, padx=5, pady=5)
    entry_from = DateEntry(fr, width=10, date_pattern='dd.mm.yyyy', locale='de_DE', font=('Arial', 16))
    entry_from.grid(row=0, column=1, padx=5, pady=5)
    entry_to = DateEntry(fr, width=10, date_pattern='dd.mm.yyyy', locale='de_DE', font=('Arial', 16))
    entry_to.grid(row=0, column=2, padx=5, pady=5)
    save_button = tk.Button(fr, text="Speichern", font=('Arial', 16), command=save_params)
    save_button.grid(row=0, column=3, padx=5, pady=5, sticky='e')
    root.mainloop()