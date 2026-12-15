import pygame

from . import Action
from .ui import button, player


class MainMenu:
    title = "Main Menu"

    def __init__(self):
        self.buttons = [
            (pygame.Rect(490, 338 + i * 96, 300, 74), label, action)
            for i, (label, action) in enumerate([
                ("開始遊戲", Action.START), ("讀取遊戲", Action.LOAD), ("離開遊戲", Action.EXIT)
            ])
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, _, action in self.buttons:
                if rect.collidepoint(event.pos):
                    return action

    def draw(self, screen):
        screen.fill("black")
        player(screen, 544, 205)
        for x in (606, 640, 674):
            pygame.draw.circle(screen, "white", (x, 205), 4)
        pygame.draw.circle(screen, "white", (736, 205), 32, 4)
        for rect, label, _ in self.buttons:
            button(screen, rect, label, 36)
