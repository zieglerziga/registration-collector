"""Table view placeholder (scaffold)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class TableView(ttk.LabelFrame):
    _COLUMNS = ("service", "date", "subject")

    def __init__(self, master: tk.Misc, **kwargs) -> None:
        super().__init__(master, text="Registrations", padding=8, **kwargs)

        self._tree = ttk.Treeview(self, columns=self._COLUMNS, show="headings", height=12)
        for col in self._COLUMNS:
            self._tree.heading(col, text=col.replace("_", " ").title())
            self._tree.column(col, width=160 if col != "subject" else 320, stretch=True)

        scroll = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self._tree.yview)
        self._tree.configure(yscrollcommand=scroll.set)
        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
