import pygame

from scene import Action
from scene.defense import Defense
from scene.main_menu import MainMenu
from scene.slots import Slots
from scene.ui import font

SIZE = (1280, 720)
STEP = 1 / 60


def run():
    screen = pygame.display.set_mode(SIZE)
    clock = pygame.time.Clock()
    scene = MainMenu()
    pygame.display.set_caption(scene.title)
    elapsed = 0.0

    while True:
        dt = min(clock.tick(60) / 1000, 0.25)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            action = scene.handle_event(event)
            if action is None:
                continue
            if action is Action.EXIT:
                return
            if action is Action.START:
                scene = Defense()
            elif action is Action.LOAD:
                scene = Slots()
            elif action is Action.SAVE:
                scene = Slots(scene.battle)
            elif action is Action.RESUME:
                scene = Defense(scene.battle)
            elif action is Action.BACK:
                scene = MainMenu()
            pygame.display.set_caption(scene.title)
            elapsed = dt = 0.0

        if isinstance(scene, Defense):
            elapsed += dt
            while elapsed >= STEP:
                scene.battle.update(STEP)
                elapsed -= STEP
        scene.draw(screen)
        pygame.display.flip()


def main():
    pygame.display.init()
    pygame.font.init()
    try:
        run()
    finally:
        font.cache_clear()
        pygame.quit()


if __name__ == "__main__":
    main()
