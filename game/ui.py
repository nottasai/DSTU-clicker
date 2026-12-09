"""Элементы интерфейса: кнопки."""

import pygame
from game.utils import draw_center


class Button:
    """Простая кнопка интерфейса."""

    def __init__(self, rect, text, color=(61, 166, 245), text_color=(241, 245, 252)):
        """Создаёт кнопку с заданными координатами, текстом и цветами."""
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.text_color = text_color

    def draw(self, surface, font, mouse_pos, radius=12):
        """Отрисовывает кнопку и учитывает наведение курсора."""
        hovered = self.rect.collidepoint(mouse_pos)
        color = self.color
        if hovered:
            color = tuple(min(255, c + 20) for c in color)
        pygame.draw.rect(surface, color, self.rect, border_radius=radius)
        draw_center(surface, self.text, font, self.text_color, self.rect.center)

    def clicked(self, position):
        """Проверяет, попала ли позиция мыши внутрь кнопки."""
        return self.rect.collidepoint(position)