"""Главный класс приложения: игровой цикл, экраны, сохранение и управление."""

import json
import os
import random
import sys
from datetime import datetime
import pygame

from game.constants import *
from game.utils import *
from game.entities import *
from game.ui import Button


class _DefaultArgs:
    """Заглушка для аргументов, если игра запускается без argparse."""
    player = None
    balance = None
    click_power = None
    income = None
    speed = 1.0


def _default_args():
    """Возвращает заглушку аргументов по умолчанию."""
    return _DefaultArgs()


class StudentClicker:
    """Главное приложение: игровой цикл, экраны, сохранение и управление."""

    def __init__(self, args=None):
        """Создаёт игру и применяет настройки командной строки."""
        self.args = args if args is not None else _default_args()
        self.game_speed = self.args.speed
        self.session_started_at = datetime.now().astimezone().isoformat(timespec="seconds")
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.font_tiny = pygame.font.SysFont("arial", 14)
        self.font_small = pygame.font.SysFont("arial", 17)
        self.font = pygame.font.SysFont("arial", 20)
        self.font_medium = pygame.font.SysFont("arial", 24, bold=True)
        self.font_large = pygame.font.SysFont("arial", 34, bold=True)
        self.font_huge = pygame.font.SysFont("arial", 48, bold=True)

        self.player = Player()
        self.nickname = ""
        self.nickname_input = ""
        self.awaiting_nickname = True
        self.idle_time = 0.0
        self.idle_penalty_active = False
        self.idle_multiplier = 1.0
        self.log_path = LOG_PATH
        self.upgrades = self.create_upgrades()
        self.achievements = self.create_achievements()
        self.quests = self.create_quests()
        self.events = self.create_events()

        self.tabs = [
            ("GAME", "Главная", "Г"),
            ("UPGRADES", "Улучшения", "У"),
            ("QUESTS", "Задания", "З"),
            ("ACHIEVEMENTS", "Достижения", "Д"),
            ("EVENTS", "События", "С"),
            ("STATS", "Статистика", "И"),
        ]
        self.current_tab = "GAME"
        self.active_event = None
        self.event_multiplier = 1.0
        self.event_time = 0.0
        self.event_wait = 30.0
        self.toast_text = ""
        self.toast_time = 0.0
        self.click_scale = 0.0
        self.scroll_offset = 0
        self.save_game(load=True)
        self.player.set_starting_values(
            balance=self.args.balance,
            click_power=self.args.click_power,
            income=self.args.income,
        )
        if self.args.player:
            self.nickname = self.args.player
            self.awaiting_nickname = False