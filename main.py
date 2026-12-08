"""Студент-кликер ДГТУ."""

import argparse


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