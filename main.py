import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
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
    dbWindow.geometry("1000x1250")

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




    functionButtons = tk.Frame(dbWindow)
    functionButtons.place(relx = 1.0, x = -10, y = 10, anchor = "ne")
    tk.Button(functionButtons, text= "Close", command= dbWindow.destroy).pack(pady = 5)
    tk.Button(functionButtons, text="Save to CSV", command=on_save).pack(pady=5)

    manual_add_frame = tk.Frame(dbWindow)
    manual_add_frame.place(x=10, y=60, anchor="nw")

    tk.Label(manual_add_frame, text="Name:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
    name_input = tk.Entry(manual_add_frame, width=20, font=("Arial", 12))
    name_input.grid(row=0, column=1, pady=5)

    tk.Label(manual_add_frame, text="Health:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
    health_input = tk.Entry(manual_add_frame, width=20, font=("Arial", 12))
    health_input.grid(row=1, column=1, pady=5)

    tk.Label(manual_add_frame, text="Initiative Modifier:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
    init_input = tk.Entry(manual_add_frame, width=20, font=("Arial", 12))
    init_input.grid(row=2, column=1, pady=5)

    tk.Label(manual_add_frame, text="Dexterity Modifier:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
    dex_input = tk.Entry(manual_add_frame, width=20, font=("Arial", 12))
    dex_input.grid(row=3, column=1, pady=5)

    status_label = tk.Label(manual_add_frame, text="")
    status_label.grid(row=5, column=0, columnspan=2, pady=5)

    default_bg = name_input.cget("bg")  # remember the normal color
    error_bg = "#ffb3b3"  # light red

    def set_error(entry, is_error):
        entry.config(bg=error_bg if is_error else default_bg)

    def read_int(entry):
        """Return the entry's value as an int, or None (and highlight it) if invalid."""
        try:
            value = int(entry.get())
        except ValueError:
            set_error(entry, True)
            return None
        set_error(entry, False)
        return value

    def create_creature():
        name = name_input.get().strip()
        name_ok = bool(name)
        set_error(name_input, not name_ok)

        health = read_int(health_input)
        init_mod = read_int(init_input)
        dex_mod = read_int(dex_input)

        if not name_ok or None in (health, init_mod, dex_mod):
            status_label.config(text="Fix the highlighted fields.")
            return

        new_creature = creature(name, health, init_mod, dex_mod)
        if not currentDB.add_creature(new_creature):
            set_error(name_input, True)
            status_label.config(text=f"A creature named {name} already exists.")
            return

        for entry in (name_input, health_input, init_input, dex_input):
            entry.delete(0, tk.END)
        name_input.focus()
        status_label.config(text=f"Added {name}. ({len(currentDB.all_creatures())} total)")

    # un-highlight a box as soon as the user starts retyping in it
    for entry in (name_input, health_input, init_input, dex_input):
        entry.bind("<Key>", lambda e: set_error(e.widget, False))

    tk.Button(manual_add_frame, text="Add", command=create_creature).grid(row=4, column=0, columnspan=2, pady=5)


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