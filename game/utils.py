"""Вспомогательные функции для форматирования чисел и отрисовки."""

import pygame
from game.constants import PANEL, BORDER

def format_number(value):
    """Показывает большие числа в компактном формате."""
    value = float(value)
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f} млрд"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f} млн"
    if value >= 100_000:
        return f"{value / 1000:.1f} тыс."
    if value >= 10_000:
        return f"{value:,.0f}".replace(",", " ")
    if value >= 1000:
        return f"{value:,.1f}".replace(",", " ")
    if value == int(value):
        return str(int(value))
    return f"{value:.1f}"