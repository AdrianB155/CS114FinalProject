from CSV_io import db_to_csv, csv_to_db
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from Creatures import creature
from CreatureDB import creatureDB
import csv
import requests

URL = "https://www.dnd5eapi.co/api/2014/monsters/"


def open_db_window(parent, db): #open a new window that is all the things needed to import or create a database object
    dbWindow = tk.Toplevel(parent) #create top level window
    dbWindow.title("Load/Create Database")
    dbWindow.geometry("1000x1250")

    tk.Label(dbWindow, text = "Database", font = ("Arial", 20)).pack(pady = 10)

    def on_save(): #open up file dialogue to write new csv file
        filepath = filedialog.asksaveasfilename(defaultextension = ".csv", filetypes = [("CSV files", "*.csv")], parent = dbWindow)
        if not filepath:
            return #user cancels dialogue

        if not db.all_creatures(): #in case they try to save and there is no creature object currently
            messagebox.showwarning("Empty", "There are no creatures to save.", parent = dbWindow)
            return

        try:
            db_to_csv(db, filepath)
            messagebox.showinfo("Saved", f"Saved {len(db.all_creatures())} creatures.", parent = dbWindow)
        except OSError as e:
            messagebox.showerror("Error", f"Could not write file: {e}", parent = dbWindow)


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
            table.insert("", tk.END, iid=c.name, values=(c.name, c.health, c.init_mod, c.dex_mod))

    refresh_table()

    def on_load(): #loading in a csv file
        filepath = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")], parent = dbWindow)
        if not filepath:
            return  # user cancelled dialogue
        try:
            added, skipped = csv_to_db(db, filepath)
        except FileNotFoundError:
            messagebox.showerror("Error", "That file could not be found." , parent = dbWindow) #if file can't be found
            return
        except UnicodeDecodeError:
            messagebox.showerror("Error", "That file isn't a readable CSV.", parent = dbWindow) #cannot be read as UTF-8 text
            return
        except (ValueError, csv.Error, OSError) as e:
            messagebox.showerror("Import failed", str(e), parent = dbWindow)
            return

        refresh_table()
        message = f"Imported {added} creature(s)."
        if skipped:
            message += f"\n\nSkipped {len(skipped)}:\n" + "\n".join(skipped[:10])
            if len(skipped) > 10:
                message += "\n..."
            messagebox.showwarning("Import finished with problems", message, parent = dbWindow)
        else:
            messagebox.showinfo("Import finished", message, parent = dbWindow)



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

    def read_form():

        name = name_input.get().strip() #strip things like spaces
        name_ok = bool(name)
        set_error(name_input, not name_ok)

        health = read_int(health_input) #pass the three int fields in the read_int() function
        init_mod = read_int(init_input)
        dex_mod = read_int(dex_input)

        if not name_ok or None in (health, init_mod, dex_mod): #missing or invalid entry field data
            status_label.config(text="Fix the highlighted fields.")
            return None
        return name, health, init_mod, dex_mod

    def clear_form(): #empty entry fields
        for entry in (name_input, health_input, init_input, dex_input):
            entry.delete(0, tk.END)
        name_input.focus()

    def create_creature(): #turn entry fields into a creature object
        values = read_form()
        if values is None: #invalid entry fields, mistakes are already highlighted
            return
        name = values[0]
        if not db.add_creature(creature(*values)): #check if the name already exists
            set_error(name_input, True)
            status_label.config(text=f"A creature named {name} already exists.")
            return
        clear_form() #empty entry fields on success
        status_label.config(text=f"Added {name}. ({len(db.all_creatures())} total)")
        refresh_table()

    def selected_name(): #returns what is selected or none if nothing is
        selection = table.selection()
        return selection[0] if selection else None

    def delete_selected(): #deleting a creature from the table
        name = selected_name()
        if name is None: #something has to be selected
            status_label.config(text="Select a creature in the table first.")
            return
        if messagebox.askyesno("Delete", f"Delete {name}?", parent = dbWindow): #give a prompt to the user to confirm
            db.delete_creature(name)
            refresh_table()
            status_label.config(text=f"Deleted {name}.")

    def load_selected_into_form(): #load selected creature into entry fields
        name = selected_name()
        if name is None: #something has to be selected
            status_label.config(text="Select a creature in the table first.")
            return
        c = db.database[name]
        clear_form()
        name_input.insert(0, c.name)
        health_input.insert(0, c.health)
        init_input.insert(0, c.init_mod)
        dex_input.insert(0, c.dex_mod)
        status_label.config(text=f"Editing {name}. Change fields, then press Update Selected.") #instructions to user

    def update_selected():
        old_name = selected_name()
        if old_name is None:
            status_label.config(text="Select a creature in the table first.") #something has to be selected
            return
        values = read_form()
        if values is None: #Invalid entry fields, problems are highlighted
            return
        if not db.update_creature(old_name, creature(*values)):
            set_error(name_input, True)
            status_label.config(text=f"A creature named {values[0]} already exists.") #renaming to a creature that already has that name
            return
        clear_form()
        refresh_table()
        status_label.config(text=f"Updated {values[0]}.")

    action_frame = tk.Frame(dbWindow) #edit action frame and buttons
    action_frame.place(x=10, y=750, anchor="nw")
    tk.Button(action_frame, text="Edit Selected", command=load_selected_into_form).pack(side="left", padx=5)
    tk.Button(action_frame, text="Update Selected", command=update_selected).pack(side="left", padx=5)
    tk.Button(action_frame, text="Delete Selected", command=delete_selected).pack(side="left", padx=5)


    tk.Button(manual_add_frame, text="Add", command=create_creature).grid(row=4, column=0, columnspan=2, pady=5)

    api_frame = tk.Frame(dbWindow)  #api action frame and button
    api_frame.place(x=450, y=60, anchor="nw")

    tk.Label(api_frame, text="Search D&D API:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
    api_input = tk.Entry(api_frame, width=25, font=("Arial", 12))
    api_input.grid(row=1, column=0, padx=5, pady=5)

    def search_api():
        search = api_input.get().strip().lower().replace(" ", "-") #lots of text modifying to make it acceptable
        if not search: #nothing entered
            set_error(api_input, True)
            status_label.config(text="Enter a monster name to search.")
            return

        try: #user takes too long
            response = requests.get(URL + search, timeout=10)
        except requests.exceptions.RequestException:
            status_label.config(text="Could not reach the API. Check your internet connection.")
            return

        if response.status_code == 404: #name not found
            set_error(api_input, True)
            status_label.config(text=f'"{api_input.get().strip()}" was not found.')
            return
        if not response.ok:
            status_label.config(text=f"API error ({response.status_code}). Try again later.")
            return

        try: #make creature object based on api data
            data = response.json()
            dex_mod = (data["dexterity"] - 10) // 2
            new_creature = creature(data["name"], data["hit_points"], dex_mod, dex_mod)
        except (ValueError, KeyError, TypeError): #api returns wrong data type
            status_label.config(text="The API returned data in an unexpected format.")
            return

        if not db.add_creature(new_creature): #if the creature already exists
            set_error(api_input, True)
            status_label.config(text=f"A creature named {new_creature.name} already exists.")
            return

        set_error(api_input, False)
        api_input.delete(0, tk.END)
        status_label.config(text=f"Added {new_creature.name}. ({len(db.all_creatures())} total)")
        refresh_table()

    tk.Button(api_frame, text="Search", command=search_api).grid(row=2, column=0, padx=5, pady=5)