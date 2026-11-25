from CSV_io import db_to_csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from Creatures import creature
from CreatureDB import creatureDB

def open_turn_window(parent, db): #open a window where you can create a turn order
    turnWindow = tk.Toplevel(parent)
    turnWindow.title("Create Turn Order")
    turnWindow.geometry("500x500")

    tk.Label(turnWindow, text = "Turn Order", font=("Arial",20)).pack(pady = 10)

    tk.Button(turnWindow, text = "Close", command= turnWindow.destroy).pack(pady=5)