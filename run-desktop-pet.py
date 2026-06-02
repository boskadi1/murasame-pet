from pathlib import Path
import random
import tkinter as tk
from tkinter import Menu

from PIL import Image, ImageTk


ROOT = Path(__file__).resolve().parent
ACTIONS = ROOT / "actions"

SPRITES = {
    "idle": "01_idle_standing.png",
    "walk": "02_walk_step.png",
    "hover": "03_hover_floating.png",
    "wave": "04_wave.png",
    "annoyed": "05_annoyed_puffed_cheeks.png",
    "surprised": "06_surprised.png",
    "sleepy": "07_sleepy_sitting.png",
    "happy": "08_clicked_happy_reaction.png",
}

LINES = {
    "idle": ["吾在这里。", "今天也要好好供奉吾。"],
    "walk": ["带路吧。", "别走太快。"],
    "hover": ["吾可是神灵哦。", "轻飘飘的。"],
    "wave": ["喂，看到吾了吗？", "这里这里。"],
    "annoyed": ["哼。", "才没有闹别扭。"],
    "surprised": ["欸？", "突然做什么啦。"],
    "sleepy": ["困了。", "稍微休息一下。"],
    "happy": ["嘿嘿。", "这样也不错。"],
}

FRAME_MS = round(1000 / 30)
CANVAS_W = 410
CANVAS_H = 514
KEY_COLOR = "#00ff00"


class DesktopPet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Murasame Pet")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=KEY_COLOR)
        self.root.wm_attributes("-transparentcolor", KEY_COLOR)

        x = max(40, self.root.winfo_screenwidth() - CANVAS_W - 80)
        y = max(40, self.root.winfo_screenheight() - CANVAS_H - 120)
        self.root.geometry(f"{CANVAS_W}x{CANVAS_H}+{x}+{y}")

        self.canvas = tk.Canvas(
            self.root,
            width=CANVAS_W,
            height=CANVAS_H,
            bg=KEY_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.images = self.load_images()
        self.current_action = "idle"
        self.drag_offset = None
        self.frame_job = None
        self.bubble_job = None

        self.sprite_id = self.canvas.create_image(
            CANVAS_W // 2,
            CANVAS_H // 2,
            image=self.images["idle"],
            anchor="center",
        )
        self.bubble_id = self.canvas.create_text(
            CANVAS_W // 2,
            34,
            text="",
            fill="#3a2a31",
            font=("Microsoft YaHei UI", 12),
            width=220,
            justify="center",
            state="hidden",
        )

        self.menu = self.create_menu()
        self.bind_events()
        self.root.after(1200, lambda: self.say("idle"))

    def load_images(self):
        loaded = {}
        for action, filename in SPRITES.items():
            loaded[action] = self.open_image(ACTIONS / "normalized_410x514" / filename)

        transition_root = ACTIONS / "motion_transitions_30fps"
        for from_action in SPRITES:
            for to_action in SPRITES:
                if from_action == to_action:
                    continue
                frames = []
                folder = transition_root / f"{from_action}_to_{to_action}"
                for i in range(12):
                    frames.append(self.open_image(folder / f"frame_{i:02d}.png"))
                loaded[(from_action, to_action)] = frames
        return loaded

    def open_image(self, path):
        image = Image.open(path).convert("RGBA")
        return ImageTk.PhotoImage(image)

    def create_menu(self):
        menu = Menu(self.root, tearoff=0)
        for label, action in [
            ("待机", "idle"),
            ("走路", "walk"),
            ("漂浮", "hover"),
            ("挥手", "wave"),
            ("生气", "annoyed"),
            ("惊讶", "surprised"),
            ("困倦", "sleepy"),
            ("开心", "happy"),
        ]:
            menu.add_command(label=label, command=lambda a=action: self.set_action(a))
        menu.add_separator()
        menu.add_command(label="退出", command=self.root.destroy)
        return menu

    def bind_events(self):
        self.root.bind("<ButtonPress-1>", self.start_drag)
        self.root.bind("<B1-Motion>", self.drag)
        self.root.bind("<ButtonRelease-1>", self.finish_drag)
        self.root.bind("<Button-3>", self.show_menu)
        self.root.bind("<Double-Button-1>", lambda _event: self.set_action("happy"))
        self.root.bind("<Escape>", lambda _event: self.root.destroy())

    def start_drag(self, event):
        self.drag_offset = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def drag(self, event):
        if not self.drag_offset:
            return
        dx, dy = self.drag_offset
        self.root.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def finish_drag(self, _event):
        self.drag_offset = None

    def show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def say(self, action):
        self.canvas.itemconfigure(self.bubble_id, text=random.choice(LINES[action]), state="normal")
        if self.bubble_job:
            self.root.after_cancel(self.bubble_job)
        self.bubble_job = self.root.after(1700, lambda: self.canvas.itemconfigure(self.bubble_id, state="hidden"))

    def set_action(self, action):
        if action == self.current_action:
            self.say(action)
            return

        if self.frame_job:
            self.root.after_cancel(self.frame_job)
            self.frame_job = None

        previous = self.current_action
        self.current_action = action
        frames = self.images[(previous, action)]
        self.say(action)
        self.play_frames(frames, 0, action)

    def play_frames(self, frames, index, final_action):
        if index >= len(frames):
            self.canvas.itemconfigure(self.sprite_id, image=self.images[final_action])
            return

        self.canvas.itemconfigure(self.sprite_id, image=frames[index])
        self.frame_job = self.root.after(
            FRAME_MS,
            lambda: self.play_frames(frames, index + 1, final_action),
        )

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    DesktopPet().run()
