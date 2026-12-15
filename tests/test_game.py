import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pygame

import storage
from battle import Battle, Enemy
from main import STEP
from scene import Action
from scene.slots import Slots


def click(rect):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center)


class GameTests(unittest.TestCase):
    def test_nearest_and_rate(self):
        b = Battle(spawned=2, spawn_timer=2,
                   enemies=[Enemy(1200, 120, 5), Enemy(1100, 360, 5)])
        for _ in range(60):
            b.update(STEP)
        self.assertEqual(len(b.bullets), 2)
        self.assertEqual(b.bullets[0].x, 256 + 360)
        self.assertEqual(b.bullets[0].y, 360)

    def test_waves_and_death(self):
        b = Battle()
        counts = {}
        for _ in range(60 * 300):
            b.update(STEP)
            counts[b.wave] = max(counts.get(b.wave, 0), b.spawned)
            if not b.hp:
                break
        self.assertEqual(counts[1], 5)
        self.assertEqual(counts[2], 10)
        self.assertEqual(b.hp, 0)

    def test_contact(self):
        b = Battle(wave=3, spawned=1, spawn_timer=1, enemies=[Enemy(320, 360, 15)])
        b.update(STEP)
        self.assertEqual(b.hp, 97)
        b.update(STEP)
        self.assertEqual(b.hp, 97)

    def test_slots(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(storage, "SAVES", Path(tmp)):
            empty = Slots()
            self.assertIsNone(empty.handle_event(click(empty.rows[0][0])))
            for wave in range(1, 4):
                b = Battle(wave=wave)
                for _ in range(100):
                    b.update(STEP)
                scene = Slots(b)
                event = click(scene.rows[wave - 1][0])
                self.assertEqual(scene.handle_event(event), Action.RESUME)
                load = Slots()
                self.assertEqual(load.handle_event(event), Action.RESUME)
                self.assertEqual(b, load.battle)
                for _ in range(120):
                    b.update(STEP)
                    load.battle.update(STEP)
                self.assertEqual(b, load.battle)
            self.assertEqual([row[2].wave for row in Slots().rows], [1, 2, 3])
            overwrite = Slots(Battle())
            self.assertIsNone(overwrite.handle_event(event))
            self.assertEqual(storage.load(3)[1].wave, 3)
            self.assertEqual(overwrite.handle_event(event), Action.RESUME)
            self.assertEqual(storage.load(3)[1].wave, 1)
