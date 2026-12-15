import math
from pathlib import Path

import pygame

MENU = "Main Menu"
SETUP = "初始設定"
SIZE = (1280, 720)
WHITE = (255, 255, 255)
FONT = Path(__file__).parent / "assets" / "menu.otf"

START = pygame.Rect(507, 416, 266, 80)
EXIT = START.move(0, 101)
BACK = pygame.Rect(16, 16, 86, 86)


def draw_setup(screen, message, elapsed_ms):
    # A cosine eases into both ends of the three-second cycle.
    message.set_alpha(round(191.5 + 63.5 * math.cos(math.tau * elapsed_ms / 3000)))
    screen.blit(message, message.get_rect(center=screen.get_rect().center))
    pygame.draw.polygon(screen, WHITE, [
        (84, 56), (43, 56), (59, 40), (55, 36),
        (32, 59), (55, 82), (59, 78), (43, 62), (84, 62),
    ])


def run():
    screen = pygame.display.set_mode(SIZE)
    pygame.display.set_caption(MENU)
    clock = pygame.time.Clock()
    font = pygame.font.Font(str(FONT), 43)
    buttons = [
        (START, font.render("開始遊戲", True, WHITE)),
        (EXIT, font.render("結束遊戲", True, WHITE)),
    ]
    message = font.render("初始設定中...", True, WHITE)
    scene = MENU
    setup_start = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
                continue
            if scene == MENU:
                if START.collidepoint(event.pos):
                    scene = SETUP
                    setup_start = pygame.time.get_ticks()
                elif EXIT.collidepoint(event.pos):
                    return
            elif BACK.collidepoint(event.pos):
                scene = MENU
            pygame.display.set_caption(scene)

        screen.fill("black")
        if scene == MENU:
            for rect, label in buttons:
                hovered = rect.collidepoint(pygame.mouse.get_pos())
                pygame.draw.rect(screen, WHITE if hovered else "#595959", rect, 1, 11)
                screen.blit(label, label.get_rect(center=rect.center))
        else:
            draw_setup(screen, message, pygame.time.get_ticks() - setup_start)
        pygame.display.flip()
        clock.tick(60)


def main():
    pygame.display.init()
    pygame.font.init()
    try:
        run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
