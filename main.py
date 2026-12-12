"""Студент-кликер ДГТУ."""

import argparse
from game.game import StudentClicker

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


def parse_arguments(argv=None):
    """Разбирает параметры запуска игры.

    Args:
        argv: Список аргументов. Если не передан, используется sys.argv.

    Returns:
        Пространство имён с настройками игры.
    """
    parser = argparse.ArgumentParser(
        description="Студент-кликер ДГТУ — настрой начальные параметры игры."
    )
    parser.add_argument("--player", type=player_name, help="ник игрока (до 16 символов)")
    parser.add_argument("--balance", type=non_negative_float,
                        help="начальный баланс в баллах")
    parser.add_argument("--click-power", type=positive_float,
                        help="начальная сила клика (баллов за нажатие)")
    parser.add_argument("--income", type=non_negative_float,
                        help="начальный пассивный доход (баллов в секунду)")
    parser.add_argument("--speed", type=positive_float, default=1.0,
                        help="скорость игрового времени (по умолчанию: 1.0; максимум: 5.0)")
    args = parser.parse_args(argv)
    if args.speed > 5.0:
        parser.error("--speed должен быть в диапазоне от значения больше 0 до 5.0")
    return args


def main():
    """Точка входа: читает аргументы и запускает приложение."""
    args = parse_arguments()
    game = StudentClicker(args)
    game.run()


if __name__ == "__main__":
    main()