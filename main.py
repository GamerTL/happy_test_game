import pygame

from core.data_manager import DataManager, SIZE
from core.save_manager import SaveManager
from scene import Action
from scene.defense import Defense
from scene.main_menu import MainMenu
from scene.slots import Slots
from scene.ui import font

STEP = 1 / 60


def run():
    rules = DataManager().rules
    saves = SaveManager(rules)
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
                scene = Defense(rules)
            elif action is Action.LOAD:
                scene = Slots(saves)
            elif action is Action.SAVE:
                scene = Slots(saves, scene.state)
            elif action is Action.RESUME:
                scene = Defense(rules, scene.state)
            elif action is Action.BACK:
                scene = MainMenu()
            pygame.display.set_caption(scene.title)
            elapsed = dt = 0.0

        if isinstance(scene, Defense):
            elapsed += dt
            while elapsed >= STEP:
                scene.update(STEP)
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
