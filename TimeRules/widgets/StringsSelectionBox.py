import tkinter as tk

from TimeRules.widgets.ColorButton import ColorButton

class StringsSelectionBox(tk.Frame):
    def __init__(self, master, options, selected_options, type='multi', option_colors=None, on_toggle_callback=None, font=None):
        super().__init__(master)
        self.options = options
        self.type = type
        self.option_colors = option_colors
        self.on_toggle_callback = on_toggle_callback
        self.selected_color = "#6be489"
        self.not_selected_color = "#c5cec7"
        self.selected_options = selected_options
        self.option_buttons = {}
        for index, option in enumerate(options):
            fkt = lambda option=option: self.option_toggle(option)
            btn = ColorButton(self, text=option, command=fkt, fg="black", font=font)
            btn.grid(row=0, column=index, padx=10)
            self.option_buttons[option] = btn
        self.update_button_colors()

    def option_toggle(self, option):
        match self.type:
            case 'single':
                self.selected_options = [option]
            case 'multi':
                if option in self.selected_options:
                    self.selected_options.remove(option)
                else:
                    self.selected_options.append(option)
        self.update_button_colors()
        if self.on_toggle_callback:
            self.on_toggle_callback(self.selected_options)

    def update_button_colors(self):
        for option in self.options:
            bg = self.not_selected_color
            if option in self.selected_options:
                if self.option_colors:
                    bg = self.option_colors[self.options.index(option)]
                else:
                    bg = self.selected_color
            self.option_buttons[option].configure(bg=bg)

    def get_selected_indices(self):
        ret = []
        for o in self.selected_options:
            ret.append(self.options.index(o))
        return ret
        



