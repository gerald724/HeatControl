from tkinter import ttk
import threading

class RepeatButton(ttk.Button):
    def __init__(self, *args, **kwargs):
        self.initial = 0.5
        self.repeat = 0.3
        self.accelerate = 1.1
        self.command = None
        self.repeat_command = None
        for arg in ['initial', 'repeat', 'accelerate', 'command', 'repeat_command']:
            if arg in kwargs:
                setattr(self, arg, kwargs[arg])
                del kwargs[arg]

        super().__init__(*args, **kwargs)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.timer = None

    def on_press(self, event):
        self.next_sleep = self.repeat
        self.set_timer(self.initial, self.on_repeat, event)

    def on_repeat(self, event):
        if self.repeat_command:
            self.repeat_command()
        self.set_timer(self.next_sleep, self.on_repeat, event)
        self.next_sleep = max(0.1, self.next_sleep / self.accelerate)

    def on_release(self, event):
        if self.timer:
            self.timer.cancel()
            self.timer = None
        if self.command:
            self.command()

    def set_timer(self, seconds, func, *args, **kwargs):
        """
        Schedules a function to run after a given number of seconds.
        
        :param seconds: Delay in seconds before function is called
        :param func: Function to execute
        :param args: Positional arguments for the function
        :param kwargs: Keyword arguments for the function
        """
        if not callable(func):
            raise ValueError("The provided func must be callable.")
        if not isinstance(seconds, (int, float)) or seconds < 0:
            raise ValueError("Seconds must be a non-negative number.")
        
        self.timer = threading.Timer(seconds, func, args=args, kwargs=kwargs)
        self.timer.start()

