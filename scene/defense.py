import pygame

from battle import Battle, MAX_HP, PLAYER
from . import Action
from .ui import button, player, text


class Defense:
    title = "防衛"
    back_button = pygame.Rect(28, 636, 136, 56)
    save_button = pygame.Rect(1116, 636, 136, 56)
    menu_button = pygame.Rect(520, 414, 240, 64)

    def __init__(self, battle=None):
        self.battle = battle or Battle()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.battle.hp <= 0:
                if self.menu_button.collidepoint(event.pos):
                    return Action.BACK
            elif self.back_button.collidepoint(event.pos):
                return Action.BACK
            elif self.save_button.collidepoint(event.pos):
                return Action.SAVE

    def draw(self, screen):
        screen.fill("black")
        b = self.battle
        text(screen, f"Wave {b.wave}", (640, 52), 38)
        if b.hp <= 0:
            text(screen, "遊戲結束", (640, 327), 54)
            button(screen, self.menu_button, "返回主選單")
            return
        player(screen, *PLAYER)
        text(screen, f"{b.hp}/{MAX_HP}", (PLAYER[0], PLAYER[1] - 60), 24)
        for enemy in b.enemies:
            pygame.draw.circle(screen, "white", (round(enemy.x), round(enemy.y)), 32, 4)
        for bullet in b.bullets:
            pygame.draw.circle(screen, "white", (round(bullet.x), round(bullet.y)), 4)
        button(screen, self.back_button, "回主選單", 26)
        button(screen, self.save_button, "存檔", 26)
