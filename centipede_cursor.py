"""Animated centipede that follows the mouse cursor.

Run with: python centipede_cursor.py
Close with Esc or right-click the centipede and choose Exit.
"""

import math
import tkinter as tk


class CentipedeApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Centipede cursor")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "#010101")
        self.root.configure(bg="#010101")

        w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+0+0")
        self.canvas = tk.Canvas(self.root, bg="#010101", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-3>", self.show_menu)
        self.root.bind("<Escape>", lambda _event: self.root.destroy())

        self.menu = tk.Menu(self.root, tearoff=False)
        self.menu.add_command(label="Спрятать на 10 секунд", command=self.hide)
        self.menu.add_separator()
        self.menu.add_command(label="Выйти", command=self.root.destroy)

        self.n = 24
        x, y = self.root.winfo_pointerx(), self.root.winfo_pointery()
        self.points = [(x - i * 8, y) for i in range(self.n)]
        self.last_mouse = (x, y)
        self.hidden_until = 0
        self.tick()
        self.root.mainloop()

    def show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def hide(self):
        self.root.withdraw()
        self.root.after(10000, self.root.deiconify)

    def tick(self):
        mx, my = self.root.winfo_pointerx(), self.root.winfo_pointery()
        self.points[0] = (mx, my)
        for i in range(1, self.n):
            px, py = self.points[i - 1]
            x, y = self.points[i]
            dx, dy = px - x, py - y
            distance = math.hypot(dx, dy) or 1
            spacing = 9.5
            # Keep the body stretched while adding a little springiness.
            target_x = px - dx / distance * spacing
            target_y = py - dy / distance * spacing
            self.points[i] = (x + (target_x - x) * 0.42, y + (target_y - y) * 0.42)
        self.draw()
        self.root.after(16, self.tick)

    def draw(self):
        c = self.canvas
        c.delete("all")
        # Tail first, head last for clean layering.
        for i in range(self.n - 1, -1, -1):
            x, y = self.points[i]
            radius = 5.3 if i else 7.3
            color = "#a8d34f" if i % 2 else "#8fbd36"
            c.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=color,
                outline="#273512",
                width=1,
            )
            if i < self.n - 1:
                nx, ny = self.points[i + 1]
                # Two pairs of tiny legs angled away from the body.
                dx, dy = x - nx, y - ny
                d = math.hypot(dx, dy) or 1
                px, py = -dy / d, dx / d
                for side in (-1, 1):
                    bend_x = x + px * side * 6 - dx / d * 2
                    bend_y = y + py * side * 6 - dy / d * 2
                    foot_x = bend_x + dx / d * 5 + px * side * 2
                    foot_y = bend_y + dy / d * 5 + py * side * 2
                    c.create_line(
                        x, y, bend_x, bend_y, foot_x, foot_y, fill="#304518", width=1
                    )

        hx, hy = self.points[0]
        # Head eyes.
        c.create_oval(hx - 4, hy - 3, hx - 1, hy, fill="#161616", outline="")
        c.create_oval(hx + 1, hy - 3, hx + 4, hy, fill="#161616", outline="")
        # Antennae follow the direction of movement/body.
        tx, ty = self.points[1]
        dx, dy = hx - tx, hy - ty
        d = math.hypot(dx, dy) or 1
        px, py = -dy / d, dx / d
        for side in (-1, 1):
            ex = hx + dx / d * 14 + px * side * 8
            ey = hy + dy / d * 14 + py * side * 8
            c.create_line(
                hx + px * side * 3, hy + py * side * 3, ex, ey, fill="#304518", width=2
            )


if __name__ == "__main__":
    CentipedeApp()
