import pygame

from . import Action


class MainMenu:
    title = "Main Menu"

    def __init__(self, font):
        start = pygame.Rect(507, 416, 266, 80)
        self.buttons = [
            (start, font.render("開始遊戲", True, "white"), Action.START),
            (start.move(0, 101), font.render("結束遊戲", True, "white"), Action.EXIT),
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, _, action in self.buttons:
                if rect.collidepoint(event.pos):
                    return action

    def draw(self, screen):
        screen.fill("black")
        mouse = pygame.mouse.get_pos()
        for rect, label, _ in self.buttons:
            border = "white" if rect.collidepoint(mouse) else "#595959"
            pygame.draw.rect(screen, border, rect, 1, 11)
            screen.blit(label, label.get_rect(center=rect.center))
