"""Главный класс приложения: игровой цикл, экраны, сохранение и управление."""

import json
import os
import random
import sys
from datetime import datetime
import pygame

from game.constants import *
from game.utils import (
    format_number, draw_text, draw_center,
    draw_gradient, draw_panel
)
from game.entities import (
    Player, Upgrade, Achievement, Quest,
    GameEvent, PositiveEvent, NegativeEvent
)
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
        """Создаёт игру и применяет настройки командной строки.

        Args:
            args: Аргументы, возвращённые :func:`parse_arguments`.
        """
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

    def create_upgrades(self):
        """Создаёт список доступных улучшений."""
        return [
            Upgrade("Шпаргалка", "Подсказки на каждом шагу", 25, 1, "click", BLUE, "Ш"),
            Upgrade("Конспект друга", "Он опять всё записал", 90, 3, "click", CYAN, "К"),
            Upgrade("Кофе перед парой", "Бодрость повышает продуктивность", 50, 0.5, "income", GREEN, "КФ"),
            Upgrade("Староста группы", "Организует сбор баллов", 150, 2, "income", GREEN, "СТ"),
            Upgrade("Нейросеть GPT", "Думает над сложными вопросами", 350, 10, "click", PURPLE, "AI"),
            Upgrade("Допуск к экзамену", "Теперь можно работать спокойнее", 500, 7, "income", GREEN, "Д"),
            Upgrade("Библиотека", "Знания приносят результат", 850, 12, "income", GREEN, "Б"),
            Upgrade("Вторая пара", "Ты уже вошёл в рабочий ритм", 1200, 25, "click", BLUE, "П"),
            Upgrade("Лаборант", "Помогает закрывать лабораторные", 1800, 25, "income", GREEN, "Л"),
            Upgrade("Научный руководитель", "Направляет к новым вершинам", 3200, 45, "income", CYAN, "НР"),
            Upgrade("Автомат по физре", "Спортивные баллы тоже баллы", 5000, 80, "income", GREEN, "Ф"),
            Upgrade("Умная аудитория", "Технологии работают на тебя", 7500, 100, "click", BLUE, "А"),
            Upgrade("Стипендия", "Регулярный источник баллов", 10000, 160, "income", YELLOW, "С"),
            Upgrade("Научная конференция", "Опыт превращается в доход", 16000, 260, "income", PURPLE, "НК"),
            Upgrade("Деканат", "Важные знакомства помогают", 25000, 400, "income", YELLOW, "ДК"),
            Upgrade("Студенческий совет", "Целая команда на твоей стороне", 40000, 650, "income", CYAN, "СС"),
            Upgrade("Исследовательский центр", "Большие идеи — большие баллы", 65000, 1000, "income", PURPLE, "ИЦ"),
            Upgrade("Собственная лаборатория", "Наука работает круглосуточно", 100000, 1800, "income", GREEN, "ЛБ"),
            Upgrade("Красный диплом", "Почти легендарный статус", 180000, 3000, "click", YELLOW, "СТ"),
            Upgrade("Ректорский грант", "Поддержка на самом высоком уровне", 300000, 5000, "income", YELLOW, "ДК"),
        ]

    def create_achievements(self):
        """Создаёт список достижений и их условий."""
        conditions = [
            ("Первый блин", "Запустить игру", lambda p: True, 10, "Старт"),
            ("Разминка", "Сделать 25 кликов", lambda p: p.total_clicks >= 25, 30, "Клики"),
            ("Сотка", "Сделать 100 кликов", lambda p: p.total_clicks >= 100, 100, "Клики"),
            ("Кликер-профи", "Сделать 500 кликов", lambda p: p.total_clicks >= 500, 250, "Клики"),
            ("Марафонец", "Сделать 1 000 кликов", lambda p: p.total_clicks >= 1000, 500, "Клики"),
            ("Первая тысяча", "Заработать 1 000 баллов", lambda p: p.total_earned >= 1000, 150, "Баллы"),
            ("Богач", "Заработать 10 000 баллов", lambda p: p.total_earned >= 10000, 500, "Баллы"),
            ("Миллионер", "Заработать 1 000 000 баллов", lambda p: p.total_earned >= 1000000, 5000, "Баллы"),
            ("Первая покупка", "Купить первое улучшение", lambda p: p.total_purchases >= 1, 50, "Покупки"),
            ("Шопоголик", "Купить 10 улучшений", lambda p: p.total_purchases >= 10, 300, "Покупки"),
            ("Коллекционер", "Купить 25 улучшений", lambda p: p.total_purchases >= 25, 800, "Покупки"),
            ("Свой человек", "Достичь 5 уровня", lambda p: p.level >= 5, 200, "Уровень"),
            ("Отличник", "Достичь 10 уровня", lambda p: p.level >= 10, 500, "Уровень"),
            ("Сессия закрыта", "Достичь 20 уровня", lambda p: p.level >= 20, 1500, "Уровень"),
            ("Живучий", "Пережить первый коллоквиум", lambda p: p.completed_colloquiums >= 1, 150, "События"),
            ("Первые задания", "Выполнить 1 задание", lambda p: p.completed_quests >= 1, 100, "Задания"),
            ("Исполнительный", "Выполнить 5 заданий", lambda p: p.completed_quests >= 5, 500, "Задания"),
            ("Трудяга", "Потратить 5 000 баллов", lambda p: p.total_spent >= 5000, 250, "Покупки"),
            ("На правильном пути", "Получить доход 100 баллов/сек", lambda p: p.income >= 100, 300, "Доход"),
            ("Финансовый гений", "Получить доход 1 000 баллов/сек", lambda p: p.income >= 1000, 1500, "Доход"),
            ("Легенда ДГТУ", "Заработать 10 000 000 баллов", lambda p: p.total_earned >= 10000000, 25000, "Баллы"),
        ]
        return [Achievement(*item) for item in conditions]

    def create_quests(self):
        """Создаёт список игровых заданий."""
        data = [
            ("Знакомство", "Сделать 10 кликов", 10, "clicks", 40),
            ("Вкатиться в учёбу", "Сделать 50 кликов", 50, "clicks", 100),
            ("Не прогуливай", "Сделать 150 кликов", 150, "clicks", 250),
            ("Первая покупка", "Купить 1 улучшение", 1, "purchases", 80),
            ("Закупка к сессии", "Купить 5 улучшений", 5, "purchases", 250),
            ("Всё для учёбы", "Купить 15 улучшений", 15, "purchases", 700),
            ("Карманные деньги", "Заработать 500 баллов", 500, "earned", 120),
            ("Неплохая стипендия", "Заработать 5 000 баллов", 5000, "earned", 500),
            ("Студент года", "Заработать 50 000 баллов", 50000, "earned", 2000),
            ("Повышение", "Достичь 3 уровня", 3, "level", 150),
            ("Почётный студент", "Достичь 7 уровня", 7, "level", 600),
            ("Закрыть хвосты", "Выполнить 3 других задания", 3, "quests", 500),
        ]
        return [Quest(*item) for item in data]

    def create_events(self):
        """Создаёт набор повторяющихся временных событий."""
        return [
            PositiveEvent("Выходные", "Доход +50%, сила клика +10%", 15, 1.5, 1.10),
            PositiveEvent("День студента", "Доход x2, сила клика +25%", 12, 2.0, 1.25),
            PositiveEvent("Повышенная стипендия", "Доход x3, сила клика +15%", 10, 3.0, 1.15),
            PositiveEvent("Удачный коллоквиум", "Доход x2, сила клика +20%", 12, 2.0, 1.20),
            PositiveEvent("Хакатон", "Доход x2.5, сила клика x1.5", 14, 2.5, 1.50),
            PositiveEvent("Грант на проект", "Доход x4, сила клика +30%", 8, 4.0, 1.30),
            NegativeEvent("Коллоквиум", "Доход -35%, сила клика -20%", 12, 0.65, 0.80),
            NegativeEvent("Внезапная контрольная", "Доход и сила клика -50%", 10, 0.5, 0.50),
            NegativeEvent("Не сдал лабораторную", "Доход -60%, сила клика -30%", 12, 0.4, 0.70),
            NegativeEvent("Отключили интернет", "Доход -30%, сила клика -15%", 10, 0.7, 0.85),
            NegativeEvent("Пересдача", "Доход -25%, сила клика -10%", 15, 0.75, 0.90),
            NegativeEvent("Тяжёлая неделя", "Доход и сила клика -50%", 10, 0.5, 0.50),
        ]

    def write_log(self, message):
        """Добавляет запись о событии игры с ником игрока."""
        try:
            os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
            with open(self.log_path, "a", encoding="utf-8") as file:
                file.write("[{} сек.] {}: {}\n".format(
                    round(pygame.time.get_ticks() / 1000, 1), self.nickname or "Без ника", message))
        except OSError:
            pass

    def toast(self, message):
        """Показывает короткое уведомление в интерфейсе."""
        self.toast_text = message
        self.toast_time = 2.5

    def save_game(self, load=False):
        """Загружает сохранение или записывает текущий прогресс в JSON."""
        if load:
            if not os.path.exists(SAVE_PATH):
                return
            try:
                with open(SAVE_PATH, "r", encoding="utf-8") as file:
                    data = json.load(file)
                self.player.load_dict(data.get("player", {}))
                self.nickname = str(data.get("nickname", "")).strip()[:16]
                self.awaiting_nickname = not bool(self.nickname)
                for item, saved in zip(self.upgrades, data.get("upgrades", [])):
                    item.level = int(saved.get("level", 0))
                for item, saved in zip(self.achievements, data.get("achievements", [])):
                    item.unlocked = bool(saved.get("unlocked", False))
                for item, saved in zip(self.quests, data.get("quests", [])):
                    item.completed = bool(saved.get("completed", False))
                self.toast("Сохранение загружено")
            except (OSError, ValueError, TypeError):
                self.toast("Ошибка загрузки сохранения")
            return

        data = {
            "nickname": self.nickname,
            "session": {
                "started_at": self.session_started_at,
                "last_saved_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            },
            "player": self.player.to_dict(),
            "upgrades": [{"level": item.level} for item in self.upgrades],
            "achievements": [{"unlocked": item.unlocked} for item in self.achievements],
            "quests": [{"completed": item.completed} for item in self.quests],
        }
        try:
            os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
            with open(SAVE_PATH, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            self.toast("Прогресс успешно сохранён")
        except OSError:
            self.toast("Не удалось сохранить игру")

    def save_silent(self):
        """Сохраняет прогресс без показа уведомления."""
        data = {
            "nickname": self.nickname,
            "session": {
                "started_at": self.session_started_at,
                "last_saved_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            },
            "player": self.player.to_dict(),
            "upgrades": [{"level": item.level} for item in self.upgrades],
            "achievements": [{"unlocked": item.unlocked} for item in self.achievements],
            "quests": [{"completed": item.completed} for item in self.quests],
        }
        try:
            os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
            with open(SAVE_PATH, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except OSError:
            pass

    def start_event(self):
        """Выбирает и запускает случайное временное событие."""
        self.active_event = random.choice(self.events)
        self.event_multiplier = self.active_event.apply()
        self.event_time = self.active_event.duration
        self.event_wait = random.randint(35, 60)
        self.toast("Событие: " + self.active_event.name)
        self.write_log("Началось событие: " + self.active_event.name)

    def update(self, dt):
        """Обновляет игровое время, доход, события и прогресс."""
        if self.awaiting_nickname:
            return

        self.idle_time += dt
        if self.idle_time >= 30 and not self.idle_penalty_active:
            self.idle_penalty_active = True
            self.idle_multiplier = 0.25
            self.toast("Заснул на паре: пассивный доход -75%")
            self.write_log("Штраф «Заснул на паре» активирован (-75% пассивного дохода)")

        self.player.update(dt, self.event_multiplier * self.idle_multiplier)
        self.click_scale = max(0, self.click_scale - dt)
        self.toast_time = max(0, self.toast_time - dt)

        if self.active_event:
            self.event_time -= dt
            if self.event_time <= 0:
                finished_event = self.active_event
                if finished_event.name == "Коллоквиум":
                    self.player.completed_colloquiums += 1
                    self.toast("Коллоквиум пережит! Событие завершено")
                else:
                    self.toast("Событие завершилось")
                self.write_log("Завершилось событие: " + finished_event.name)
                self.active_event = None
                self.event_multiplier = 1.0
        else:
            self.event_wait -= dt
            if self.event_wait <= 0:
                self.start_event()

        for achievement in self.achievements:
            if achievement.check(self.player):
                self.toast("Достижение открыто: " + achievement.name)

        for quest in self.quests:
            if quest.check(self.player):
                self.toast("Задание выполнено: " + quest.name)

    def tab_rect(self, index):
        """Возвращает прямоугольник кнопки выбранной вкладки."""
        return pygame.Rect(28, 190 + index * 76, 224, 58)

    def handle_click(self, position):
        """Обрабатывает нажатия мыши в текущей вкладке."""
        for index, (key, label, icon) in enumerate(self.tabs):
            if self.tab_rect(index).collidepoint(position):
                self.current_tab = key
                self.scroll_offset = 0
                return

        if self.current_tab == "GAME":
            if pygame.Rect(425, 535, 450, 145).collidepoint(position):
                click_multiplier = self.active_event.click_multiplier if self.active_event else 1.0
                self.player.click(click_multiplier)
                self.idle_time = 0.0
                if self.idle_penalty_active:
                    self.idle_penalty_active = False
                    self.idle_multiplier = 1.0
                    self.toast("Ты проснулся! Штраф снят")
                    self.write_log("Штраф «Заснул на паре» снят после клика")
                self.click_scale = 0.14
                return
            if pygame.Rect(300, 815, 180, 48).collidepoint(position):
                self.save_game()
                return

        elif self.current_tab == "UPGRADES":
            for index, item in enumerate(self.upgrades):
                y = 205 + index * 76 - self.scroll_offset
                if pygame.Rect(1115, y + 15, 205, 45).collidepoint(position):
                    if item.buy(self.player):
                        self.toast("Куплено: " + item.name)
                    else:
                        self.toast("Недостаточно баллов")
                    return

        elif self.current_tab == "QUESTS":
            for index, item in enumerate(self.quests):
                y = 210 + index * 105 - self.scroll_offset
                if pygame.Rect(1110, y + 26, 205, 43).collidepoint(position):
                    if item.completed:
                        self.toast("Это задание уже выполнено")
                    else:
                        self.toast("Выполняй условие задания")
                    return

        elif self.current_tab == "STATS":
            if pygame.Rect(300, 815, 180, 48).collidepoint(position):
                self.save_game()
                return

    def handle_events(self):
        """Обрабатывает события Pygame и клавиатурное управление."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_silent()
                self.running = False

            elif event.type == pygame.MOUSEWHEEL:
                if not self.awaiting_nickname and self.current_tab in ("UPGRADES", "QUESTS", "ACHIEVEMENTS"):
                    self.scroll_offset = max(0, min(900, self.scroll_offset - event.y * 55))

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not self.awaiting_nickname:
                    self.handle_click(event.pos)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.save_silent()
                    self.running = False
                elif self.awaiting_nickname:
                    if event.key == pygame.K_RETURN:
                        nickname = self.nickname_input.strip()
                        if nickname:
                            self.nickname = nickname[:16]
                            self.awaiting_nickname = False
                            self.toast(f"Добро пожаловать, {self.nickname}!")
                            self.write_log("Игрок начал новую сессию")
                            self.save_silent()
                    elif event.key == pygame.K_BACKSPACE:
                        self.nickname_input = self.nickname_input[:-1]
                    elif event.unicode.isprintable() and len(self.nickname_input) < 16:
                        self.nickname_input += event.unicode
                elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self.save_game()

    def draw_header(self):
        """Отрисовывает верхнюю панель с ником, балансом и уровнем."""
        pygame.draw.rect(self.screen, SIDEBAR, (0, 0, WIDTH, 112))
        pygame.draw.line(self.screen, BORDER, (0, 111), (WIDTH, 111), 1)

        pygame.draw.circle(self.screen, BLUE, (53, 54), 25)
        draw_center(self.screen, "D", self.font_large, WHITE, (53, 53))
        draw_text(self.screen, "ДГТУ", self.font_medium, WHITE, 91, 29)
        draw_text(self.screen, "STUDENT CLICKER", self.font_tiny, MUTED, 93, 61)
        if self.nickname:
            draw_text(self.screen, f"ИГРОК: {self.nickname}", self.font_small, CYAN, 390, 82)

        balance_rect = pygame.Rect(1040, 19, 370, 74)
        draw_panel(self.screen, balance_rect, PANEL, BORDER, 14)
        draw_text(self.screen, "ТВОИ БАЛЛЫ", self.font_tiny, MUTED, 1060, 30)
        balance_image = self.font_large.render(format_number(self.player.points), True, YELLOW)
        self.screen.blit(balance_image, balance_image.get_rect(midleft=(1060, 67)))
        draw_text(self.screen, "НК", self.font_medium, YELLOW, 1370, 43)

        draw_text(self.screen, f"УРОВЕНЬ {self.player.level}", self.font_small, CYAN, 390, 25)
        exp_needed = max(1, self.player.level * 100)
        pygame.draw.rect(self.screen, (47, 59, 83), (390, 57, 360, 9), border_radius=5)
        exp_width = int(360 * min(1, self.player.experience / exp_needed))
        pygame.draw.rect(self.screen, CYAN, (390, 57, exp_width, 9), border_radius=5)
        draw_text(self.screen, f"{self.player.experience}/{exp_needed} XP",
                  self.font_tiny, MUTED, 765, 51)

    def draw_sidebar(self):
        """Отрисовывает боковую навигацию и карточку игрока."""
        pygame.draw.rect(self.screen, SIDEBAR, (0, 112, 260, HEIGHT - 112))
        pygame.draw.line(self.screen, BORDER, (259, 112), (259, HEIGHT), 1)

        draw_text(self.screen, "МЕНЮ", self.font_tiny, MUTED, 34, 145)
        mouse = pygame.mouse.get_pos()
        for index, (key, label, icon) in enumerate(self.tabs):
            rect = self.tab_rect(index)
            selected = key == self.current_tab
            hovered = rect.collidepoint(mouse)
            if selected:
                pygame.draw.rect(self.screen, (34, 67, 103), rect, border_radius=12)
                pygame.draw.rect(self.screen, BLUE, (rect.x, rect.y + 10, 4, 38), border_radius=2)
            elif hovered:
                pygame.draw.rect(self.screen, PANEL, rect, border_radius=12)

            color = WHITE if selected else MUTED
            draw_center(self.screen, icon, self.font_medium, BLUE if selected else MUTED,
                        (rect.x + 29, rect.centery))
            draw_text(self.screen, label, self.font, color, rect.x + 57, rect.y + 17)

        card = pygame.Rect(25, 700, 210, 145)
        draw_panel(self.screen, card, PANEL, BORDER, 15)
        draw_text(self.screen, self.nickname or "ТВОЙ ПРОГРЕСС", self.font_tiny, MUTED, 42, 720)
        draw_text(self.screen, f"Кликов: {format_number(self.player.total_clicks)}",
                  self.font_small, WHITE, 42, 751)
        effective_income = self.player.income * self.event_multiplier * self.idle_multiplier
        draw_text(self.screen, f"Доход: {format_number(effective_income)}/сек",
                  self.font_small, GREEN, 42, 779)
        draw_text(self.screen, f"Улучшений: {self.player.total_purchases}",
                  self.font_small, CYAN, 42, 807)

    def draw_page_title(self, title, subtitle):
        """Отрисовывает заголовок и пояснение страницы."""
        draw_text(self.screen, title, self.font_large, WHITE, 300, 145)
        draw_text(self.screen, subtitle, self.font, MUTED, 302, 190)

    def draw_stat_card(self, rect, title, value, note, accent):
        """Отрисовывает карточку с игровой характеристикой."""
        rect = pygame.Rect(rect)
        draw_panel(self.screen, rect)
        pygame.draw.circle(self.screen, accent, (rect.x + 29, rect.y + 31), 6)
        draw_text(self.screen, title.upper(), self.font_tiny, MUTED, rect.x + 47, rect.y + 21)
        draw_text(self.screen, value, self.font_large, WHITE, rect.x + 24, rect.y + 58)
        draw_text(self.screen, note, self.font_small, accent, rect.x + 24, rect.y + 103)

    def draw_game(self):
        """Отрисовывает главный экран игрового процесса."""
        self.draw_page_title("ТВОЯ СТУДЕНЧЕСКАЯ ЖИЗНЬ",
                             "Кликай, прокачивайся и закрой эту сессию красиво.")

        click_multiplier = self.active_event.click_multiplier if self.active_event else 1.0
        effective_click_power = self.player.click_power * click_multiplier
        effective_income = self.player.income * self.event_multiplier * self.idle_multiplier
        self.draw_stat_card((300, 235, 250, 135), "Сила клика",
                            format_number(effective_click_power), "Баллов за нажатие", BLUE)
        self.draw_stat_card((570, 235, 250, 135), "Пассивный доход",
                            format_number(effective_income), "Баллов каждую секунду", GREEN)
        self.draw_stat_card((840, 235, 250, 135), "Всего кликов",
                            format_number(self.player.total_clicks), "Твои старания", YELLOW)
        self.draw_stat_card((1110, 235, 250, 135), "Покупки",
                            str(self.player.total_purchases), "Куплено улучшений", PURPLE)

        main_rect = pygame.Rect(300, 400, 700, 390)
        draw_panel(self.screen, main_rect, PANEL, BORDER, 24)
        draw_text(self.screen, "ГЛАВНАЯ ЦЕЛЬ НА СЕГОДНЯ", self.font_tiny, MUTED, 340, 435)
        draw_center(self.screen, "СДАТЬ ЛАБОРАТОРНУЮ", self.font_medium, WHITE, (650, 485))

        click_rect = pygame.Rect(425, 535, 450, 145)
        if self.click_scale > 0:
            click_rect.inflate_ip(-12, -8)
        pygame.draw.rect(self.screen, GREEN, click_rect, border_radius=22)
        pygame.draw.rect(self.screen, (117, 255, 190), click_rect, 2, border_radius=22)
        draw_center(self.screen, "СДАТЬ ЛАБУ", self.font_huge, DARK, click_rect.center)
        draw_center(self.screen, f"+{format_number(effective_click_power)} баллов за клик",
                    self.font, MUTED, (650, 722))

        side_rect = pygame.Rect(1030, 400, 330, 390)
        draw_panel(self.screen, side_rect, PANEL, BORDER, 22)
        draw_text(self.screen, "ТВОЙ СТАТУС", self.font_tiny, MUTED, 1060, 435)
        rank = "Первокурсник"
        if self.player.level >= 5:
            rank = "Уверенный студент"
        if self.player.level >= 10:
            rank = "Старшекурсник"
        if self.player.level >= 20:
            rank = "Легенда ДГТУ"
        draw_text(self.screen, rank, self.font_medium, CYAN, 1060, 470)
        pygame.draw.line(self.screen, BORDER, (1060, 515), (1330, 515), 1)

        draw_text(self.screen, "АКТИВНОСТЬ", self.font_tiny, MUTED, 1060, 535)
        if self.idle_penalty_active:
            draw_text(self.screen, "Заснул на паре", self.font_medium, RED, 1060, 558)
            draw_text(self.screen, "Пассивный доход -75%", self.font_small, WHITE, 1060, 590)
        else:
            draw_text(self.screen, f"До штрафа: {max(0, 30 - self.idle_time):.0f} сек.",
                      self.font_small, GREEN, 1060, 558)

        draw_text(self.screen, "СЛУЧАЙНОЕ СОБЫТИЕ", self.font_tiny, MUTED, 1060, 625)
        if self.active_event:
            draw_text(self.screen, self.active_event.name, self.font_medium,
                      self.active_event.color, 1060, 660)
            draw_text(self.screen, self.active_event.description,
                      self.font_small, WHITE, 1060, 700)
            draw_text(self.screen, f"Осталось: {self.event_time:.0f} сек.",
                      self.font_small, MUTED, 1060, 740)
        else:
            draw_text(self.screen, "Пока всё спокойно", self.font_medium, WHITE, 1060, 660)
            draw_text(self.screen, f"Следующее через {self.event_wait:.0f} сек.",
                      self.font_small, MUTED, 1060, 700)

        save_button = Button((300, 815, 180, 48), "СОХРАНИТЬ", BLUE)
        save_button.draw(self.screen, self.font_small, pygame.mouse.get_pos())

    def draw_upgrades(self):
        """Отрисовывает список доступных улучшений."""
        self.draw_page_title("МАГАЗИН УЛУЧШЕНИЙ",
                             "Покупай полезные вещи и превращай студенческую жизнь в успех.")
        visible_top = 215
        visible_bottom = 835
        old_clip = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(285, visible_top, 1090, visible_bottom - visible_top))

        for index, item in enumerate(self.upgrades):
            y = 220 + index * 76 - self.scroll_offset
            rect = pygame.Rect(300, y, 1060, 64)
            if rect.bottom < visible_top or rect.top > visible_bottom:
                continue
            draw_panel(self.screen, rect, PANEL, BORDER, 13)
            pygame.draw.circle(self.screen, item.color, (rect.x + 30, rect.centery), 13)
            draw_center(self.screen, item.icon, self.font_small, DARK, (rect.x + 30, rect.centery))
            draw_text(self.screen, f"{item.name}  ·  ур. {item.level}",
                      self.font, WHITE, rect.x + 58, rect.y + 9)
            draw_text(self.screen, item.description, self.font_small, MUTED,
                      rect.x + 58, rect.y + 36)
            bonus = f"+{item.bonus:g} " + ("к силе клика" if item.kind == "click" else "баллов/сек")
            draw_text(self.screen, bonus, self.font_small, item.color, 790, rect.y + 22)
            affordable = self.player.points >= item.price
            button = Button((1115, y + 10, 220, 44),
                            "Купить · " + format_number(item.price),
                            GREEN if affordable else (65, 75, 96),
                            DARK if affordable else MUTED)
            button.draw(self.screen, self.font_small, pygame.mouse.get_pos(), 9)

        self.screen.set_clip(old_clip)
        draw_text(self.screen, "Прокручивай список колёсиком мыши",
                  self.font_tiny, MUTED, 305, 855)

    def draw_quests(self):
        """Отрисовывает задания и их прогресс."""
        self.draw_page_title("ЗАДАНИЯ",
                             "Выполняй цели, получай награды и доказывай, что ты не зря поступил в ДГТУ.")
        old_clip = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(285, 215, 1090, 620))
        for index, quest in enumerate(self.quests):
            y = 220 + index * 105 - self.scroll_offset
            rect = pygame.Rect(300, y, 1060, 88)
            if rect.bottom < 215 or rect.top > 835:
                continue
            draw_panel(self.screen, rect, PANEL, BORDER, 14)
            color = GREEN if quest.completed else BLUE
            pygame.draw.circle(self.screen, color, (rect.x + 30, rect.y + 30), 8)
            draw_text(self.screen, quest.name, self.font_medium, WHITE, rect.x + 55, rect.y + 12)
            draw_text(self.screen, quest.description, self.font_small, MUTED,
                      rect.x + 55, rect.y + 47)
            progress = min(quest.target, quest.get_progress(self.player))
            percent = min(1, progress / max(1, quest.target))
            pygame.draw.rect(self.screen, (49, 61, 84), (rect.x + 55, rect.y + 72, 560, 6), border_radius=3)
            pygame.draw.rect(self.screen, color, (rect.x + 55, rect.y + 72, int(560 * percent), 6), border_radius=3)
            status = "ВЫПОЛНЕНО" if quest.completed else f"{format_number(progress)} / {format_number(quest.target)}"
            draw_text(self.screen, status, self.font_small, color, 860, rect.y + 30)
            draw_text(self.screen, f"+{quest.reward} баллов", self.font, YELLOW, 1110, rect.y + 30)
        self.screen.set_clip(old_clip)
        draw_text(self.screen, "Колёсико мыши — прокрутка заданий",
                  self.font_tiny, MUTED, 305, 855)

    def draw_achievements(self):
        """Отрисовывает список достижений."""
        self.draw_page_title("ДОСТИЖЕНИЯ",
                             "Собери коллекцию наград и стань легендой своего факультета.")
        unlocked = sum(1 for item in self.achievements if item.unlocked)
        draw_text(self.screen, f"Открыто: {unlocked} / {len(self.achievements)}",
                  self.font, YELLOW, 1130, 190)

        old_clip = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(285, 215, 1090, 620))
        for index, item in enumerate(self.achievements):
            col = index % 2
            row = index // 2
            x = 300 + col * 535
            y = 220 + row * 91 - self.scroll_offset
            rect = pygame.Rect(x, y, 515, 76)
            if rect.bottom < 215 or rect.top > 835:
                continue
            color = YELLOW if item.unlocked else (77, 88, 110)
            draw_panel(self.screen, rect, PANEL if item.unlocked else (23, 31, 49), BORDER, 12)
            pygame.draw.circle(self.screen, color, (rect.x + 31, rect.centery), 13)
            draw_center(self.screen, "СТ", self.font, DARK, (rect.x + 31, rect.centery))
            title_color = WHITE if item.unlocked else MUTED
            draw_text(self.screen, item.name, self.font, title_color, rect.x + 58, rect.y + 10)
            draw_text(self.screen, item.description, self.font_tiny, MUTED, rect.x + 58, rect.y + 42)
            draw_text(self.screen, f"+{item.reward}", self.font_small,
                      GREEN if item.unlocked else MUTED, rect.right - 75, rect.y + 27)
        self.screen.set_clip(old_clip)
        draw_text(self.screen, "Колёсико мыши — прокрутка достижений",
                  self.font_tiny, MUTED, 305, 855)

    def draw_events(self):
        """Отрисовывает активное событие и полный список событий."""
        self.draw_page_title(
            "СОБЫТИЯ УНИВЕРСИТЕТА",
            "Случайные временные события запускаются по таймеру и могут повторяться."
        )
        active_rect = pygame.Rect(300, 230, 1060, 175)
        draw_panel(self.screen, active_rect, PANEL, BORDER, 20)

        if self.active_event:
            event = self.active_event
            draw_text(self.screen, "СЕЙЧАС ПРОИСХОДИТ", self.font_tiny, MUTED, 335, 255)
            draw_text(self.screen, event.name, self.font_large, event.color, 335, 290)
            draw_text(self.screen, event.description, self.font, WHITE, 335, 340)
            draw_text(self.screen, f"Осталось {self.event_time:.1f} сек.",
                      self.font_small, MUTED, 335, 375)
        else:
            draw_text(self.screen, "СЕЙЧАС ТИХО В КОРИДОРАХ",
                      self.font_large, WHITE, 335, 270)
            draw_text(self.screen,
                      f"Следующее событие примерно через {self.event_wait:.0f} сек.",
                      self.font, MUTED, 335, 325)
            draw_text(self.screen, "События выбираются случайно и могут выпадать повторно.",
                      self.font_small, MUTED, 335, 360)

        draw_text(self.screen, "ПОЛНЫЙ СПИСОК СОБЫТИЙ",
                  self.font_medium, WHITE, 300, 440)
        draw_text(self.screen,
                  "Все события появляются случайно по таймеру. Ограничений по числу повторений нет.",
                  self.font_small, MUTED, 302, 475)

        for index, event in enumerate(self.events):
            col = index % 2
            row = index // 2
            x = 300 + col * 540
            y = 520 + row * 57
            rect = pygame.Rect(x, y, 520, 47)
            draw_panel(self.screen, rect, PANEL, BORDER, 10)
            pygame.draw.circle(self.screen, event.color, (x + 22, y + 23), 6)
            draw_text(self.screen, event.name, self.font_small, WHITE, x + 42, y + 5)
            draw_text(self.screen, event.description, self.font_tiny, MUTED, x + 42, y + 26)

    def draw_stats(self):
        """Отрисовывает статистику игрока."""
        self.draw_page_title("СТАТИСТИКА ИГРОКА",
                             "Посмотри, насколько далеко ты продвинулся с первого клика.")
        cards = [
            ("Всего кликов", format_number(self.player.total_clicks), "Нажатий по кнопке", BLUE),
            ("Всего заработано", format_number(self.player.total_earned), "Баллов за всё время", YELLOW),
            ("Потрачено", format_number(self.player.total_spent), "Инвестиции в развитие", ORANGE),
            ("Покупки", str(self.player.total_purchases), "Уровни улучшений", GREEN),
            ("Уровень", str(self.player.level), "Твой академический уровень", CYAN),
            ("Выполнено заданий", str(self.player.completed_quests), "Закрытые цели", PURPLE),
            ("Сила клика", format_number(self.player.click_power), "Баллов за нажатие", BLUE),
            ("Пассивный доход", format_number(self.player.income), "Баллов в секунду", GREEN),
        ]
        for index, (name, value, note, color) in enumerate(cards):
            col = index % 2
            row = index // 2
            x = 300 + col * 540
            y = 235 + row * 145
            self.draw_stat_card((x, y, 510, 120), name, value, note, color)

        save_button = Button((300, 835, 180, 48), "СОХРАНИТЬ", BLUE)
        save_button.draw(self.screen, self.font_small, pygame.mouse.get_pos())

    def draw_nickname_screen(self):
        """Отрисовывает экран ввода ника при первом запуске."""
        draw_gradient(self.screen, BG_TOP, BG_BOTTOM)
        panel = pygame.Rect(390, 250, 660, 360)
        draw_panel(self.screen, panel, PANEL, BORDER, 24)
        draw_center(self.screen, "ДОБРО ПОЖАЛОВАТЬ В ДГТУ",
                    self.font_large, WHITE, (WIDTH // 2, 315))
        draw_center(self.screen, "Введи свой ник перед началом игры",
                    self.font, MUTED, (WIDTH // 2, 365))
        input_rect = pygame.Rect(500, 420, 440, 65)
        pygame.draw.rect(self.screen, DARK, input_rect, border_radius=12)
        pygame.draw.rect(self.screen, BLUE, input_rect, 2, border_radius=12)
        shown_name = self.nickname_input or "Твой ник..."
        shown_color = WHITE if self.nickname_input else MUTED
        draw_center(self.screen, shown_name, self.font_large, shown_color, input_rect.center)
        draw_center(self.screen, "Enter — начать игру   |   максимум 16 символов",
                    self.font_small, MUTED, (WIDTH // 2, 525))
        draw_center(self.screen, "Ник будет сохранён в прогрессе и игровых логах",
                    self.font_small, CYAN, (WIDTH // 2, 560))
        pygame.display.flip()

    def draw(self):
        """Выбирает и отрисовывает текущий экран игры."""
        if self.awaiting_nickname:
            self.draw_nickname_screen()
            return

        draw_gradient(self.screen, BG_TOP, BG_BOTTOM)
        self.draw_header()
        self.draw_sidebar()

        if self.current_tab == "GAME":
            self.draw_game()
        elif self.current_tab == "UPGRADES":
            self.draw_upgrades()
        elif self.current_tab == "QUESTS":
            self.draw_quests()
        elif self.current_tab == "ACHIEVEMENTS":
            self.draw_achievements()
        elif self.current_tab == "EVENTS":
            self.draw_events()
        elif self.current_tab == "STATS":
            self.draw_stats()

        if self.toast_time > 0:
            rect = pygame.Rect(WIDTH // 2 - 220, HEIGHT - 65, 440, 42)
            draw_panel(self.screen, rect, PANEL_LIGHT, BORDER, 10)
            draw_center(self.screen, self.toast_text, self.font_small, WHITE, rect.center)

        pygame.display.flip()

    def run(self):
        """Запускает главный цикл Pygame до закрытия окна."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            dt = min(dt, 0.1) * self.game_speed
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()