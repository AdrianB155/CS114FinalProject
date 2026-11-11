class creature:
    def __init__(self, name, health, initiative_modifier, dexterity_modifier):
        self.name = name
        self.health = health
        self.init_mod = initiative_modifier
        self.dex_mod = dexterity_modifier

    def to_string(self):
        return f"{self.name} - HP: {self.health}, Init: {self.init_mod}, Dex: {self.dex_mod}"

    def __eq__(self, other):
        return isinstance(other, creature) and self.name == other.name
