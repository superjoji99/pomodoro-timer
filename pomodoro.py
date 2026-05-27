#!/usr/bin/env python3
"""Pomodoro Timer — GUI"""

import tkinter as tk
import json
import threading
import winsound
from datetime import date
from pathlib import Path

# ── Palette ────────────────────────────────────────────────
BG      = "#16213e"
WORK_C  = "#e94560"
SHORT_C = "#4ade80"
LONG_C  = "#60a5fa"
TEXT_C  = "#f0f0f0"
DIM_C   = "#2d3f5e"
MID_C   = "#6b7280"

PHASES = {
    "work":        {"label": "WORK",        "color": WORK_C,  "secs": 25 * 60},
    "short_break": {"label": "SHORT BREAK", "color": SHORT_C, "secs":  5 * 60},
    "long_break":  {"label": "LONG BREAK",  "color": LONG_C,  "secs": 15 * 60},
}
SESSIONS_BEFORE_LONG = 4
STATS_PATH = Path.home() / ".pomodoro_stats.json"

CANVAS_SIZE = 280
R  = 108   # ring radius
W  = 20    # ring stroke width
CX = CY = CANVAS_SIZE // 2


# ── Stats helpers ──────────────────────────────────────────
def load_stats() -> dict:
    try:
        return json.loads(STATS_PATH.read_text())
    except Exception:
        return {}

def save_stats(stats: dict) -> None:
    STATS_PATH.write_text(json.dumps(stats))

def today_count(stats: dict) -> int:
    return stats.get(str(date.today()), 0)

def add_session(stats: dict) -> dict:
    key = str(date.today())
    stats[key] = stats.get(key, 0) + 1
    save_stats(stats)
    return stats

def beep_async(phase: str) -> None:
    def _beep():
        try:
            if phase == "work":
                winsound.Beep(880, 180)
                winsound.Beep(660, 280)
            else:
                winsound.Beep(660, 180)
                winsound.Beep(880, 380)
        except Exception:
            pass
    threading.Thread(target=_beep, daemon=True).start()

def fmt(secs: int) -> str:
    return f"{secs // 60:02d}:{secs % 60:02d}"


