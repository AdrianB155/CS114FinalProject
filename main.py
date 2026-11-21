import csv
import tkinter as tk
from tkinter import messagebox, filedialog
from Creatures import creature
from CreatureDB import creatureDB

currentDB = creatureDB()

def db_to_csv(db, filepath):
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "health", "initiative modifier", "dexterity modifier"])
        writer.writeheader()
        for c in db.all_creatures():
            writer.writerow({
                "name": c.name,
                "health": c.health,
                "initiative modifier": c.init_mod,
                "dexterity modifier": c.dex_mod
            })

def open_db_window():
    dbWindow = tk.Toplevel(menuWindow)
    dbWindow.title("Load/Create Database")
    dbWindow.geometry("500x500")

    tk.Label(dbWindow, text = "Database", font = ("Arial", 20)).pack(pady = 10)

    def on_save():
        filepath = filedialog.asksaveasfilename(defaultextension = ".csv", filetypes = [("CSV files", "*.csv")])
        if not filepath:
            return  # user cancelled the dialog
        try:
            db_to_csv(currentDB, filepath)
            messagebox.showinfo("Saved", f"Saved {len(currentDB.all_creatures())} creatures.")
        except OSError as e:
            messagebox.showerror("Error", f"Could not write file: {e}")

    tk.Button(dbWindow, text = "Save to CSV", command= on_save).pack(pady = 5)
    tk.Button(dbWindow, text= "Close", command= dbWindow.destroy).pack(pady = 5)

def open_turn_window():
    turnWindow = tk.Toplevel(menuWindow)
    turnWindow.title("Create Turn Order")
    turnWindow.geometry("500x500")

    tk.Label(turnWindow, text = "Turn Order", font=("Arial",20)).pack(pady = 10)

    tk.Button(turnWindow, text = "Close", command= turnWindow.destroy).pack(pady=5)

#main code
menuWindow = tk.Tk()
menuWindow.geometry("600x600")

menuTitle = tk.Label(menuWindow, text = "DND Turn Order Maker", font=("Arial", 30))
menuTitle.pack(pady = 10)

loadDatabase = tk.Button(menuWindow, text = "Load/Create Database", command = open_db_window)
createTurnOrder = tk.Button(menuWindow, text = "Create Turn Order", command = open_turn_window)
loadDatabase.pack(side = "top", padx = 5, pady = 10)
createTurnOrder.pack(side = "top", padx = 5, pady = 10)


menuWindow.mainloop()