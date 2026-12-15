import pygame

from core.data_manager import BULLET_RADIUS, HALF_SIZE, PLAYER
from core.game_state import GameState
from . import Action
from .ui import button, player, text


class Defense:
    title = "防衛"
    back_button = pygame.Rect(28, 636, 136, 56)
    save_button = pygame.Rect(1116, 636, 136, 56)
    menu_button = pygame.Rect(520, 414, 240, 64)

    def __init__(self, rules, state=None):
        self.rules = rules
        self.state = state or GameState(hp=rules.max_hp)

    def update(self, dt):
        self.state.update(dt, self.rules)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state.hp <= 0:
                if self.menu_button.collidepoint(event.pos):
                    return Action.BACK
            elif self.back_button.collidepoint(event.pos):
                return Action.BACK
            elif self.save_button.collidepoint(event.pos):
                return Action.SAVE

    def draw(self, screen):
        screen.fill("black")
        b = self.state
        text(screen, f"Wave {b.wave}", (640, 52), 38)
        if b.hp <= 0:
            text(screen, "遊戲結束", (640, 327), 54)
            button(screen, self.menu_button, "返回主選單")
            return
        player(screen, *PLAYER)
        text(screen, f"{b.hp}/{self.rules.max_hp}", (PLAYER[0], PLAYER[1] - 60), 24)
        for enemy in b.enemies:
            pygame.draw.circle(screen, "white", (round(enemy.x), round(enemy.y)), HALF_SIZE, 4)
        for bullet in b.bullets:
            pygame.draw.circle(screen, "white", (round(bullet.x), round(bullet.y)), BULLET_RADIUS)
        button(screen, self.back_button, "回主選單", 26)
        button(screen, self.save_button, "存檔", 26)
