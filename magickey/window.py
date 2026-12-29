"""The main window and the icon next to the clock."""
import os
import queue
import tkinter as tk

import pystray
from PIL import ImageTk

import settings
from . import language
from .acronyms import ensure_user_file
from .hotkey import HotkeyListener
from .logo import make_banner, make_logo

BG, CARD, INK, MUTED = "#171D4A", "#222A66", "#F4F5FF", "#A9B2E0"
ACCENT, OK, BAD = "#5CD6F5", "#5BE3A0", "#FF8A8A"
GOLD, NIGHT, BUTTON = "#FFC95C", "#10143A", "#343E8C"
FONT = "Segoe UI"

STATUS = {"on": (OK, "pause"), "off": (MUTED, "resume"), "busy": (BAD, "retry"), "error": (BAD, None)}  # color, button


class App:
    def __init__(self):
        self.events = queue.Queue()     # messages from the background threads to the window
        self.told_about_tray = False
        self.state = None
        self.text = language.text()
        self.root = tk.Tk()
        self.build()
        self.listener = HotkeyListener(lambda s: self.events.put(("status", s)))
        self.tray = pystray.Icon("MagicKey", make_logo(64), self.text["title"], pystray.Menu(
            pystray.MenuItem(lambda item: self.text["open"], lambda: self.events.put(("show", None)), default=True),
            pystray.MenuItem(lambda item: self.text["toggle"], lambda: self.events.put(("toggle", None))),
            pystray.MenuItem(lambda item: self.text["quit"], lambda: self.events.put(("quit", None)))))

    def build(self):
        """Fills the window. Called again after a language switch."""
        root, text = self.root, self.text
        start, end = ("right", "left") if text["right_to_left"] else ("left", "right")
        edge, columns = ("e", (2, 1, 0)) if text["right_to_left"] else ("w", (0, 1, 2))
        root.title(text["title"])
        root.configure(bg=BG, padx=28, pady=12)
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.hide)
        self.icon_image = ImageTk.PhotoImage(make_logo(64), master=root)
        self.logo_image = ImageTk.PhotoImage(make_banner(220), master=root)
        root.iconphoto(True, self.icon_image)

        top = tk.Label(root, text=text["switch"], font=(FONT, 10, "underline"), bg=BG, fg=ACCENT, cursor="hand2")
        top.bind("<Button-1>", lambda event: self.switch_language())
        top.pack(anchor="ne" if end == "right" else "nw")
        tk.Label(root, image=self.logo_image, bg=BG).pack()
        tk.Label(root, text=text["title"], font=(FONT, 24, "bold"), bg=BG, fg=GOLD).pack()
        self.status = tk.Label(root, text=text["starting"], font=(FONT, 11, "bold"), bg=BG, fg=MUTED)
        self.status.pack(pady=(0, 8))

        how = tk.Frame(root, bg=BG)
        how.pack(pady=(0, 12))
        tk.Label(how, text=text["how"], font=(FONT, 12), bg=BG, fg=INK).pack(side=start)
        tk.Label(how, text=settings.HOTKEY.upper(), font=(FONT, 12, "bold"), bg=GOLD, fg=NIGHT,
                 padx=10, pady=2).pack(side=start, padx=8)

        card = tk.Frame(root, bg=CARD, padx=18, pady=10)
        card.pack(fill="x")
        card.columnconfigure(columns[2], weight=1)
        for row, (before, arrow, after) in enumerate(text["examples"]):
            tk.Label(card, text=before, font=(FONT, 11), bg=CARD, fg=MUTED).grid(
                row=row, column=columns[0], sticky=edge, pady=1)
            tk.Label(card, text=arrow, font=(FONT, 11), bg=CARD, fg=ACCENT).grid(
                row=row, column=columns[1], padx=12)
            tk.Label(card, text=after, font=(FONT, 11, "bold"), bg=CARD, fg=INK).grid(
                row=row, column=columns[2], sticky=edge)

        tk.Label(root, text=text["undo_hint"],
                 font=(FONT, 10), bg=BG, fg=ACCENT).pack(pady=(10, 0))

        link = tk.Label(root, text=text["edit_acronyms"], font=(FONT, 10, "underline"),
                        bg=BG, fg=ACCENT, cursor="hand2")
        link.bind("<Button-1>", lambda event: os.startfile(ensure_user_file()))
        link.pack(pady=(4, 0))

        buttons = tk.Frame(root, bg=BG)
        buttons.pack(fill="x", pady=(10, 0))
        self.toggle_button = self.button(buttons, text["pause"], self.toggle, ACCENT, NIGHT)
        self.button(buttons, text["hide"], self.hide, BUTTON, INK)
        self.button(buttons, text["quit"], self.quit, BUTTON, INK)
        tk.Label(root, text=text["keeps_running"],
                 font=(FONT, 9), bg=BG, fg=MUTED).pack(pady=(8, 0))

    def button(self, parent, text, command, bg, fg):
        b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg, font=(FONT, 11, "bold"),
                      activebackground=GOLD, activeforeground=NIGHT, relief="flat", bd=0,
                      width=8, pady=6, cursor="hand2")
        b.pack(side="right" if self.text["right_to_left"] else "left", expand=True, fill="x", padx=4)
        return b

    def set_status(self, state):
        self.state = state
        color, button = STATUS[state]
        self.status.config(text=self.text["status"][state], fg=color)
        self.toggle_button.config(text=self.text[button] if button else "", state="normal" if button else "disabled")
        self.tray.icon = make_logo(64, active=state == "on")

    def switch_language(self):
        self.text = language.switch()
        for widget in self.root.winfo_children():
            widget.destroy()
        self.build()
        self.tray.title = self.text["title"]
        self.tray.update_menu()
        if self.state:
            self.set_status(self.state)

    def toggle(self):
        self.listener.toggle()

    def show(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def hide(self):
        self.root.withdraw()
        if not self.told_about_tray:
            self.told_about_tray = True
            self.tray.notify(self.text["tray_note"], self.text["title"])

    def quit(self):
        self.tray.stop()
        self.root.destroy()

    def poll(self):
        while not self.events.empty():
            name, value = self.events.get()
            if name == "status":
                self.set_status(value)
            elif name == "quit":
                return self.quit()
            else:
                getattr(self, name)()
        self.root.after(100, self.poll)

    def run(self):
        self.tray.run_detached()
        self.listener.start()
        self.poll()
        self.root.mainloop()
