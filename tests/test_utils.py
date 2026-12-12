"""Тесты вспомогательных функций."""

import unittest
from game.utils import format_number

class TestFormatNumber(unittest.TestCase):
    """Проверяет форматирование чисел."""

    def test_small_number(self):
        self.assertEqual(format_number(42), "42")

    def test_float_number(self):
        self.assertEqual(format_number(3.14), "3.1")

    def test_thousands(self):
        self.assertEqual(format_number(12345), "12 345")

    def test_hundred_thousands(self):
        self.assertEqual(format_number(123456), "123.5 тыс.")

    def test_millions(self):
        self.assertEqual(format_number(2500000), "2.50 млн")

    def test_billions(self):
        self.assertEqual(format_number(1500000000), "1.50 млрд")

if __name__ == "__main__":
    unittest.main()