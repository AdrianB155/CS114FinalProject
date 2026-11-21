import unittest
from Creatures import creature
from CreatureDB import creatureDB

class TestCreatureClass(unittest.TestCase):
    def setUp(self):
        self.creature0 = creature("Goblin", 10, 1, 1)
        self.creature1 = creature("Lancelot Leonia", 50, 4, 4)
        self.creature2 = creature("Bandit", 14, 2, 2)
        self.creature3 = creature("Goblin", 10, 1, 1)
        self.creaturedb = creatureDB()


    def test_init(self):
        self.assertEqual(self.creaturedb.database, {})

    def test_add(self):
        self.assertTrue(self.creaturedb.add_creature(self.creature0))
        self.assertTrue(self.creaturedb.add_creature(self.creature1))
        self.assertTrue(self.creaturedb.add_creature(self.creature2))
        self.assertFalse(self.creaturedb.add_creature(self.creature3))

    def test_equal(self):
        self.assertTrue(self.creature0 == self.creature3)
        self.assertFalse(self.creature0 == self.creature1)

    def test_all_creatures(self):
        self.creaturedb.add_creature(self.creature0)
        self.creaturedb.add_creature(self.creature1)
        self.assertEqual(len(self.creaturedb.all_creatures()), 2)



if __name__ == '__main__':
    unittest.main()
