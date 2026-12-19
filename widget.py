import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
import threading
import urllib.request
import json

from config import LEETCODE_USERNAME, GITHUB_REPO, REFRESH_MINUTES, ALWAYS_ON_TOP
from leetcode_api import fetch_stats

BG = "#10151d"
PANEL = "#18212d"
PANEL2 = "#202c3a"
TEXT = "#edf2f7"
MUTED = "#91a0b2"
GREEN = "#36c98f"
YELLOW = "#f4bd50"
RED = "#f07878"
BLUE = "#78aaff"

class Tracker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LeetCode Tracker")
        self.geometry("365x570+1250+160")
        self.minsize(340, 520)
        self.configure(bg=BG)
        self.attributes("-topmost", ALWAYS_ON_TOP)
        self.resizable(True, True)
        self.stats = None
        self.busy = False
        self._drag = (0, 0)
        self._build()
        self._make_draggable()
        self.after(700, self.refresh)
        self.after(REFRESH_MINUTES * 60 * 1000, self._scheduled_refresh)

    def _build(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=17, pady=(15, 7))
        tk.Label(top, text="LEETCODE", bg=BG, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(side="left")
        tk.Button(top, text="↻", command=self.refresh, bg=PANEL2, fg=TEXT,
                  activebackground=PANEL, relief="flat", font=("Segoe UI", 13),
                  cursor="hand2", padx=9).pack(side="right")
        tk.Label(self, text=f"@{LEETCODE_USERNAME}", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=19)

        self.total = self._metric("TOTAL SOLVED", "--", GREEN)
        self.streak = self._metric("CURRENT STREAK", "-- days", YELLOW)

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=14, pady=4)
        self.easy = self._small_metric(row, "EASY", "--", GREEN)
        self.medium = self._small_metric(row, "MEDIUM", "--", YELLOW)
        self.hard = self._small_metric(row, "HARD", "--", RED)

        info = tk.Frame(self, bg=PANEL, padx=12, pady=10)
        info.pack(fill="x", padx=14, pady=(7, 8))
        self.acceptance = tk.Label(info, text="Acceptance rate  --",
                                   bg=PANEL, fg=TEXT, font=("Segoe UI", 10, "bold"))
        self.acceptance.pack(anchor="w")
        self.rank = tk.Label(info, text="Global ranking  --",
                             bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        self.rank.pack(anchor="w", pady=(4, 0))

        cal_head = tk.Frame(self, bg=BG)
        cal_head.pack(fill="x", padx=17, pady=(5, 4))
        tk.Label(cal_head, text="SUBMISSION ACTIVITY", bg=BG, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        self.active = tk.Label(cal_head, text="-- active days", bg=BG, fg=MUTED,
                               font=("Segoe UI", 8))
        self.active.pack(side="right")

        self.calendar_frame = tk.Frame(self, bg=BG)
        self.calendar_frame.pack(fill="x", padx=17)
        self.calendar_cells = []
        for r in range(7):
            line = tk.Frame(self.calendar_frame, bg=BG)
            line.pack(anchor="w")
            for c in range(26):
                cell = tk.Label(line, text=" ", bg=PANEL2, width=2, height=1)
                cell.pack(side="left", padx=1, pady=1)
                self.calendar_cells.append(cell)

        self.status = tk.Label(self, text="Connecting to LeetCode…", bg=BG, fg=MUTED,
                               font=("Segoe UI", 8), wraplength=325, justify="left")
        self.status.pack(anchor="w", padx=17, pady=(9, 2))
        self.footer = tk.Label(self, text=f"Auto-refresh: every {REFRESH_MINUTES} minutes",
                               bg=BG, fg="#687789", font=("Segoe UI", 8))
        self.footer.pack(anchor="w", padx=17, pady=(0, 12))

    def _metric(self, parent, label, value, accent):
        box = tk.Frame(self, bg=PANEL, padx=12, pady=9)
        box.pack(fill="x", padx=14, pady=4)
        tk.Label(box, text=label, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        number = tk.Label(box, text=value, bg=PANEL, fg=accent,
                          font=("Segoe UI", 21, "bold"))
        number.pack(anchor="w")
        return number

    def _small_metric(self, parent, label, value, accent):
        box = tk.Frame(parent, bg=PANEL, padx=8, pady=8)
        box.pack(side="left", expand=True, fill="x", padx=3)
        tk.Label(box, text=label, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        number = tk.Label(box, text=value, bg=PANEL, fg=accent,
                          font=("Segoe UI", 16, "bold"))
        number.pack(anchor="w")
        return number

    def _make_draggable(self):
        for widget in self.winfo_children():
            widget.bind("<Button-1>", self._start_move)
            widget.bind("<B1-Motion>", self._move)
            for child in widget.winfo_children():
                child.bind("<Button-1>", self._start_move)
                child.bind("<B1-Motion>", self._move)

    def _start_move(self, event):
        self._drag = (event.x_root - self.winfo_x(), event.y_root - self.winfo_y())

    def _move(self, event):
        x = event.x_root - self._drag[0]
        y = event.y_root - self._drag[1]
        self.geometry(f"+{x}+{y}")

    def _scheduled_refresh(self):
        self.refresh()
        self.after(REFRESH_MINUTES * 60 * 1000, self._scheduled_refresh)

    def refresh(self):
        if self.busy:
            return
        self.busy = True
        self.status.config(text="Updating from LeetCode…", fg=MUTED)
        threading.Thread(target=self._fetch_worker, daemon=True).start()

    def _fetch_worker(self):
        try:
            stats = fetch_stats(LEETCODE_USERNAME)
            self.after(0, lambda: self._show_stats(stats))
        except Exception as exc:
            self.after(0, lambda msg=str(exc): self._show_error(msg))

    def _show_stats(self, s):
        self.busy = False
        self.stats = s
        self.total.config(text=str(s["total_solved"]))
        self.streak.config(text=f'{s["streak"]} days')
        self.easy.config(text=str(s["easy"]))
        self.medium.config(text=str(s["medium"]))
        self.hard.config(text=str(s["hard"]))
        self.acceptance.config(text=f'Acceptance rate  {s["acceptance_rate"]:.1f}%')
        rank = f'{s["ranking"]:,}' if s["ranking"] else "Unavailable"
        self.rank.config(text=f"Global ranking  {rank}")
        self.active.config(text=f'{s["active_days"]} active days')
        self._draw_calendar(s.get("calendar", {}))
        stamp = s.get("fetched_at", "")
        self.status.config(text=f"Updated {stamp}", fg=GREEN)

    def _draw_calendar(self, calendar):
        # Show the latest 182 days (26 weeks), arranged Sunday-to-Saturday.
        today = datetime.now().date()
        start = today - timedelta(days=181)
        start -= timedelta(days=(start.weekday() + 1) % 7)
        values = {}
        for key, count in calendar.items():
            try:
                values[datetime.fromtimestamp(int(key)).date()] = int(count)
            except (ValueError, TypeError, OSError):
                pass
        palette = ["#202c3a", "#174b38", "#1f7650", "#2ca56b", "#63d99b"]
        for i, cell in enumerate(self.calendar_cells):
            day = start + timedelta(days=i)
            count = values.get(day, 0)
            level = 0 if count == 0 else 1 if count <= 2 else 2 if count <= 5 else 3 if count <= 9 else 4
            cell.config(bg=palette[level], text=" ")
            cell.bind("<Enter>", lambda e, d=day, n=count: self.status.config(
                text=f"{d.strftime('%d %b %Y')}: {n} submissions", fg=TEXT))
            cell.bind("<Leave>", lambda e: self.status.config(
                text=f"Updated {self.stats.get('fetched_at','')}" if self.stats else "", fg=GREEN))

    def _show_error(self, message):
        self.busy = False
        self.status.config(text=f"Update failed: {message}", fg=RED)

if __name__ == "__main__":
    Tracker().mainloop()
