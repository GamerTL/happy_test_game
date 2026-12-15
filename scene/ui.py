from functools import lru_cache
from pathlib import Path

import pygame


@lru_cache(None)
def font(size):
    return pygame.font.Font(str(Path(__file__).resolve().parents[1] / "assets/menu.otf"), size)


def text(screen, label, center, size=30, color="white"):
    image = font(size).render(label, True, color)
    screen.blit(image, image.get_rect(center=center))


def button(screen, rect, label, size=30):
    hover = rect.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(screen, "white" if hover else "#777777", rect, 2)
    text(screen, label, rect.center, size)


def player(screen, x, y):
    # 8 x 8 pixel sprite facing right.
    pygame.draw.rect(screen, "white", (x - 32, y - 32, 64, 64))
    pygame.draw.rect(screen, "#999999", (x - 32, y + 24, 64, 8))
    pygame.draw.rect(screen, "black", (x - 8, y - 16, 8, 16))
    pygame.draw.rect(screen, "black", (x + 16, y - 16, 8, 16))
    pygame.draw.rect(screen, "black", (x, y + 8, 16, 4))
