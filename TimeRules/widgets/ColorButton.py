import tkinter as tk
from tkinter import font as tkfont


class ColorButton(tk.Canvas):
    """A lightweight Button-like widget implemented on a Canvas.

    Supports the common `tk.Button` options: `text`, `image`, `command`,
    `bg`/`fg`, `activebackground`/`activeforeground`, `state`, `font`,
    `relief`, `borderwidth`, `padx`/`pady`. Also implements `configure`,
    `cget` and `invoke()`.
    """

    _DEFAULTS = dict(
        text="",
        image=None,
        command=None,
        bg="#f0f0f0",
        fg="#000000",
        activebackground="#d9d9d9",
        activeforeground="#000000",
        disabledforeground="#a3a3a3",
        borderwidth=2,
        relief="raised",
        padx=8,
        pady=4,
        font=None,
        state="normal",
        takefocus=True,
    )

    def __init__(self, master=None, **kwargs):
        opts = dict(self._DEFAULTS)
        opts.update(kwargs)

        width = opts.pop("width", None)
        height = opts.pop("height", None)

        super().__init__(master, highlightthickness=0, bg=opts["bg"])

        self._opts = opts
        self._command = opts.get("command")

        self._font = opts["font"] or tkfont.nametofont("TkDefaultFont")

        # ids for canvas items
        self._rect_id = None
        self._content_id = None

        self._pressed = False

        # create visuals
        self._create_items(width, height)

        # events
        self.bind("<ButtonPress-1>", self._on_press, add=True)
        self.bind("<ButtonRelease-1>", self._on_release, add=True)
        self.bind("<Enter>", self._on_enter, add=True)
        self.bind("<Leave>", self._on_leave, add=True)
        if opts.get("takefocus"):
            self.configure(takefocus=1)
            self.bind("<Key-space>", self._on_key_activate, add=True)
            self.bind("<Key-Return>", self._on_key_activate, add=True)

        self._update_appearance()

    def _create_items(self, width, height):
        text = self._opts.get("text")
        img = self._opts.get("image")
        padx = self._opts.get("padx")
        pady = self._opts.get("pady")

        # measure desired size if not provided
        if width is None or height is None:
            w = h = 0
            if img:
                try:
                    w = img.width()
                    h = img.height()
                except Exception:
                    w = h = 0
            if text:
                fw = tkfont.Font(font=self._font)
                tw = fw.measure(text)
                th = fw.metrics("linespace")
                w = max(w, tw)
                h = max(h, th)

            width = width or (w + 2 * padx + 2)
            height = height or (h + 2 * pady + 2)

        self.config(width=width, height=height)

        # rectangle for background/border
        self._rect_id = self.create_rectangle(
            0,
            0,
            width,
            height,
            outline="",
            width=self._opts.get("borderwidth"),
            tags=("rect",),
        )

        # content (text or image)
        if img:
            self._content_id = self.create_image(width // 2, height // 2, image=img, tags=("content",))
        else:
            self._content_id = self.create_text(
                width // 2,
                height // 2,
                text=text,
                font=self._font,
                fill=self._opts.get("fg"),
                tags=("content",),
            )

    def _on_press(self, event):
        if self._opts.get("state") != "normal":
            return
        self._pressed = True
        self._apply_pressed_look()

    def _on_release(self, event):
        if self._opts.get("state") != "normal":
            return
        self.move(self._content_id, -1, -1)

        if self._pressed:
            self._pressed = False
            self._update_appearance()
            # check if release occurred inside widget
            x, y = event.x, event.y
            if 0 <= x <= int(self.cget("width")) and 0 <= y <= int(self.cget("height")):
                self.invoke()

    def _on_enter(self, event):
        if self._opts.get("state") != "normal":
            return
        self.itemconfigure(self._rect_id, fill=self._opts.get("activebackground"))
        if not self._opts.get("image"):
            self.itemconfigure(self._content_id, fill=self._opts.get("activeforeground"))

    def _on_leave(self, event):
        if self._opts.get("state") != "normal":
            return
        self._update_appearance()

    def _on_key_activate(self, event):
        if self._opts.get("state") != "normal":
            return
        self._flash()
        self.invoke()

    def _flash(self):
        orig = self._opts.get("bg")
        active = self._opts.get("activebackground")

        self.itemconfigure(self._rect_id, fill=active)
        self.after(120, lambda: self.itemconfigure(self._rect_id, fill=orig))

    def _apply_pressed_look(self):
        # simulate sunken
        self.itemconfigure(self._rect_id, fill=self._opts.get("activebackground"))
        self.move(self._content_id, 1, 1)

    def _update_appearance(self):
        state = self._opts.get("state")
        bg = self._opts.get("bg")
        fg = self._opts.get("fg")
        db_fg = self._opts.get("disabledforeground")

        relief = self._opts.get("relief")
        bw = self._opts.get("borderwidth")

        # rectangle config
        self.itemconfigure(self._rect_id, fill=bg, outline="black" if bw else "", width=bw)

        # content color
        if not self._opts.get("image"):
            self.itemconfigure(self._content_id, fill=(fg if state == "normal" else db_fg))

        # disabled look - call superclass configure to avoid recursion
        if state != "normal":
            super().configure(state="disabled")
        else:
            super().configure(state="normal")

    # Public API similar to tk.Button
    def configure(self, cnf=None, **kw):
        if cnf:
            if isinstance(cnf, dict):
                kw.update(cnf)
        # update stored options
        for k, v in list(kw.items()):
            if k in self._DEFAULTS or k in ("width", "height"):
                self._opts[k] = v
                if k == "command":
                    self._command = v
                if k == "bg":
                    super().configure(bg=v)
                if k in ("width", "height"):
                    try:
                        super().configure(**{k: v})
                    except Exception:
                        pass
        # update drawn items for visible options
        if "text" in kw and self._content_id and not self._opts.get("image"):
            self.itemconfigure(self._content_id, text=self._opts.get("text"))
        if "fg" in kw and self._content_id and not self._opts.get("image"):
            self.itemconfigure(self._content_id, fill=self._opts.get("fg"))
        if "image" in kw:
            img = self._opts.get("image")
            if img:
                self.delete(self._content_id)
                w = int(self.cget("width"))
                h = int(self.cget("height"))
                self._content_id = self.create_image(w // 2, h // 2, image=img)
        if "state" in kw:
            # normalize
            st = self._opts.get("state")
            if st not in ("normal", "disabled"):
                st = "normal"
            self._opts["state"] = st
        # refresh appearance
        self._update_appearance()

    config = configure

    def cget(self, key):
        return self._opts.get(key)

    def invoke(self):
        if self._opts.get("state") != "normal":
            return
        if callable(self._command):
            return self._command()

    # convenience
    def enable(self):
        self.configure(state="normal")

    def disable(self):
        self.configure(state="disabled")


if __name__ == "__main__":
    # small demo
    root = tk.Tk()
    def say():
        print("clicked")

    b = ColorButton(root, text="Hello", bg="#3a7bd5", fg="white", activebackground="#2b5fa8", command=say)
    b.pack(padx=20, pady=20)
    tk.Label(root, text="Tab to the button and press Space/Enter").pack()
    root.mainloop()
