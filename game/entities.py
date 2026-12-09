"""Игровые сущности: игрок, улучшения, достижения, задания и события."""

class Player:
    """Состояние игрока: баллы, сила клика, доход и статистика."""

    def __init__(self):
        """Инициализирует баланс, характеристики и статистику нового игрока."""
        self._points = 0.0
        self._click_power = 1.0
        self._income = 0.0
        self.total_clicks = 0
        self.total_earned = 0.0
        self.total_spent = 0.0
        self.total_purchases = 0
        self.completed_quests = 0
        self.completed_colloquiums = 0
        self.level = 1
        self.experience = 0
        self.prestige = 0