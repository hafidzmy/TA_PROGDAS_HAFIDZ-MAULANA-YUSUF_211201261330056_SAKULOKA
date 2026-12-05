"""Titik masuk aplikasi Pengelolaan Keuangan Pribadi Mahasiswa."""
import tkinter as tk
from tkinter import messagebox

from gui import AplikasiKeuangan


def main():
    root = tk.Tk()
    try:
        AplikasiKeuangan(root)
    except Exception as exc:
        messagebox.showerror("Aplikasi tidak dapat dijalankan", str(exc))
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
