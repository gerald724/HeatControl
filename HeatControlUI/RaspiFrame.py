from datetime import datetime
from tkinter import Frame, Label, Spinbox, messagebox, ttk
import tkinter as tk
import paramiko
from tkinter import Frame
from Raspi import Raspi

class RaspiFrame(Frame):
    def __init__(self, parent, *args, **kwargs):
        if 'name' in kwargs:
            self.name = kwargs.pop('name')
        if 'db' in kwargs:
            self.db = kwargs.pop('db')

        super().__init__(parent, *args, **kwargs)
        # Additional initialization can be added here if needed 
        row = 0
        self.columnconfigure(0, weight=1)

        label = ttk.Label(self, text=f"Verbunden:")
        label.grid(row=row, column=0, sticky="w", padx=8, pady=6)
        self.connected_button = tk.Button(self, text="?", state=tk.DISABLED)
        self.connected_button.grid(row=row, column=1, sticky="w", padx=8, pady=6)
        row += 1
        label = ttk.Label(self, text=f"HeatControl läuft:")
        label.grid(row=row, column=0, sticky="w", padx=8, pady=6)
        self.running_button = tk.Button(self, text="?", state=tk.DISABLED)
        self.running_button.grid(row=row, column=1, sticky="w", padx=8, pady=6)
        row += 1
        label = ttk.Label(self, text=f"Letzter Eintrag von:")
        label.grid(row=row, column=0, sticky="w", padx=8, pady=6)
        self.last_entry_button = tk.Button(self, text="?", state=tk.DISABLED)
        self.last_entry_button.grid(row=row, column=1, sticky="w", padx=8, pady=6)
        row += 1

        # Consolen
        frame = ttk.LabelFrame(self)
        frame.grid(row=row, column=0, columnspan=2, sticky="nsew", padx=8, pady=6)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(2, weight=1)
        label = ttk.Label(frame, text="UI/DB:")
        label.grid(row=0, column=0, sticky="w", padx=8, pady=6)
        label = ttk.Label(frame, text="Raspi:")
        label.grid(row=0, column=1, sticky="w", padx=8, pady=6)

        self.ui_console = tk.Text(frame, state=tk.DISABLED, wrap=tk.WORD, height=10)
        scrollbar = ttk.Scrollbar(frame, command=self.ui_console.yview)
        self.ui_console.configure(yscrollcommand=scrollbar.set)
        self.ui_console.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")

        self.raspi_console = tk.Text(frame, state=tk.DISABLED, wrap=tk.WORD, height=10)
        scrollbar = ttk.Scrollbar(frame, command=self.raspi_console.yview)
        self.raspi_console.configure(yscrollcommand=scrollbar.set)
        self.raspi_console.grid(row=1, column=2, sticky="nsew")
        scrollbar.grid(row=1, column=3, sticky="ns")

        frame.rowconfigure(1, weight=1)                    # Konsole soll vertikal expandieren
        self.rowconfigure(row, weight=1)                    # Konsole soll vertikal expandieren
        row += 1
        self.reset_button = tk.Button(self, text="Reset", state=tk.DISABLED, command=self.on_reset)
        self.reset_button.grid(row=row, column=1, sticky="w", padx=8, pady=6)

        match self.name:
            case "openhabian":
                self.raspi = Raspi('192.168.178.40', 'pi', 'Hgheko_66', self.raspi_print)
            case "HeatControl":
                self.raspi = Raspi('192.168.178.38', 'pi', 'Hgheko_73', self.raspi_print)
            case _:
                messagebox.showerror("Fehler", f"Unbekannter Raspi-Name: {self.name}")


    def on_every_show(self):
        self.connected_button.config(text="?", state=tk.DISABLED, bg="SystemButtonFace")
        self.running_button.config(text="?", state=tk.DISABLED, bg="SystemButtonFace")
        self.last_entry_button.config(text="?", state=tk.DISABLED, bg="SystemButtonFace")
        self.console_print("Verbinde...")
        self.update_idletasks()
        if self.raspi.connect():
            self.console_print("Verbunden.")
            self.reset_button.config(state=tk.NORMAL)
            self.connected_button.config(text="Ja", state=tk.NORMAL, bg="green")
            self.update_idletasks()
            self.console_print("Prüfe HeatControl...")
            if self.raspi.check_HeatControl():
                self.running_button.config(text="Ja", state=tk.NORMAL, bg="green")
                self.console_print("HeatControl läuft.")
            else:
                self.running_button.config(text="Nein", state=tk.NORMAL, bg="red")
                self.console_print("HeatControl läuft nicht.")
            self.update_idletasks()
            cur = self.db.conn.cursor()
            cmd = f'SELECT time, room, temp, humidity FROM Cycles WHERE room IN (SELECT rname FROM RoomParams WHERE host="{self.name}")  ORDER BY time DESC LIMIT 6'
            cur.execute(cmd)
            rows = cur.fetchall()
            if rows is not None and len(rows) > 0 and rows[0][0] is not None:
                for row in rows:
                    self.console_print(f"{row[0].strftime('%d.%m.%Y %H:%M:%S')}: {row[1]:12} {row[2]:8.1f}°C {row[3]:8.1f}%") 
                last_entry_time = rows[0][0]
                color = "green" if (datetime.now() - last_entry_time).total_seconds() < 3600 else "red" # wenn letzter Eintrag weniger als 1 Stunde alt, grün, sonst rot
                self.last_entry_button.config(text=last_entry_time.strftime('%d.%m.%Y %H:%M:%S'), state=tk.NORMAL, bg=color)
        else:
            self.console_print("Verbindung fehlgeschlagen. Bitte überprüfen Sie die Netzwerkverbindung und die Zugangsdaten.")
            self.connected_button.config(text="Nein", state=tk.NORMAL, bg="red")
            self.running_button.config(text="?", state=tk.DISABLED, bg="SystemButtonFace")
            self.last_entry_button.config(text="Keine Einträge", state=tk.NORMAL, bg="red")

    def on_reset(self):
        if messagebox.askyesno("Bestätigung", "Möchten Sie wirklich einen Reset durchführen?"):
            self.console_print("Führe Reset durch...")
            self.update_idletasks()
            if self.raspi.check_HeatControl():
                self.console_print("Stoppe HeatControl...")
                if not self.raspi.stop_HeatControl():
                    self.console_print("Fehler beim Stoppen von HeatControl. Bitte überprüfen Sie die Verbindung und die Logs auf dem Raspi.")
                    return
            if self.raspi.start_HeatControl():
                self.console_print("Reset erfolgreich. HeatControl wurde neu gestartet.")
            else:
                self.console_print("Reset fehlgeschlagen. Bitte überprüfen Sie die Verbindung und die Logs auf dem Raspi.")

    # Helper to append a line
    def console_print(self, msg):
        self.ui_console.configure(state=tk.NORMAL)
        self.ui_console.insert(tk.END, msg + "\n")
        self.ui_console.see(tk.END)          # auto-scroll to bottom
        self.ui_console.configure(state=tk.DISABLED)
        self.update_idletasks()           # show it immediately

    def raspi_print(self, msg):
        self.raspi_console.configure(state=tk.NORMAL)
        self.raspi_console.insert(tk.END, msg + "\n")
        self.raspi_console.see(tk.END)          # auto-scroll to bottom
        self.raspi_console.configure(state=tk.DISABLED)
        self.update_idletasks()           # show it immediately
