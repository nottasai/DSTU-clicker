import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import unittest
import pygame
from game.game import StudentClicker


class TestStudentClicker(unittest.TestCase):
    def setUp(self):
        self.game = StudentClicker()
        self.game.awaiting_nickname = False
        self.game.nickname = "Тест"

    def tearDown(self):
        pygame.quit()

    def test_click_button_increases_clicks(self):
        before = self.game.player.total_clicks
        self.game.handle_click((500, 600))
        self.assertEqual(self.game.player.total_clicks, before + 1)

    def test_update_adds_income(self):
        self.game.player._income = 10.0
        self.game.player._points = 0.0
        self.game.update(1.0)
        self.assertGreater(self.game.player.points, 0)

    def test_idle_penalty(self):
        self.game.update(31.0)
        self.assertTrue(self.game.idle_penalty_active)

    def test_start_event(self):
        self.game.start_event()
        self.assertIsNotNone(self.game.active_event)


if __name__ == "__main__":
    unittest.main()