import json
from shutil import copyfile
import tempfile
import unittest
from pathlib import Path

import pygame

from core.data_manager import DataManager
from core.game_state import GameState
from core.save_manager import SaveManager
from entity.combat import Enemy, Bullet
from entity.player import Player
from main import STEP
from scene import Action
from scene.slots import Slots


def click(rect):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center)


class GameTests(unittest.TestCase):
    def setUp(self):
        self.rules = DataManager().rules

    def test_nearest_and_rate(self):
        b = GameState(player=Player(self.rules.player.max_hp), spawned=2, spawn_timer=2,
                   enemies=[Enemy(1200, 120, 5), Enemy(1100, 360, 5)])
        for _ in range(60):
            b.update(STEP, self.rules)
        self.assertEqual(len(b.bullets), 2)
        self.assertEqual(b.bullets[0].x, 256 + 360)
        self.assertEqual(b.bullets[0].y, 360)

    def test_waves(self):
        b = GameState(player=Player(self.rules.player.max_hp))
        counts = {}
        for _ in range(60 * 300):
            b.update(STEP, self.rules)
            counts[b.wave] = max(counts.get(b.wave, 0), b.spawned)
            if b.wave == 3:
                break
        self.assertEqual(counts[1], 5)
        self.assertEqual(counts[2], 10)
        self.assertEqual(b.wave, 3)

    def test_contact(self):
        b = GameState(player=Player(self.rules.player.max_hp), wave=3, spawned=1, spawn_timer=1, enemies=[Enemy(320, 360, 15)])
        b.update(STEP, self.rules)
        self.assertEqual(b.player.hp, 97)
        b.update(STEP, self.rules)
        self.assertEqual(b.player.hp, 97)

    def test_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            saves = SaveManager(self.rules, tmp)
            empty = Slots(saves)
            self.assertIsNone(empty.handle_event(click(empty.rows[0][0])))
            for wave in range(1, 4):
                b = GameState(player=Player(self.rules.player.max_hp), wave=wave)
                for _ in range(100):
                    b.update(STEP, self.rules)
                scene = Slots(saves, b)
                event = click(scene.rows[wave - 1][0])
                self.assertEqual(scene.handle_event(event), Action.RESUME)
                load = Slots(saves)
                self.assertEqual(load.handle_event(event), Action.RESUME)
                self.assertEqual(b, load.state)
                for _ in range(120):
                    b.update(STEP, self.rules)
                    load.state.update(STEP, self.rules)
                self.assertEqual(b, load.state)
            self.assertEqual([row[2].wave for row in Slots(saves).rows], [1, 2, 3])
            overwrite = Slots(saves, GameState(player=Player(self.rules.player.max_hp)))
            self.assertIsNone(overwrite.handle_event(event))
            self.assertEqual(saves.load(3)[1].wave, 3)
            self.assertEqual(overwrite.handle_event(event), Action.RESUME)
            self.assertEqual(saves.load(3)[1].wave, 1)

    def test_custom_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "battle.json"
            source = Path(__file__).resolve().parents[1] / "data"
            copyfile(source / "player.json", path.parent / "player.json")
            kinds = json.loads((source / "enemies.json").read_bytes())
            kinds["circle"]["hp_per_wave"] = 8
            (path.parent / "enemies.json").write_text(json.dumps(kinds), encoding="utf-8")
            values = json.loads((source / "battle.json").read_bytes())
            values["lanes"] = [300]
            path.write_text(json.dumps(values), encoding="utf-8")
            rules = DataManager(tmp).rules
            state = GameState(player=Player(rules.player.max_hp), wave=2)
            state.update(STEP, rules)
            self.assertEqual(state.enemies[0].hp, 16)
            self.assertLess(state.enemies[0].y, 301)
            values["spawn_interval"] = 0
            path.write_text(json.dumps(values), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "spawn_interval"):
                DataManager(tmp)

    def test_legacy_save_and_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            saves = SaveManager(self.rules, tmp)
            path = Path(tmp) / "slot_1.json"
            old = {"version": 1, "time": "2026-01-02T03:04:05", "battle": {
                "wave": 2, "hp": 78, "spawned": 1, "spawn_timer": 0.1,
                "shot_timer": 0.3, "enemies": [], "bullets": []}}
            path.write_text(json.dumps(old), encoding="utf-8")
            stamp, state = saves.load(1)
            self.assertEqual(stamp, "2026-01-02 03:04:05")
            self.assertEqual(state.player.hp, 78)
            state.player.hp = 70
            saves.save(1, state)
            backup = path.with_suffix(".bak")
            self.assertEqual(json.loads(backup.read_bytes()), old)
            path.write_bytes(b"{")
            self.assertIsNone(Slots(saves).rows[0][2])
            saves.save(1, state)
            self.assertEqual(json.loads(backup.read_bytes()), old)
            self.assertEqual(saves.load(1)[1], state)
            with self.assertRaises(ValueError):
                saves.save(4, state)

    def test_death_stops_updates(self):
        state = GameState(Player(1), spawned=1, spawn_timer=1, enemies=[Enemy(320, 360, 5)])
        state.update(STEP, self.rules)
        self.assertEqual(state.player.hp, 0)
        timer = state.spawn_timer
        state.update(STEP, self.rules)
        self.assertEqual(state.spawn_timer, timer)

    def test_hit_rewards_and_level_up(self):
        hero = Player(30)
        enemy = Enemy(500, 360, 20)
        state = GameState(hero, enemies=[enemy])
        for kind, xp in [("circle", 10), ("triangle", 25)]:
            enemy.kind = kind
            state.bullets.append(Bullet(500, 360, 360, 0))
            state.move_bullets(STEP, self.rules)
            self.assertEqual(hero.xp, xp)
        self.assertEqual(enemy.hp, 10)
        hero.xp = 90
        state.bullets.append(Bullet(500, 360, 360, 0))
        state.move_bullets(STEP, self.rules)
        self.assertEqual(hero, Player(110, level=2, xp=0))
        self.assertEqual(hero.xp_needed(self.rules.player), 200)
        state.update(STEP, self.rules)
        self.assertAlmostEqual(state.shot_timer, 0.5 / 1.1)
        state.bullets = [Bullet(500, 360, 360, 0)]
        enemy.hp = 20
        state.move_bullets(STEP, self.rules)
        self.assertAlmostEqual(enemy.hp, 14.5)
        hero.gain_xp(185, self.rules.player)
        self.assertEqual(hero, Player(120, level=3, xp=0))

    def test_triangle_and_progress_save(self):
        state = GameState(Player(99.5, level=2, xp=45), spawned=2)
        state.update(STEP, self.rules)
        enemy = state.enemies[0]
        self.assertEqual((enemy.kind, enemy.hp), ("triangle", 3))
        self.assertLess(enemy.x, 1247)
        enemy.x, enemy.y = 320, 360
        state.update(STEP, self.rules)
        self.assertEqual(state.player.hp, 99)
        with tempfile.TemporaryDirectory() as tmp:
            saves = SaveManager(self.rules, tmp)
            saves.save(1, state)
            self.assertEqual(saves.load(1)[1], state)
