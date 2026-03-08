"""
Kanaks X Bot - Entry Point
GUI uygulamasını başlatır.
"""
from gui_app import BotGUI
import tkinter as tk


def main():
    root = tk.Tk()
    app = BotGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
