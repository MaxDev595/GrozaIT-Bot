"""Scorpion/centipede cursor effect inspired by the supplied video.

Run: python scorpion_cursor.py
Esc closes the effect; right-click opens a small menu.
"""

import math
import time
import tkinter as tk


class ScorpionCursor:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "#000001")
        self.root.configure(bg="#000001")
        self.root.geometry(f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}+0+0")
        self.canvas = tk.Canvas(self.root, bg="#000001", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.canvas.bind("<Button-3>", self.popup)
        self.menu = tk.Menu(self.root, tearoff=False)
        self.menu.add_command(label="Выйти", command=self.root.destroy)

        mx, my = self.root.winfo_pointerx(), self.root.winfo_pointery()
        self.mouse = (mx, my)
        self.previous_mouse = self.mouse
        # The head deliberately follows a point behind the cursor.
        self.head = (mx - 55, my + 20)
        self.body = [(mx - 55 - i * 8, my + 20) for i in range(34)]
        self.started = time.perf_counter()
        self.root.after(16, self.update)
        self.root.mainloop()

    def popup(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    @staticmethod
    def lerp(a, b, amount):
        return a + (b - a) * amount

    def update(self):
        mx, my = self.root.winfo_pointerx(), self.root.winfo_pointery()
        old_mx, old_my = self.mouse
        self.previous_mouse = self.mouse
        self.mouse = (mx, my)
        mdx, mdy = mx - old_mx, my - old_my
        movement = math.hypot(mdx, mdy)
        if movement > 0.5:
            # Keep a visible gap and place the head behind the direction of travel.
            nx, ny = mdx / movement, mdy / movement
            target = (mx - nx * 58, my - ny * 58)
        else:
            target = (mx - 40, my + 18)
        hx, hy = self.head
        self.head = (self.lerp(hx, target[0], .105),
                     self.lerp(hy, target[1], .105))
        self.body[0] = self.head
        for i in range(1, len(self.body)):
            px, py = self.body[i - 1]
            x, y = self.body[i]
            dx, dy = px - x, py - y
            distance = math.hypot(dx, dy) or 1
            gap = 8.2
            tx, ty = px - dx / distance * gap, py - dy / distance * gap
            self.body[i] = (self.lerp(x, tx, .20), self.lerp(y, ty, .20))
        self.draw()
        self.root.after(16, self.update)

    def draw(self):
        c = self.canvas
        c.delete("all")
        walk_time = (time.perf_counter() - self.started) * 5.0
        # A thin luminous spine makes the segments read like the video.
        for i in range(len(self.body) - 1, 0, -1):
            x, y = self.body[i]
            nx, ny = self.body[i - 1]
            dx, dy = nx - x, ny - y
            d = math.hypot(dx, dy) or 1
            px, py = -dy / d, dx / d
            width = 1.0 if i > 6 else 1.4
            c.create_line(x, y, nx, ny, fill="#9b9b9b", width=width)
            # Repeated rib/segment marks.
            half = 5.5 + (1 - i / len(self.body)) * 2
            c.create_line(x + px * half, y + py * half,
                          x - px * half, y - py * half,
                          fill="#cfcfcf", width=1)
            # Three pairs of articulated legs distributed along the body.
            if i % 2 == 0 and 2 < i < len(self.body) - 2:
                for side in (-1, 1):
                    # Alternating tripod-like gait: every other pair moves opposite.
                    phase = walk_time + i * .72 + (0 if side < 0 else math.pi)
                    step = math.sin(phase)
                    lift = max(0.0, math.sin(phase))
                    hip_x, hip_y = x + px * side * 3, y + py * side * 3
                    # Feet swing forward/back and rise slightly during the step.
                    stride = step * 7
                    knee_x = x + px * side * (12 + lift * 3) - dx / d * (3 + stride * .25)
                    knee_y = y + py * side * (12 + lift * 3) - dy / d * (3 + stride * .25)
                    foot_x = knee_x - dx / d * (7 + stride) + px * side * 3
                    foot_y = knee_y - dy / d * (7 + stride) + py * side * 3
                    foot_x -= px * lift * 5
                    foot_y -= py * lift * 5
                    c.create_line(hip_x, hip_y, knee_x, knee_y,
                                  foot_x, foot_y, fill="#bdbdbd", width=1.2)
                    c.create_oval(foot_x - 1.5, foot_y - 1.5,
                                  foot_x + 1.5, foot_y + 1.5,
                                  fill="#e6e6e6", outline="")

        hx, hy = self.body[0]
        tx, ty = self.body[1]
        dx, dy = hx - tx, hy - ty
        d = math.hypot(dx, dy) or 1
        px, py = -dy / d, dx / d
        # Head and antennae.
        c.create_oval(hx - 3, hy - 3, hx + 3, hy + 3,
                      outline="#eeeeee", width=1)
        for side in (-1, 1):
            ex = hx + dx / d * 15 + px * side * 8
            ey = hy + dy / d * 15 + py * side * 8
            c.create_line(hx + px * side * 2, hy + py * side * 2,
                          ex, ey, fill="#d0d0d0", width=1)
            c.create_oval(ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5,
                          fill="#ffffff", outline="")

        # Long curled tail: an extension of the last body direction.
        tail = list(reversed(self.body[-7:]))
        if len(tail) >= 2:
            bx, by = tail[-1]
            vx, vy = bx - tail[-2][0], by - tail[-2][1]
            vd = math.hypot(vx, vy) or 1
            for j in range(1, 13):
                angle = j * .28
                length = 8 + j * .8
                # Rotate the outgoing vector gradually into a hook.
                rx = (vx / vd * math.cos(angle) - vy / vd * math.sin(angle)) * length
                ry = (vx / vd * math.sin(angle) + vy / vd * math.cos(angle)) * length
                nx, ny = bx + rx, by + ry
                c.create_line(bx, by, nx, ny, fill="#bdbdbd", width=1)
                c.create_line(nx - rx * .15, ny - ry * .15,
                              nx + ry * .18, ny - rx * .18,
                              fill="#e0e0e0", width=1)
                bx, by = nx, ny


if __name__ == "__main__":
    ScorpionCursor()
