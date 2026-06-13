"""
NayePankh Foundation - Management System
Main entry point for the application
"""

import tkinter as tk
from ui.app import NayePankhApp


def main():
    root = tk.Tk()
    app = NayePankhApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
