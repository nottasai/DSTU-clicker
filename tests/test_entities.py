"""Тесты игровых сущностей."""

import unittest
from game.entities import Player

class TestPlayer(unittest.TestCase):
    """Проверяет класс Player."""

    def setUp(self):
        self.player = Player()

    def test_initial_state(self):
        self.assertEqual(self.player.points, 0.0)
        self.assertEqual(self.player.click_power, 1.0)
        self.assertEqual(self.player.income, 0.0)
        self.assertEqual(self.player.total_clicks, 0)

    def test_add_points(self):
        self.player.add_points(100)
        self.assertEqual(self.player.points, 100)

    def test_add_negative_points_ignored(self):
        self.player.add_points(-50)
        self.assertEqual(self.player.points, 0.0)

    def test_spend_points_positive(self):
        self.player.add_points(50)
        self.assertTrue(self.player.spend_points(30))
        self.assertEqual(self.player.points, 20)

    def test_spend_points_negative(self):
        self.player.add_points(10)
        self.assertFalse(self.player.spend_points(50))
        self.assertEqual(self.player.points, 10)

    def test_click(self):
        self.player.click()
        self.assertEqual(self.player.total_clicks, 1)
        self.assertEqual(self.player.points, 1.0)

    def test_click_with_multiplier(self):
        self.player.click(2.0)
        self.assertEqual(self.player.points, 2.0)

    def test_update_income(self):
        self.player._income = 10.0
        self.player.update(2.0)
        self.assertEqual(self.player.points, 20.0)

    def test_level_up(self):
        self.player.add_points(1000)
        self.assertGreater(self.player.level, 1)

    def test_to_dict_and_load(self):
        self.player.add_points(500)
        data = self.player.to_dict()
        new_player = Player()
        new_player.load_dict(data)
        self.assertEqual(new_player.points, 500)
        self.assertEqual(new_player.click_power, self.player.click_power)

    def test_load_dict_negative_defaults(self):
        new_player = Player()
        new_player.load_dict({"points": -100, "click_power": 0, "income": -5})
        self.assertEqual(new_player.points, 0.0)
        self.assertEqual(new_player.click_power, 1.0)
        self.assertEqual(new_player.income, 0.0)

if __name__ == "__main__":
    unittest.main()