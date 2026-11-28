import random
from Creatures import creature

class TurnOrder:
    def __init__(self):
        self.entries = []   #list that stores a list of an instance of creature object and their initiative

    def _unique_name(self, base): #_ in front is a interesting naming convention, isn't added when importing using from module import *
        names = {c.name for c, _ in self.entries} #set comprehension to store unique names in case of duplicates
        name, n = base, 1
        while name in names: #if there is a duplicate add 1 to the end of it, if another name already has a 1, then make it 2, etc
            n += 1 #example: Goblin, Goblin 1, Goblin 2
            name = f"{base} {n}"
        return name

    def add(self, template, count=1):
        added = [] #list of creatures added for response message
        for _ in range(count): #handles adding the instance copies of a creature object
            name = self._unique_name(template.name) #checks if the name is unique or needs a number added to it
            copy = creature(name, template.health, template.init_mod, template.dex_mod) #instance copy
            self.entries.append([copy, None]) #initiative is left blank upon initialization
            added.append(name)
        return added

    def set_initiative(self, name, value): #manual override for initiative
        for entry in self.entries: #looks for the creature to set a initiative value to
            if entry[0].name == name:
                entry[1] = value
                return True
        return False

    def roll_initiative(self, only_unset=True, d20=lambda: random.randint(1, 20)): #make a d20 anon function
        for entry in self.entries: #goes through turn order and rolls their initiative
            if entry[1] is None or not only_unset: #checks if their index 1 which is their initiative is set to None
                entry[1] = d20() + entry[0].init_mod #only rolls for entries whose initiative is set to None

    def remove(self, name):
        before = len(self.entries) #gets list before changes
        self.entries = [e for e in self.entries if e[0].name != name] #saves every creature that isn't the one to remove
        return len(self.entries) < before #displays new length

    def ordered(self): #orders the list based on initiative, higher is better
        def key(entry): #compares tuples one at a time
            c, init = entry
            return (init is not None, init if init is not None else 0, c.dex_mod) #logic for finding the turn order
        return sorted(self.entries, key=key, reverse=True) #returns a new list which is a sorted one based on initiative