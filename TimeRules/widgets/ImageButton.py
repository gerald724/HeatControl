import tkinter as tk
from PIL import Image, ImageTk


class ImageButton(tk.Button):
    img = None
    imgFile = None
    def __init__(self, *args, **kwargs):
        size = 15
        if self.img is None:
            image = Image.open(self.imgFile)
            self.img = image.resize((size, size))
            self.img = ImageTk.PhotoImage(self.img)
        kwargs['image'] = self.img
        kwargs['height'] = size
#        kwargs['width'] = 30
        if 'userdata' in kwargs.keys():
            self.userdata = kwargs['userdata']
            del kwargs['userdata']
            self.command = kwargs['command']        # dem userCommand wird noch eine kleine Zwischenfunktion eingeschoben
            kwargs['command'] = self.commandShell   # damit der Funktion das userdata mitgegeben werden kann
        super().__init__(*args, **kwargs)
        self.grid(padx=3, pady=3)

    def commandShell(self):
        self.command(self.userdata)

class EditButton(ImageButton):
    imgFile = 'widgets/images/EditButton.png'

class ViewButton(ImageButton):
    imgFile = 'widgets/images/ViewButton.png'

class CopyButton(ImageButton):
    imgFile = 'widgets/images/CopyButton.png'

class SaveButton(ImageButton):
    imgFile = 'widgets/images/SaveButton.png'

class DeleteButton(ImageButton):
    imgFile = 'widgets/images/DeleteButton.png'

class NewButton(ImageButton):
    imgFile = 'widgets/images/NewButton.png'

class MergeButton(ImageButton):
    imgFile = 'widgets/images/MergeButton.png'

class CloseButton(ImageButton):
    imgFile = 'widgets/images/CloseButton.png'

class ChiroButton(ImageButton):
    imgFile = 'widgets/images/chiro.png'

class DaytimeButton(ImageButton):
    imgFile = 'widgets/images/daytime.png'

class WeekdayButton(ImageButton):
    imgFile = 'widgets/images/weekday.png'

class RangeButton(ImageButton):
    imgFile = 'widgets/images/range.png'

