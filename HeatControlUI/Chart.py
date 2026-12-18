import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.dates import DateFormatter
from datetime import datetime

class TemperatureChart(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        
        # Create matplotlib figure
        self.figure = Figure(figsize=(8, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        
        self.ax2 = self.ax.twinx()

        # Create canvas to embed matplotlib in tkinter
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        
        # Initial empty plot
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax2.set_ylabel("Heizrate (%)")
        self.ax2.set_ylim(0, 100)
        self.ax.grid(True)
        
    def update_chart(self, times, temperatures, heat_rate=None, target_temps=None):
        """Update the chart with new data
        
        Args:
            times: list of datetime objects
            temperatures: list of temperature values
            heat_rate: list of heat rate values
            target_temps: optional list of target temperature values
        """
        self.ax.clear()
        self.ax2.clear()

        # Plot temperature
        self.ax.plot(times, temperatures, marker=".", color="red", label="Gemessen")
        
        # Plot target temperature if provided
        if target_temps:
            self.ax.plot(times, target_temps, marker=".", color="orange", label="Ziel")
        if heat_rate:
            self.ax2.plot(times, heat_rate, marker=".", color="blue", label="Heizrate")
            self.ax2.set_ylim(0, 100)
        
        # Format x-axis for dates
        date_format = DateFormatter("%d.%m. %H:%M")
        self.ax.xaxis.set_major_formatter(date_format)
        self.figure.autofmt_xdate()
        
        self.ax.set_xlabel("Zeit")
        self.ax.set_ylabel("Temperatur (°C)")
        self.ax2.set_ylabel("Heizrate (%)")
        self.ax.grid(True)

        # Combine legends from both axes
        lines1, labels1 = self.ax.get_legend_handles_labels()
        lines2, labels2 = self.ax2.get_legend_handles_labels()
        self.ax.legend(lines1 + lines2, labels1 + labels2)
        
        # Refresh canvas
        self.canvas.draw()