# ── App ────────────────────────────────────────────────────
class PomodoroApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Pomodoro Timer")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.stats         = load_stats()
        self.phase         = "work"
        self.session_index = 0
        self.remaining     = PHASES["work"]["secs"]
        self.running       = False
        self._after_id     = None

        self._build_ui()
        self._refresh()

    # ── UI construction ────────────────────────────────────
    def _build_ui(self) -> None:
        r = self.root

        # Phase label
        self.phase_lbl = tk.Label(
            r, text="WORK",
            font=("Segoe UI", 13, "bold"),
            bg=BG, fg=WORK_C,
        )
        self.phase_lbl.pack(pady=(22, 0))

        # Ring canvas
        self.canvas = tk.Canvas(
            r, width=CANVAS_SIZE, height=CANVAS_SIZE,
            bg=BG, highlightthickness=0,
        )
        self.canvas.pack(pady=4)

        self._bg_arc = self.canvas.create_arc(
            CX-R, CY-R, CX+R, CY+R,
            start=0, extent=359.9,
            style=tk.ARC, outline=DIM_C, width=W,
        )
        self._fg_arc = self.canvas.create_arc(
            CX-R, CY-R, CX+R, CY+R,
            start=90, extent=0,
            style=tk.ARC, outline=WORK_C, width=W,
        )
        self._time_txt = self.canvas.create_text(
            CX, CY - 6,
            text="25:00",
            font=("Segoe UI", 40, "bold"),
            fill=TEXT_C,
        )
        self._sub_txt = self.canvas.create_text(
            CX, CY + 36,
            text="",
            font=("Segoe UI", 10),
            fill=MID_C,
        )

        # Buttons
        btn_row = tk.Frame(r, bg=BG)
        btn_row.pack(pady=6)

        self._start_btn = self._btn(btn_row, "▶  Start", self._toggle, WORK_C)
        self._start_btn.pack(side=tk.LEFT, padx=6)

        self._btn(btn_row, "⏭  Skip",  self._skip,  MID_C).pack(side=tk.LEFT, padx=6)
        self._btn(btn_row, "↺  Reset", self._reset, MID_C).pack(side=tk.LEFT, padx=6)

        # Session dots
        dots_row = tk.Frame(r, bg=BG)
        dots_row.pack(pady=(10, 2))

        self._dots = []
        for _ in range(SESSIONS_BEFORE_LONG):
            lbl = tk.Label(
                dots_row, text="○",
                font=("Segoe UI", 15), bg=BG, fg=MID_C,
            )
            lbl.pack(side=tk.LEFT, padx=8)
            self._dots.append(lbl)

        # Stats line
        self._stats_lbl = tk.Label(
            r, text="",
            font=("Segoe UI", 10), bg=BG, fg=MID_C,
        )
        self._stats_lbl.pack(pady=(0, 22))

    def _btn(self, parent: tk.Widget, text: str,
             cmd, color: str) -> tk.Button:
        return tk.Button(
            parent, text=text, command=cmd,
            font=("Segoe UI", 10, "bold"),
            bg="#1e2d4d", fg=color,
            activebackground="#2d4070", activeforeground=color,
            relief=tk.FLAT, bd=0,
            padx=14, pady=8,
            cursor="hand2",
        )

    # ── State refresh ──────────────────────────────────────
    def _refresh(self) -> None:
        p     = PHASES[self.phase]
        color = p["color"]
        total = p["secs"]
        elapsed = total - self.remaining

        # Ring arc
        extent = -(elapsed / total * 359.9) if total else 0
        self.canvas.itemconfig(self._fg_arc, outline=color, extent=extent)

        # Time text
        self.canvas.itemconfig(self._time_txt, text=fmt(self.remaining))
        self.canvas.itemconfig(
            self._sub_txt,
            text="PAUSED" if not self.running and elapsed > 0 else "",
        )

        # Phase label
        self.phase_lbl.config(text=p["label"], fg=color)

        # Start/Pause button label & color
        self._start_btn.config(
            text="⏸  Pause" if self.running else "▶  Start",
            fg=color,
        )

        # Session dots
        done = self.session_index % SESSIONS_BEFORE_LONG
        for i, lbl in enumerate(self._dots):
            lbl.config(text="●" if i < done else "○",
                       fg=color if i < done else MID_C)

        # Stats
        self._stats_lbl.config(
            text=f"Today: {today_count(self.stats)} sessions  ·  Set #{self.session_index + 1}"
        )

    # ── Timer tick ─────────────────────────────────────────
    def _tick(self) -> None:
        if not self.running:
            return
        self.remaining -= 1
        self._refresh()
        if self.remaining <= 0:
            self._phase_done()
            return
        self._after_id = self.root.after(1000, self._tick)

    def _phase_done(self) -> None:
        self.running   = False
        self._after_id = None

        if self.phase == "work":
            self.session_index += 1
            self.stats = add_session(self.stats)
            self.phase = (
                "long_break"
                if self.session_index % SESSIONS_BEFORE_LONG == 0
                else "short_break"
            )
        else:
            self.phase = "work"

        self.remaining = PHASES[self.phase]["secs"]
        self._refresh()
        beep_async(self.phase)

    # ── Button actions ─────────────────────────────────────
    def _toggle(self) -> None:
        self.running = not self.running
        self._refresh()
        if self.running:
            self._after_id = self.root.after(1000, self._tick)
        elif self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None

    def _skip(self) -> None:
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self.running = False
        self._phase_done()

    def _reset(self) -> None:
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self.running   = False
        self.remaining = PHASES[self.phase]["secs"]
        self._refresh()


# ── Entry point ────────────────────────────────────────────
def main() -> None:
    root = tk.Tk()
    root.geometry("360x540")
    PomodoroApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
