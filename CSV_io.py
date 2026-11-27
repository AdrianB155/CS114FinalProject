import csv
from Creatures import creature
from CreatureDB import creatureDB

FIELDS = ["name", "health", "initiative modifier", "dexterity modifier"] #constant list that holds the headers in correct order

def db_to_csv(db, filepath): #turn the current database into a csv file
    with open(filepath, "w", newline = "") as f: #with open
        writer = csv.DictWriter(f, fieldnames = FIELDS)
        writer.writeheader()
        for c in db.all_creatures():
            writer.writerow({
                "name": c.name,
                "health": c.health,
                "initiative modifier": c.init_mod,
                "dexterity modifier": c.dex_mod
            })

def csv_to_db(db, filepath):
    added = 0 #amount of creature objects that pass the check
    skipped = [] #list of creatures whose entries were wrong and could not be made into a creature object

    with open(filepath, newline="", encoding="utf-8-sig") as f: #utf-8-sig for some weird byte order mark things
        reader = csv.DictReader(f)
        if reader.fieldnames is None: #check if the headers are empty
            raise ValueError("The file is empty.") #raise a value error to indicate it has incorrect values


        reader.fieldnames = [h.strip().lower() for h in reader.fieldnames] #make a list of the files header names
        missing = [h for h in FIELDS if h not in reader.fieldnames] #check for any missing header names
        if missing: #if so raise another value error and display them to the user
            raise ValueError("Missing column(s): " + ", ".join(missing))

        for line_num, row in enumerate(reader, start=2): #numbers a row with the object but skips line 1 as that's the headers
            name = (row["name"] or "").strip()
            try:
                health = int(row["health"])
                init_mod = int(row["initiative modifier"])
                dex_mod = int(row["dexterity modifier"])
            except (ValueError, TypeError): #health, initative/dex modifiers have to be whole numbers, no floating points
                skipped.append(f"Line {line_num}: health and modifiers must be whole numbers")
                continue

            if not name:
                skipped.append(f"Line {line_num}: name is empty") #message if name doesn't exist
            elif db.add_creature(creature(name, health, init_mod, dex_mod)):
                added += 1
            else: #other mistake is the creature is a duplicate in the database, can't have duplicates
                skipped.append(f"Line {line_num}: {name} already exists")

    return added, skipped #return the amount added successfuly and the ones not