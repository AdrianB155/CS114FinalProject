import csv
from Creatures import creature
from CreatureDB import creatureDB

def db_to_csv(db, filepath): #turn the current database into a csv file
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