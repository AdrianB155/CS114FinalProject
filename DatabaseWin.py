from CSV_io import db_to_csv, csv_to_db
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from Creatures import creature
from CreatureDB import creatureDB



def open_db_window(parent, db): #open a new window that is all the things needed to import or create a database object
    dbWindow = tk.Toplevel(parent) #create top level window
    dbWindow.title("Load/Create Database")
    dbWindow.geometry("1000x1250")

    tk.Label(dbWindow, text = "Database", font = ("Arial", 20)).pack(pady = 10)

    def on_save(): #open up the computer's file explorer to be able to save to a csv file
        filepath = filedialog.asksaveasfilename(defaultextension = ".csv", filetypes = [("CSV files", "*.csv")])
        if not filepath:
            return #user cancels dialogue

        if not db.all_creatures(): #in case they try to save and there is no creature object currently
            messagebox.showwarning("Empty", "There are no creatures to save.")
            return

        try:
            db_to_csv(db, filepath)
            messagebox.showinfo("Saved", f"Saved {len(db.all_creatures())} creatures.")
        except OSError as e:
            messagebox.showerror("Error", f"Could not write file: {e}")


    table_frame = tk.Frame(dbWindow) #table to display
    table_frame.place(x=10, y=340, relwidth=0.95, height=400)

    table = ttk.Treeview(table_frame, columns=("name", "health", "init", "dex"), show="headings")
    table.heading("name", text="Name")
    table.heading("health", text="Health")
    table.heading("init", text="Initiative Mod")
    table.heading("dex", text="Dexterity Mod")

    table.column("name", width=250, anchor="w")
    table.column("health", width=100, anchor="center")
    table.column("init", width=120, anchor="center")
    table.column("dex", width=120, anchor="center")

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)

    table.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")
    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)

    def refresh_table():
        table.delete(*table.get_children())
        for c in db.all_creatures():
            table.insert("", tk.END, values=(c.name, c.health, c.init_mod, c.dex_mod))

    refresh_table()

    def on_load(): #loading in a csv file
        filepath = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not filepath:
            return  # user cancelled
        try:
            added, skipped = csv_to_db(db, filepath)
        except FileNotFoundError:
            messagebox.showerror("Error", "That file could not be found.")
            return
        except UnicodeDecodeError:
            messagebox.showerror("Error", "That file isn't a readable CSV.")
            return
        except (ValueError, csv.Error, OSError) as e:
            messagebox.showerror("Import failed", str(e))
            return

        refresh_table()
        message = f"Imported {added} creature(s)."
        if skipped:
            message += f"\n\nSkipped {len(skipped)}:\n" + "\n".join(skipped[:10])
            if len(skipped) > 10:
                message += "\n..."
            messagebox.showwarning("Import finished with problems", message)
        else:
            messagebox.showinfo("Import finished", message)



    functionButtons = tk.Frame(dbWindow) #frame to align function buttons like close and open csv buttons
    functionButtons.place(relx = 1.0, x = -10, y = 10, anchor = "ne")
    tk.Button(functionButtons, text= "Close", command= dbWindow.destroy).pack(pady = 5)
    tk.Button(functionButtons, text="Save to CSV", command=on_save).pack(pady=5)
    tk.Button(functionButtons, text="Load CSV", command=on_load).pack(pady=5)

    manual_add_frame = tk.Frame(dbWindow) #frame to align the entry fields for manual creature creating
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

    def set_error(entry, is_error): #set the background of the entry fields based on whether the entry is valid
        entry.config(bg=error_bg if is_error else default_bg)

    def read_int(entry): #read the fields meant to be integers and check if they are valid
        try:
            value = int(entry.get())
        except ValueError:
            set_error(entry, True)
            return None
        set_error(entry, False)
        return value

    def create_creature(): #create a creature object based on the user's input fields if they are valid
        name = name_input.get().strip() #strip name so it isn't just spaces
        name_ok = bool(name)
        set_error(name_input, not name_ok)

        health = read_int(health_input) #pass the three int fields in the read_int() function
        init_mod = read_int(init_input)
        dex_mod = read_int(dex_input)

        if not name_ok or None in (health, init_mod, dex_mod): #if name is wrong or the other integer fields are not valid
            status_label.config(text="Fix the highlighted fields.")
            return

        new_creature = creature(name, health, init_mod, dex_mod) #creates the creature object based on the current entry fields
        if not db.add_creature(new_creature): #checks if the creature of the same name exists
            set_error(name_input, True)
            status_label.config(text=f"A creature named {name} already exists.")
            return

        for entry in (name_input, health_input, init_input, dex_input): #makes the entry fields empty
            entry.delete(0, tk.END)
        name_input.focus()
        status_label.config(text=f"Added {name}. ({len(db.all_creatures())} total)")
        refresh_table()


    for entry in (name_input, health_input, init_input, dex_input): # set the entry fields back to normal
        entry.bind("<Key>", lambda e: set_error(e.widget, False))

   #to add: delete creature based on the name

    tk.Button(manual_add_frame, text="Add", command=create_creature).grid(row=4, column=0, columnspan=2, pady=5)
