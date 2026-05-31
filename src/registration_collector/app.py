"""Application entry: tkinter event loop."""

from __future__ import annotations

import sys
import tkinter as tk

from registration_collector.gui.main_window import MainWindow


def main() -> int:
    root = tk.Tk()
    root.title("Registration Collector")
    MainWindow(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
