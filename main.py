"""Студент-кликер ДГТУ."""

import argparse


def non_negative_float(value):
    """Преобразует аргумент в неотрицательное число."""
    try:
        number = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("ожидается число") from error
    if number < 0:
        raise argparse.ArgumentTypeError("значение не может быть отрицательным")
    return number


def positive_float(value):
    """Преобразует аргумент в положительное число."""
    number = non_negative_float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("значение должно быть больше нуля")
    return number


def player_name(value):
    """Проверяет ник игрока."""
    name = value.strip()
    if not name:
        raise argparse.ArgumentTypeError("ник не может быть пустым")
    if len(name) > 16:
        raise argparse.ArgumentTypeError("максимальная длина ника — 16 символов")
    return name


def parse_arguments():
    """Разбирает параметры запуска игры."""
    parser = argparse.ArgumentParser(description="Студент-кликер ДГТУ")
    parser.add_argument("--player", type=str, help="ник игрока")
    return parser.parse_args()


def main():
    """Точка входа."""
    args = parse_arguments()
    print(f"Привет, {args.player}!")


if __name__ == "__main__":
    main()