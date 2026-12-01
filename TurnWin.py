import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from CSV_io import csv_to_db

def open_turn_window(parent, db, turn_order):
    turnWindow = tk.Toplevel(parent)
    turnWindow.title("Create Turn Order")
    turnWindow.geometry("1100x700")

    turnWindow.grid_columnconfigure(0, weight=3)
    turnWindow.grid_columnconfigure(1, weight=1)
    turnWindow.grid_rowconfigure(0, weight=1)

    #turn order table
    left = tk.Frame(turnWindow)
    left.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    header = tk.Frame(left)
    header.pack(fill="x")
    tk.Label(header, text="Turn Order", font=("Arial", 16)).pack(side="left")
    round_label = tk.Label(header, text="", font=("Arial", 12))
    round_label.pack(side="left", padx=15)

    order_table = ttk.Treeview(left, columns=("name", "init", "hp"), show="headings")
    order_table.tag_configure("current", background="#ffe08a", foreground="black")
    order_table.heading("name", text="Name")

    order_table = ttk.Treeview(left, columns=("name", "init", "hp"), show="headings")
    order_table.heading("name", text="Name")
    order_table.heading("init", text="Initiative")
    order_table.heading("hp", text="HP")
    order_table.column("name", width=250, anchor="w")
    order_table.column("init", width=100, anchor="center")
    order_table.column("hp", width=100, anchor="center")
    order_scroll = ttk.Scrollbar(left, orient="vertical", command=order_table.yview)
    order_table.configure(yscrollcommand=order_scroll.set)
    order_scroll.pack(side="right", fill="y")
    order_table.pack(side="left", fill="both", expand=True)
    order_table.tag_configure("current", background="#ffe08a", foreground="black")


    #database things to add creatures to turn order
    right = tk.Frame(turnWindow)
    right.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
    tk.Label(right, text="Database", font=("Arial", 16)).pack(anchor="w")

    db_table = ttk.Treeview(right, columns=("name",), show="headings", height=12)
    db_table.heading("name", text="Name")
    db_table.pack(fill="both", expand=True)

    count_row = tk.Frame(right)
    count_row.pack(pady=5)
    tk.Label(count_row, text="Count:").pack(side="left")
    count_input = tk.Entry(count_row, width=5)
    count_input.insert(0, "1")
    count_input.pack(side="left", padx=5)

    #initiative controls
    bottom = tk.Frame(turnWindow)
    bottom.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
    tk.Label(bottom, text="Initiative:").pack(side="left")
    init_input = tk.Entry(bottom, width=8)
    init_input.pack(side="left", padx=5)
    status_label = tk.Label(turnWindow, text="")
    status_label.grid(row=2, column=0, columnspan=2, pady=(0, 10))

    #refreshing table
    def refresh_order():
        order_table.delete(*order_table.get_children())
        for c, init in turn_order.ordered():
            is_current = (c.name == turn_order.current_name)
            label = f"▶ {c.name}" if is_current else c.name
            order_table.insert("", tk.END, iid=c.name,
                               values=(label, "" if init is None else init, c.health),
                               tags=("current",) if is_current else ())
        if turn_order.current_name:
            order_table.see(turn_order.current_name)
            round_label.config(text=f"Round {turn_order.round}")
        else:
            round_label.config(text="Combat not started")

    def refresh_db():
        db_table.delete(*db_table.get_children())
        for c in db.all_creatures():
            db_table.insert("", tk.END, iid=c.name, values=(c.name,))


    def add_selected(): #adding to turn order
        sel = db_table.selection()
        if not sel:
            status_label.config(text="Select a creature in the database list first.")
            return
        try:
            count = int(count_input.get())
            if count < 1: #if they try to add less than one creature
                raise ValueError
        except ValueError: #ensures user adds a whole number of creatures
            status_label.config(text="Count must be a whole number of at least 1.")
            return
        added = turn_order.add(db.database[sel[0]], count) #adding to turn order list
        refresh_order()
        status_label.config(text=f"Added: {', '.join(added)}")

    def remove_selected(): #removing a creature from the turn order
        sel = order_table.selection()
        if not sel:
            status_label.config(text="Select a row in the turn order first.")
            return
        turn_order.remove(sel[0])
        refresh_order()

    def set_initiative(): #manual override for initiative
        sel = order_table.selection()
        if not sel:
            status_label.config(text="Select a row in the turn order first.")
            return
        try:
            value = int(init_input.get())
        except ValueError: #can't have floating point initiatives
            status_label.config(text="Initiative must be a whole number.")
            return
        turn_order.set_initiative(sel[0], value)
        init_input.delete(0, tk.END)
        refresh_order()

    def roll_unset(): #roll not overridden initiatives
        turn_order.roll_initiative()
        refresh_order()

    def roll_all(): #roll everyone, including overridden creatures
        if messagebox.askyesno("Roll all", "This overwrites every initiative, including manual ones. Continue?", parent = turnWindow):
            turn_order.roll_initiative(only_unset=False)
            refresh_order()

    def on_load(): #loading a csv file for adding
        filepath = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")], parent = turnWindow)
        if not filepath:
            return
        try:
            added, skipped = csv_to_db(db, filepath)
        except (ValueError, csv.Error, OSError) as e:
            messagebox.showerror("Import failed", str(e), parent = turnWindow)
            return
        refresh_db()
        status_label.config(text=f"Imported {added} creature(s), skipped {len(skipped)}.")

    def start_combat(): #start turn order tracking
        if not turn_order.start_combat():
            status_label.config(text="Give at least one creature an initiative first.") #someone has to have a initative
            return
        refresh_order()
        status_label.config(text=f"Combat started. {turn_order.current_name} goes first.")

    def next_turn(): #cycle to next creature
        if turn_order.current_name is None:
            status_label.config(text="Press Start Combat first.") #combat has to be started first
            return
        turn_order.next_turn()
        refresh_order()
        status_label.config(text=f"{turn_order.current_name}'s turn.")

    def end_combat(): #end combat
        turn_order.end_combat()
        refresh_order()
        status_label.config(text="Combat ended.")


    #buttons
    #database buttons
    tk.Button(right, text="Add to Turn Order", command=add_selected).pack(fill="x", pady=3)
    tk.Button(right, text="Remove Selected", command=remove_selected).pack(fill="x", pady=3)
    tk.Button(right, text="Load CSV", command=on_load).pack(fill="x", pady=3)
    tk.Button(right, text="Close", command=turnWindow.destroy).pack(fill="x", pady=3)

    #initiative buttons
    tk.Button(bottom, text="Set Initiative", command=set_initiative).pack(side="left", padx=5)
    tk.Button(bottom, text="Roll Unset", command=roll_unset).pack(side="left", padx=5)
    tk.Button(bottom, text="Roll All", command=roll_all).pack(side="left", padx=5)

    #combat buttons
    tk.Button(header, text="End Combat", command=end_combat).pack(side="right", padx=3)
    tk.Button(header, text="Next Turn", command=next_turn).pack(side="right", padx=3)
    tk.Button(header, text="Start Combat", command=start_combat).pack(side="right", padx=3)

    refresh_db()
    refresh_order()
