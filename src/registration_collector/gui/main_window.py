"""Main application window (scaffold)."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from registration_collector.gui import dialogs
from registration_collector.gui.views.summary_view import SummaryView
from registration_collector.gui.views.table_view import TableView


class MainWindow:
    def __init__(self, root: tk.Tk) -> None:
        self._root = root
        self._mbox_path: Path | None = None
        self._build_menu()
        self._build_layout()

    def _build_menu(self) -> None:
        menubar = tk.Menu(self._root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open mbox…", command=self._on_open_mbox)
        file_menu.add_separator()
        file_menu.add_command(label="Quit", command=self._root.quit)
        menubar.add_cascade(label="File", menu=file_menu)
        self._root.config(menu=menubar)

    def _build_layout(self) -> None:
        self._root.minsize(640, 400)

        header = ttk.Frame(self._root, padding=8)
        header.pack(fill=tk.X)
        ttk.Label(header, text="Registration Collector").pack(side=tk.LEFT)
        self._path_label = ttk.Label(header, text="No mbox selected")
        self._path_label.pack(side=tk.LEFT, padx=(12, 0))

        paned = ttk.Panedwindow(self._root, orient=tk.VERTICAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        table_frame = ttk.Frame(paned)
        summary_frame = ttk.Frame(paned)
        paned.add(table_frame, weight=3)
        paned.add(summary_frame, weight=1)

        TableView(table_frame)
        SummaryView(summary_frame)

    def _on_open_mbox(self) -> None:
        path = dialogs.ask_mbox_path(self._root)
        if path is None:
            return
        self._mbox_path = path
        self._path_label.config(text=str(path))
