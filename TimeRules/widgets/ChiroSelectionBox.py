import tkinter as tk

from widgets.ColorButton import ColorButton

class ChiroSelectionBox(tk.Frame):
    def __init__(self, master, db, selected_chiros, menu_owner=None, columns=1000):
        super().__init__(master)
        self.menu_owner=menu_owner
        self.selected_chiros = [c for c in selected_chiros]
        self.chiro_buttons = {}
        for index, chiro in enumerate(db.chiros.values()):
            fkt = lambda chiro=chiro: self.chiro_toggle(chiro)
            bg = chiro.color if chiro in self.selected_chiros else "gray"
            btn = ColorButton(self, text=chiro.name, command=fkt, bg=bg, fg="white")
            btn.grid(row=int(index/columns), column=(index%columns), padx=3, pady=3, sticky='ew')
            self.chiro_buttons[chiro.name] = btn
            if menu_owner is not None:
                btn.bind('<Button-3>', menu_owner.on_chiro_menu)

    def chiro_toggle(self, chiro):
        if chiro in self.selected_chiros:
            self.selected_chiros.remove(chiro)
        else:
            self.selected_chiros.append(chiro)
        bg = chiro.color if chiro in self.selected_chiros else "gray"
        self.chiro_buttons[chiro.name].configure(bg=bg)
        if self.menu_owner:
            self.menu_owner.chiro_toggle(chiro)



