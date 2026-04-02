import tkinter as tk
from PIL import Image, ImageTk


class ImageIcon(tk.Label):
    img = None
    imgFile = None
    def __init__(self, *args, **kwargs):
        size = 24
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
        self.grid(padx=0, pady=0)

    def commandShell(self):
        self.command(self.userdata)

class EditIcon(ImageIcon):
    imgFile = 'widgets/images/EditButton.png'

class ViewIcon(ImageIcon):
    imgFile = 'widgets/images/ViewButton.png'

class CopyIcon(ImageIcon):
    imgFile = 'widgets/images/CopyIcon.png'

class SaveIcon(ImageIcon):
    imgFile = 'widgets/images/SaveIcon.png'

class DeleteIcon(ImageIcon):
    imgFile = 'widgets/images/DeleteIcon.png'

class NewIcon(ImageIcon):
    imgFile = 'widgets/images/NewIcon.png'

class MergeIcon(ImageIcon):
    imgFile = 'widgets/images/MergeIcon.png'

class CloseIcon(ImageIcon):
    imgFile = 'widgets/images/CloseIcon.png'

class ChiroIcon(ImageIcon):
    imgFile = 'widgets/images/chiro.png'

class DaytimeIcon(ImageIcon):
    imgFile = 'widgets/images/daytime.png'

class WeekdayIcon(ImageIcon):
    imgFile = 'widgets/images/weekday.png'

class RangeIcon(ImageIcon):
    imgFile = 'widgets/images/range.png'

