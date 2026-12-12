"""Тесты игровых сущностей."""

import unittest
from game.entities import (
    Player, Upgrade, Achievement, Quest,
    PositiveEvent, NegativeEvent, GameEvent
)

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



class TestUpgrade(unittest.TestCase):
    """Проверяет класс Upgrade."""

    def setUp(self):
        self.player = Player()
        self.upgrade = Upgrade("Тест", "Описание", 100, 5, "click", (0, 0, 0), "Т")

    def test_price_initial(self):
        self.assertEqual(self.upgrade.price, 100)

    def test_price_grows(self):
        self.player.add_points(1000)
        self.upgrade.buy(self.player)
        self.assertGreater(self.upgrade.price, 100)

    def test_buy_click_upgrade(self):
        self.player.add_points(100)
        self.assertTrue(self.upgrade.buy(self.player))
        self.assertEqual(self.player.click_power, 6.0)
        self.assertEqual(self.upgrade.level, 1)

    def test_buy_income_upgrade(self):
        upgrade = Upgrade("Доход", "Описание", 100, 2.5, "income", (0, 0, 0), "Д")
        self.player.add_points(100)
        self.assertTrue(upgrade.buy(self.player))
        self.assertEqual(self.player.income, 2.5)

    def test_buy_not_enough_points(self):
        self.assertFalse(self.upgrade.buy(self.player))
        self.assertEqual(self.upgrade.level, 0)



class TestAchievement(unittest.TestCase):
    """Проверяет класс Achievement."""

    def test_unlock(self):
        player = Player()
        ach = Achievement("Тест", "Описание", lambda p: p.total_clicks >= 1, 50)
        self.assertFalse(ach.unlocked)
        player.click()
        self.assertTrue(ach.check(player))
        self.assertTrue(ach.unlocked)
        self.assertEqual(player.points, 51)

    def test_check_twice(self):
        player = Player()
        ach = Achievement("Тест", "Описание", lambda p: True, 50)
        self.assertTrue(ach.check(player))
        self.assertFalse(ach.check(player))


class TestQuest(unittest.TestCase):
    """Проверяет класс Quest."""

    def test_progress_clicks(self):
        player = Player()
        quest = Quest("Тест", "Описание", 3, "clicks", 100)
        self.assertEqual(quest.get_progress(player), 0)
        for _ in range(3):
            player.click()
        self.assertTrue(quest.check(player))
        self.assertTrue(quest.completed)
        self.assertEqual(player.completed_quests, 1)

    def test_not_completed(self):
        player = Player()
        quest = Quest("Тест", "Описание", 10, "clicks", 100)
        player.click()
        self.assertFalse(quest.check(player))
        self.assertFalse(quest.completed)


class TestEvents(unittest.TestCase):
    """Проверяет классы событий."""

    def test_positive_event_multiplier(self):
        event = PositiveEvent("Выходные", "Описание", 10, 1.5)
        self.assertGreaterEqual(event.apply(), 1.0)

    def test_negative_event_multiplier(self):
        event = NegativeEvent("Коллоквиум", "Описание", 10, 0.65)
        self.assertLessEqual(event.apply(), 1.0)

    def test_positive_event_not_below_one(self):
        event = PositiveEvent("Странное", "Описание", 10, 0.5)
        self.assertEqual(event.apply(), 1.0)

    def test_negative_event_not_above_one(self):
        event = NegativeEvent("Странное", "Описание", 10, 1.5)
        self.assertEqual(event.apply(), 1.0)


class TestGameEventBase(unittest.TestCase):
    """Проверяет базовый класс GameEvent."""

    def test_base_event_apply(self):
        event = GameEvent("Базовое", "Описание", 10, 1.5, (0, 0, 0))
        self.assertEqual(event.apply(), 1.5)

if __name__ == "__main__":
    unittest.main()