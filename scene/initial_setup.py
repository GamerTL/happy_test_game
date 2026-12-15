import math

import pygame

from . import Action


class InitialSetup:
    title = "初始設定"

    def __init__(self, font):
        self.back = pygame.Rect(16, 16, 86, 86)
        self.message = font.render("初始設定中...", True, "white")
        self.started_at = pygame.time.get_ticks()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back.collidepoint(event.pos):
                return Action.BACK

    def draw(self, screen):
        screen.fill("black")
        elapsed_ms = pygame.time.get_ticks() - self.started_at
        # Fade from white to gray and back every three seconds.
        alpha = round(191.5 + 63.5 * math.cos(math.tau * elapsed_ms / 3000))
        self.message.set_alpha(alpha)
        screen.blit(self.message, self.message.get_rect(center=screen.get_rect().center))
        pygame.draw.polygon(screen, "white", [
            (84, 56), (43, 56), (59, 40), (55, 36),
            (32, 59), (55, 82), (59, 78), (43, 62), (84, 62),
        ])
