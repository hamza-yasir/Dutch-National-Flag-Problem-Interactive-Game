"""
Dutch National Flag - Interactive Game (Tkinter UI)
Separated from logic in dnf_logic.py
"""

import tkinter as tk
from tkinter import font as tkfont
import copy
import threading
import time

from Logic import (
    GameState, GreedySolver, BruteForceSolver, DivideConquerSolver,
    ALGO_INFO, N
)

# ─── Theme ────────────────────────────────────────────────────────────────────

THEME = {
    "bg":        "#010127",
    "panel":     "#1a1a24",
    "border":    "#2a2a3a",
    "text":      "#e8e8f0",
    "muted":     "#afafbe",
    "accent":    "#6121f8",
    "R":         "#e05252",
    "W":         "#d4d4e8",
    "B":         "#4a7fe0",
    "R_dark":    "#8a2020",
    "W_dark":    "#888899",
    "B_dark":    "#1a3a80",
    "selected":  "#f5c842",
    "success":   "#52c47a",
    "warning":   "#e0a050",
    "ptr_low":   "#52c47a",
    "ptr_mid":   "#f5c842",
    "ptr_high":  "#00d4ff",
}

BLOCK_W = 62
BLOCK_H = 54
GAP = 8


# ─── Main App ─────────────────────────────────────────────────────────────────

class DNFApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dutch National Flag — Algorithm Analyzer")
        self.configure(bg=THEME["bg"])
        self.resizable(False, False)

        self.state_obj = GameState()
        self.solver = None
        self.algo_running = False
        self.algo_name = ""
        self.algo_steps = 0
        self.greedy_ptrs = {}
        self.message = ""
        self.message_color = THEME["text"]
        self.game_solved = False

        self._build_ui()
        self._refresh()

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        W = N * (BLOCK_W + GAP) + 100

        # ── Header
        hdr = tk.Frame(self, bg=THEME["bg"])
        hdr.pack(fill="x", padx=24, pady=(18, 4))

        tk.Label(hdr, text="Dutch National Flag", font=("Courier New", 22, "bold"),
                 fg=THEME["accent"], bg=THEME["bg"]).pack(side="left")
        tk.Label(hdr, text="Algorithm Analyzer", font=("Courier New", 14),
                 fg=THEME["muted"], bg=THEME["bg"]).pack(side="left", padx=(10, 0), pady=(6, 0))

        sep = tk.Frame(self, bg=THEME["border"], height=1)
        sep.pack(fill="x", padx=24, pady=(4, 12))

        # ── Main canvas (array + pointers)
        canvas_h = BLOCK_H + 90
        self.canvas = tk.Canvas(self, width=W, height=canvas_h,
                                bg=THEME["bg"], highlightthickness=0)
        self.canvas.pack(padx=24)
        self.canvas.bind("<Button-1>", self._on_click)

        # ── Message bar
        self.msg_var = tk.StringVar(value="")
        self.msg_label = tk.Label(self, textvariable=self.msg_var,
                                  font=("Courier New", 13, "bold"),
                                  fg=THEME["success"], bg=THEME["bg"], height=2)
        self.msg_label.pack(pady=(4, 0))

        # ── Stats row
        stats_frame = tk.Frame(self, bg=THEME["panel"], bd=0)
        stats_frame.pack(fill="x", padx=24, pady=(8, 0))

        self.stat_moves   = self._stat_box(stats_frame, "YOUR MOVES", "0")
        self._divider(stats_frame)
        self.stat_optimal = self._stat_box(stats_frame, "OPTIMAL", "—")
        self._divider(stats_frame)
        self.stat_eff     = self._stat_box(stats_frame, "EFFICIENCY", "—")
        self._divider(stats_frame)
        self.stat_algo    = self._stat_box(stats_frame, "ALGORITHM", "—")
        self._divider(stats_frame)
        self.stat_steps   = self._stat_box(stats_frame, "ALGO STEPS", "0")
        self._divider(stats_frame)
        self.stat_seed    = self._stat_box(stats_frame, "SEED", str(self.state_obj.seed))

        sep2 = tk.Frame(self, bg=THEME["border"], height=1)
        sep2.pack(fill="x", padx=24, pady=(10, 10))

        # ── Buttons
        btn_frame = tk.Frame(self, bg=THEME["bg"])
        btn_frame.pack(pady=(0, 10))

        self._btn(btn_frame, "↺  Reset", self._reset, col=THEME["muted"])
        self._btn(btn_frame, "⟳  New Pattern", self._new_pattern)
        tk.Frame(btn_frame, bg=THEME["bg"], width=20).pack(side="left")
        self._btn(btn_frame, "▶  Greedy",          lambda: self._run_algo("Greedy"),          col="#52c47a")
        self._btn(btn_frame, "▶  Brute Force",      lambda: self._run_algo("Brute Force"),     col=THEME["warning"])
        self._btn(btn_frame, "▶  Divide & Conquer", lambda: self._run_algo("Divide & Conquer"), col=THEME["accent"])

        sep3 = tk.Frame(self, bg=THEME["border"], height=1)
        sep3.pack(fill="x", padx=24, pady=(4, 10))

        # ── Algorithm info panel
        self.info_frame = tk.Frame(self, bg=THEME["panel"])
        self.info_frame.pack(fill="x", padx=24, pady=(0, 14))

        self.info_name  = tk.Label(self.info_frame, text="", font=("Courier New", 12, "bold"),
                                   fg=THEME["accent"], bg=THEME["panel"])
        self.info_name.pack(side="left", padx=(12, 6), pady=6)

        self.info_time  = self._info_pill(self.info_frame, "Time: —")
        self.info_space = self._info_pill(self.info_frame, "Space: —")
        self.info_desc  = tk.Label(self.info_frame, text="Select an algorithm to begin.",
                                   font=("Courier New", 11), fg=THEME["muted"], bg=THEME["panel"])
        self.info_desc.pack(side="left", padx=10, pady=6)

        # ── Legend
        leg = tk.Frame(self, bg=THEME["bg"])
        leg.pack(pady=(0, 14))
        for color, label in [("R", "Red"), ("W", "White"), ("B", "Blue")]:
            f = tk.Frame(leg, bg=THEME[color], width=18, height=18)
            f.pack(side="left", padx=(10, 3))
            tk.Label(leg, text=label, font=("Courier New", 11),
                     fg=THEME["muted"], bg=THEME["bg"]).pack(side="left", padx=(0, 8))

        tk.Label(leg, text="  Click two blocks to swap them  (Player mode)",
                 font=("Courier New", 10), fg=THEME["muted"], bg=THEME["bg"]).pack(side="left")

    def _stat_box(self, parent, label, value):
        f = tk.Frame(parent, bg=THEME["panel"])
        f.pack(side="left", expand=True, fill="x", padx=1, pady=1)
        tk.Label(f, text=label, font=("Courier New", 9), fg=THEME["muted"],
                 bg=THEME["panel"]).pack(pady=(8, 0))
        var = tk.StringVar(value=value)
        tk.Label(f, textvariable=var, font=("Courier New", 16, "bold"),
                 fg=THEME["text"], bg=THEME["panel"]).pack(pady=(0, 8))
        return var

    def _divider(self, parent):
        tk.Frame(parent, bg=THEME["border"], width=1).pack(side="left", fill="y")

    def _btn(self, parent, text, cmd, col=None):
        c = col or THEME["accent"]
        b = tk.Button(parent, text=text, command=cmd,
                      font=("Courier New", 11, "bold"),
                      fg=c, bg=THEME["panel"],
                      activeforeground=THEME["text"], activebackground=THEME["border"],
                      relief="flat", padx=14, pady=7, cursor="hand2",
                      highlightbackground=THEME["border"], highlightthickness=1)
        b.pack(side="left", padx=5)
        return b

    def _info_pill(self, parent, text):
        var = tk.StringVar(value=text)
        tk.Label(parent, textvariable=var, font=("Courier New", 11),
                 fg=THEME["bg"], bg=THEME["accent"],
                 padx=8, pady=3).pack(side="left", padx=4, pady=6)
        return var

    # ── Drawing ───────────────────────────────────────────────────────────────

    def _refresh(self):
        self._draw_array()
        self._update_stats()

    def _draw_array(self):
        self.canvas.delete("all")
        arr = self.solver.arr if self.solver else self.state_obj.arr
        total_w = N * (BLOCK_W + GAP) - GAP
        start_x = (self.canvas.winfo_reqwidth() - total_w) // 2
        y0 = 40

        for i, ch in enumerate(arr):
            x = start_x + i * (BLOCK_W + GAP)

            # Shadow
            self.canvas.create_rectangle(x+3, y0+3, x+BLOCK_W+3, y0+BLOCK_H+3,
                                         fill="#000000", outline="")

            # Block
            sel = (not self.algo_running and self.state_obj.selected == i)
            border = THEME["selected"] if sel else THEME["border"]
            bw = 3 if sel else 1
            self.canvas.create_rectangle(x, y0, x+BLOCK_W, y0+BLOCK_H,
                                         fill=THEME[ch], outline=border, width=bw)

            # Letter
            dark = THEME[f"{ch}_dark"]
            self.canvas.create_text(x + BLOCK_W//2, y0 + BLOCK_H//2,
                                    text=ch, font=("Courier New", 18, "bold"), fill=dark)

            # Index
            self.canvas.create_text(x + BLOCK_W//2, y0 + BLOCK_H + 14,
                                    text=str(i), font=("Courier New", 9), fill=THEME["muted"])

        # Pointer indicators (Greedy only)
        if self.algo_name == "Greedy" and self.solver and not self.solver.done:
            ptrs = self.solver.pointers
            for key, color, label, off in [
                ("low",  THEME["ptr_low"],  "L", -32),
                ("mid",  THEME["ptr_mid"],  "M", -20),
                ("high", THEME["ptr_high"], "H", -8),
            ]:
                idx = ptrs.get(key, -1)
                if 0 <= idx < N:
                    x = start_x + idx * (BLOCK_W + GAP) + BLOCK_W // 2
                    self.canvas.create_oval(x-6, y0+off-6, x+6, y0+off+6, fill=color, outline="")
                    self.canvas.create_text(x+14, y0+off, text=label,
                                            font=("Courier New", 9, "bold"), fill=color)

    def _update_stats(self):
        gs = self.state_obj
        self.stat_moves.set(str(gs.moves))
        self.stat_seed.set(str(gs.seed))

        if self.algo_running or self.solver:
            steps = self.solver.steps if self.solver else self.algo_steps
            self.stat_steps.set(str(steps))
            self.stat_algo.set(self.algo_name[:12])
        else:
            self.stat_steps.set("0")
            self.stat_algo.set("(player)")

        if self.game_solved and not self.algo_running:
            opt = gs.optimal_moves()
            eff = gs.efficiency()
            self.stat_optimal.set(str(opt))
            color = THEME["success"] if eff >= 90 else THEME["warning"] if eff >= 60 else "#e05252"
            self.stat_eff.set(f"{eff}%")

        # Update info panel
        if self.algo_name and self.algo_name in ALGO_INFO:
            info = ALGO_INFO[self.algo_name]
            self.info_name.config(text=self.algo_name)
            self.info_time.set(f"Time: {info['time']}")
            self.info_space.set(f"Space: {info['space']}")
            self.info_desc.config(text=info["desc"])
        elif not self.algo_name:
            self.info_name.config(text="")
            self.info_time.set("Time: —")
            self.info_space.set("Space: —")
            self.info_desc.config(text="Select an algorithm to begin.")

    def _set_message(self, text, color=None):
        self.msg_var.set(text)
        self.msg_label.config(fg=color or THEME["text"])

    # ── Interactions ──────────────────────────────────────────────────────────

    def _on_click(self, event):
        if self.algo_running:
            return

        arr = self.state_obj.arr
        total_w = N * (BLOCK_W + GAP) - GAP
        start_x = (self.canvas.winfo_reqwidth() - total_w) // 2
        y0 = 40

        clicked = None
        for i in range(N):
            x = start_x + i * (BLOCK_W + GAP)
            if x <= event.x <= x + BLOCK_W and y0 <= event.y <= y0 + BLOCK_H:
                clicked = i
                break

        if clicked is None:
            return

        gs = self.state_obj
        if gs.selected is None:
            gs.selected = clicked
        else:
            if gs.selected != clicked:
                gs.swap(gs.selected, clicked)
                self.game_solved = gs.is_solved()
                if self.game_solved:
                    opt = gs.optimal_moves()
                    eff = gs.efficiency()
                    star = "★★★" if eff >= 90 else "★★☆" if eff >= 70 else "★☆☆"
                    self._set_message(f"Solved!  {star}  {gs.moves} moves  (optimal: {opt})", THEME["success"])
                    self._update_stats()
                else:
                    self._set_message("")
            gs.selected = None

        self._refresh()

    def _reset(self):
        if self.algo_running:
            return
        self.solver = None
        self.algo_running = False
        self.algo_name = ""
        self.algo_steps = 0
        self.game_solved = False
        self.state_obj.reset()
        self._set_message("")
        self.stat_optimal.set("—")
        self.stat_eff.set("—")
        self._refresh()

    def _new_pattern(self):
        if self.algo_running:
            return
        self.solver = None
        self.algo_running = False
        self.algo_name = ""
        self.algo_steps = 0
        self.game_solved = False
        self.state_obj.generate_new()
        self._set_message("")
        self.stat_optimal.set("—")
        self.stat_eff.set("—")
        self._refresh()

    # ── Algorithm Runner ──────────────────────────────────────────────────────

    def _run_algo(self, name):
        if self.algo_running:
            return

        self.state_obj.reset()
        self.algo_name = name
        self.algo_running = True
        self.game_solved = False
        self._set_message(f"Running {name}…", THEME["muted"])
        self.stat_optimal.set("—")
        self.stat_eff.set("—")

        arr = self.state_obj.arr
        if name == "Greedy":
            self.solver = GreedySolver(arr)
        elif name == "Brute Force":
            self.solver = BruteForceSolver(arr)
        else:
            self.solver = DivideConquerSolver(arr)

        thread = threading.Thread(target=self._algo_loop, daemon=True)
        thread.start()

    def _algo_loop(self):
        delay = 0.18
        while not self.solver.done:
            self.solver.step()
            # Sync display arr
            self.state_obj.arr = self.solver.arr[:]
            self.after(0, self._refresh)
            time.sleep(delay)

        self.after(0, self._on_algo_done)

    def _on_algo_done(self):
        self.algo_running = False
        steps = self.solver.steps
        self._set_message(
            f"{self.algo_name} complete — {steps} steps",
            THEME["success"]
        )
        self._update_stats()
        self._draw_array()


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = DNFApp()
    app.mainloop()  