"""Тесты разбора аргументов командной строки."""

import unittest
from main import parse_arguments, non_negative_float, positive_float, player_name
import argparse


class TestArgumentValidators(unittest.TestCase):
    """Проверяет валидаторы аргументов."""

    def test_non_negative_float_ok(self):
        self.assertEqual(non_negative_float("5.5"), 5.5)
        self.assertEqual(non_negative_float("0"), 0.0)

    def test_non_negative_float_error(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            non_negative_float("-1")
        with self.assertRaises(argparse.ArgumentTypeError):
            non_negative_float("abc")

    def test_positive_float_ok(self):
        self.assertEqual(positive_float("1.0"), 1.0)

    def test_positive_float_error(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            positive_float("0")

    def test_player_name_ok(self):
        self.assertEqual(player_name("  Тест  "), "Тест")

    def test_player_name_too_long(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            player_name("ОченьДлинныйНикБольшеШестнадцати")


class TestParseArguments(unittest.TestCase):
    """Проверяет парсинг аргументов."""

    def test_default_speed(self):
        args = parse_arguments([])
        self.assertEqual(args.speed, 1.0)

    def test_player_name_passed(self):
        args = parse_arguments(["--player", "Иван"])
        self.assertEqual(args.player, "Иван")


if __name__ == "__main__":
    unittest.main()