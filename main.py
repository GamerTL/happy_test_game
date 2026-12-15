from pathlib import Path

import pygame

from scene import Action
from scene.initial_setup import InitialSetup
from scene.main_menu import MainMenu

SIZE = (1280, 720)
FONT = Path(__file__).parent / "assets" / "menu.otf"


def run():
    screen = pygame.display.set_mode(SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(str(FONT), 43)
    transitions = {Action.START: InitialSetup, Action.BACK: MainMenu}
    scene = MainMenu(font)
    pygame.display.set_caption(scene.title)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            action = scene.handle_event(event)
            if action is Action.EXIT:
                return
            if action is not None:
                scene = transitions[action](font)
                pygame.display.set_caption(scene.title)

        scene.draw(screen)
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
