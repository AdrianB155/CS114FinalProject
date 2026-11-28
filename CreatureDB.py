from Creatures import creature


class creatureDB:
    def __init__(self, name = None, health = None ,init_mod = None, dex_mod = None):
        self.database = {}
        if name != None:
            self.currentCreature = creature(name, health, init_mod, dex_mod)
            self.database[name] = self.currentCreature
        else:
            self.currentCreature = None
    def add_creature(self, creature):
        if creature.name in self.database:
            return False
        self.database[creature.name] = creature
        return True
    def all_creatures(self):
        return list(self.database.values())

    def delete_creature(self, name): #take a name and check if it is in the database, if it is delete it
        if name in self.database:
            del self.database[name]
            return True
        return False

    def update_creature(self, old_name, new_creature): #updating a existing creature object
        if old_name not in self.database: #check if this creature doesn't exist
            return False
        if new_creature.name != old_name and new_creature.name in self.database: #renaming to something that already exists
            return False
        del self.database[old_name] #delete the old
        self.database[new_creature.name] = new_creature #add the new
        return True

