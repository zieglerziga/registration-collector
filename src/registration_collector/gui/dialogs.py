"""Common tkinter dialogs."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog


def ask_mbox_path(parent: tk.Misc) -> Path | None:
    path = filedialog.askopenfilename(
        parent=parent,
        title="Open mbox file",
        filetypes=[("Mbox", "*.mbox"), ("All files", "*.*")],
    )
    return Path(path) if path else None
