"""Тесты элемента интерфейса Button."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import unittest
import pygame
from game.ui import Button


class TestButton(unittest.TestCase):
    """Проверяет класс Button."""

    def setUp(self):
        pygame.init()
        self.screen = pygame.display.set_mode((100, 100))
        self.button = Button((10, 10, 80, 40), "Тест")

    def tearDown(self):
        pygame.quit()

    def test_clicked_inside(self):
        self.assertTrue(self.button.clicked((20, 20)))

    def test_clicked_outside(self):
        self.assertFalse(self.button.clicked((90, 90)))

    def test_draw_does_not_crash(self):
        font = pygame.font.SysFont("arial", 16)
        self.button.draw(self.screen, font, (20, 20))


if __name__ == "__main__":
    unittest.main()