"""Summary view placeholder (scaffold)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class SummaryView(ttk.LabelFrame):
    def __init__(self, master: tk.Misc, **kwargs) -> None:
        super().__init__(master, text="Summary", padding=8, **kwargs)
        ttk.Label(self, text="Not implemented yet.").pack(anchor=tk.W)
