import pygame

from core.data_manager import BULLET_RADIUS, HALF_SIZE, PLAYER
from core.game_state import GameState
from entity.player import Player
from . import Action
from .ui import button, player, text


class Defense:
    title = "防衛"
    back_button = pygame.Rect(28, 636, 136, 56)
    save_button = pygame.Rect(1116, 636, 136, 56)
    menu_button = pygame.Rect(520, 414, 240, 64)

    def __init__(self, rules, state=None):
        self.rules = rules
        self.state = state or GameState(Player(rules.player.max_hp))

    def update(self, dt):
        self.state.update(dt, self.rules)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state.player.hp <= 0:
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
        if b.player.hp <= 0:
            text(screen, "遊戲結束", (640, 327), 54)
            button(screen, self.menu_button, "返回主選單")
            return
        player(screen, *PLAYER)

        for enemy in b.enemies:
            x, y = round(enemy.x), round(enemy.y)
            r = HALF_SIZE
            if enemy.kind == "triangle":
                pygame.draw.polygon(screen, "white", [(x - r, y), (x + r, y - r), (x + r, y + r)], 4)
            else:
                pygame.draw.circle(screen, "white", (x, y), r, 4)
        for bullet in b.bullets:
            pygame.draw.circle(screen, "white", (round(bullet.x), round(bullet.y)), BULLET_RADIUS)
        self.draw_stats(screen)
        button(screen, self.back_button, "回主選單", 26)
        button(screen, self.save_button, "存檔", 26)

    def draw_stats(self, screen):
        hero = self.state.player
        rules = self.rules.player
        x, y = PLAYER
        text(screen, f"{hero.hp:g}/{hero.max_hp(rules)}", (x, y - 60), 24)
        bar = pygame.Rect(x - 58, y + 51, 116, 14)
        text(screen, f"LV {hero.level}", (bar.left - 35, bar.centery), 18)
        pygame.draw.rect(screen, "black", bar)
        pygame.draw.rect(screen, "white", bar, 2)
        fill = bar.inflate(-8, -8)
        fill.width = round(fill.width * hero.xp / hero.xp_needed(rules))
        if fill.width:
            pygame.draw.rect(screen, "white", fill)
