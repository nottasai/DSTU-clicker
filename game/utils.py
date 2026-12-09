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


def draw_text(surface, text, font, color, x, y):
    """Выводит текст в указанной точке."""
    image = font.render(str(text), True, color)
    surface.blit(image, (int(x), int(y)))
    return image.get_rect(topleft=(int(x), int(y)))

def draw_center(surface, text, font, color, center):
    """Выводит текст по центру координат."""
    image = font.render(str(text), True, color)
    surface.blit(image, image.get_rect(center=center))

def draw_gradient(surface, top_color, bottom_color):
    """Рисует вертикальный градиент фона."""
    height = surface.get_height()
    width = surface.get_width()
    for y in range(height):
        ratio = y / max(1, height - 1)
        color = tuple(
            int(top_color[i] * (1 - ratio) + bottom_color[i] * ratio)
            for i in range(3)
        )
        pygame.draw.line(surface, color, (0, y), (width, y))

def draw_panel(surface, rect, color=None, border=None, radius=18):
    """Рисует карточку интерфейса."""
    if color is None:
        color = PANEL
    if border is None:
        border = BORDER
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border, rect, 1, border_radius=radius)