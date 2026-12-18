from PIL import Image, ImageTk
import sys, os

project_root = os.path.abspath(sys.argv[0] if len(sys.argv) > 0 else '.')
icons_path = os.path.join(os.path.split(project_root)[0], 'icons')

# Load and resize icons
def load_icon(path, size=(32, 32)):
    img = Image.open(path)
    img = img.resize(size, Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)

def get_room_icons():
    return {
        'Wohnen': load_icon(os.path.join(icons_path, 'living.png')),
        'Kochen': load_icon(os.path.join(icons_path, 'kitchen.png')),
        'Bad': load_icon(os.path.join(icons_path, 'bathroom.png')),
        'Gerald': load_icon(os.path.join(icons_path, 'office.png')),
        'Aussen': load_icon(os.path.join(icons_path, 'outside.png')),
        'raspberry1': load_icon(os.path.join(icons_path, 'raspberry1.png')),
        'raspberry2': load_icon(os.path.join(icons_path, 'raspberry2.png')),
        'warning': load_icon(os.path.join(icons_path, 'warn.png')),
        'ok': load_icon(os.path.join(icons_path, 'ok.png')),
    }
