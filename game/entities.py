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

    def set_starting_values(self, balance=None, click_power=None, income=None):
        """Применяет явно заданные стартовые характеристики игрока."""
        if balance is not None:
            self._points = balance
        if click_power is not None:
            self._click_power = click_power
        if income is not None:
            self._income = income

    @property
    def points(self):
        """Возвращает текущий баланс игрока."""
        return self._points

    @property
    def click_power(self):
        """Возвращает количество баллов за обычный клик."""
        return self._click_power

    @property
    def income(self):
        """Возвращает пассивный доход в секунду."""
        return self._income

    def add_points(self, amount):
        """Начисляет баллы, учитывает заработок и добавляет опыт."""
        if amount > 0:
            self._points += amount
            self.total_earned += amount
            self.add_experience(max(1, int(amount / 10)))

    def spend_points(self, amount):
        """Списывает баллы, если на балансе достаточно средств."""
        if amount <= self._points:
            self._points -= amount
            self.total_spent += amount
            return True
        return False

    def add_experience(self, amount):
        """Добавляет опыт и повышает уровень при достижении порога."""
        self.experience += amount
        while self.experience >= self.level * 100:
            self.experience -= self.level * 100
            self.level += 1

    def click(self, multiplier=1.0):
        """Обрабатывает клик и начисляет баллы с учётом множителя."""
        self.total_clicks += 1
        self.add_points(self._click_power * multiplier)

    def update(self, delta_time, multiplier=1.0):
        """Начисляет пассивный доход за прошедшее игровое время."""
        self.add_points(self._income * multiplier * delta_time)

    def to_dict(self):
        """Преобразует состояние игрока в словарь для JSON-сохранения."""
        return {
            "points": self._points,
            "click_power": self._click_power,
            "income": self._income,
            "total_clicks": self.total_clicks,
            "total_earned": self.total_earned,
            "total_spent": self.total_spent,
            "total_purchases": self.total_purchases,
            "completed_quests": self.completed_quests,
            "completed_colloquiums": self.completed_colloquiums,
            "level": self.level,
            "experience": self.experience,
            "prestige": self.prestige,
        }

    def load_dict(self, data):
        """Восстанавливает состояние игрока из словаря сохранения."""
        self._points = max(0, float(data.get("points", 0)))
        self._click_power = max(1, float(data.get("click_power", 1)))
        self._income = max(0, float(data.get("income", 0)))
        for key in (
            "total_clicks", "total_purchases", "completed_quests",
            "completed_colloquiums", "level", "experience", "prestige"
        ):
            setattr(self, key, int(data.get(key, getattr(self, key))))
        self.total_earned = float(data.get("total_earned", 0))
        self.total_spent = float(data.get("total_spent", 0))


class Upgrade:
    """Улучшение, которое игрок может покупать за баллы."""

    def __init__(self, name, description, base_price, bonus, kind, color, icon):
        """Сохраняет параметры улучшения и устанавливает начальный уровень."""
        self.name = name
        self.description = description
        self.base_price = base_price
        self.bonus = bonus
        self.kind = kind
        self.color = color
        self.icon = icon
        self.level = 0

    @property
    def price(self):
        """Вычисляет стоимость следующего уровня улучшения."""
        return int(self.base_price * (1.38 ** self.level))

    def buy(self, player):
        """Покупает улучшение и изменяет соответствующую характеристику игрока."""
        if not player.spend_points(self.price):
            return False
        if self.kind == "click":
            player._click_power += self.bonus
        else:
            player._income += self.bonus
        self.level += 1
        player.total_purchases += 1
        return True

class Achievement:
    """Достижение с условием открытия и наградой."""

    def __init__(self, name, description, condition, reward, category="Общее"):
        """Создаёт достижение с условием, наградой и категорией."""
        self.name = name
        self.description = description
        self.condition = condition
        self.reward = reward
        self.category = category
        self.unlocked = False

    def check(self, player):
        """Проверяет условие достижения и выдаёт награду один раз."""
        if not self.unlocked and self.condition(player):
            self.unlocked = True
            player.add_points(self.reward)
            return True
        return False