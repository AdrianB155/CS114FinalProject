import tkinter as tk
from CreatureDB import creatureDB
from DatabaseWin import open_db_window
from TurnWin import open_turn_window
from TurnList import TurnOrder

currentDB = creatureDB()
turnOrder = TurnOrder()









#main window code
menuWindow = tk.Tk()
menuWindow.geometry("600x600")

menuTitle = tk.Label(menuWindow, text = "DND Turn Order Maker", font=("Arial", 30))
menuTitle.pack(pady = 10)

loadDatabase = tk.Button(menuWindow, text="Load/Create Database",
                         command=lambda: open_db_window(menuWindow, currentDB))
createTurnOrder = tk.Button(menuWindow, text="Create Turn Order",
                            command=lambda: open_turn_window(menuWindow, currentDB, turnOrder))
loadDatabase.pack(side = "top", padx = 5, pady = 10)
createTurnOrder.pack(side = "top", padx = 5, pady = 10)


menuWindow.mainloop()