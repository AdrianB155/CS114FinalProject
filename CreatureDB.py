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
