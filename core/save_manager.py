import json
from dataclasses import asdict, fields
from datetime import datetime
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

from core.data_manager import HALF_SIZE, ROOT
from core.game_state import GameState
from entity.combat import Bullet, Enemy
from entity.player import Player


def atomic_write(path, content):
    stream = NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            stream.write(content)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


class SaveManager:
    slots = range(1, 4)
    version = 2

    def __init__(self, rules, directory=ROOT / "saves"):
        self.rules = rules
        self.directory = Path(directory)

    def _path(self, slot):
        if type(slot) is not int or slot not in self.slots:
            raise ValueError("Invalid save slot")
        return self.directory / f"slot_{slot}.json"

    def exists(self, slot):
        return self._path(slot).exists()

    def save(self, slot, state):
        path = self._path(slot)
        self._validate(state)
        data = {"version": self.version, "time": datetime.now().isoformat(timespec="seconds"),
                "battle": asdict(state)}
        content = json.dumps(data, allow_nan=False).encode("utf-8")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            previous = path.read_bytes()
            try:
                self._decode(previous)
            except ValueError:
                pass  # Preserve the last valid backup if the current file is corrupt.
            else:
                atomic_write(path.with_suffix(".bak"), previous)
        atomic_write(path, content)

    def load(self, slot):
        return self._decode(self._path(slot).read_bytes())

    def _decode(self, content):
        try:
            data = json.loads(content.decode("utf-8"))
            if data["version"] not in (1, self.version):
                raise ValueError("Unknown save version")
            stamp = datetime.fromisoformat(data["time"])
            raw = data["battle"]
            if data["version"] == 1:
                raw["player"] = {"hp": raw.pop("hp")}
            raw["player"] = Player(**raw["player"])
            if set(raw) != {f.name for f in fields(GameState)}:
                raise ValueError("Incomplete save")
            if not isinstance(raw["enemies"], list) or not isinstance(raw["bullets"], list):
                raise ValueError("Invalid entity lists")
            raw["enemies"] = [Enemy(**item) for item in raw["enemies"]]
            raw["bullets"] = [Bullet(**item) for item in raw["bullets"]]
            state = GameState(**raw)
            self._validate(state)
        except (KeyError, TypeError, OverflowError) as exc:
            raise ValueError("Malformed save") from exc
        return stamp.strftime("%Y-%m-%d %H:%M:%S"), state

    def _validate(self, state):
        player = state.player
        rules = self.rules.player
        if not all(type(n) is int for n in (state.wave, state.spawned, player.level, player.xp)):
            raise ValueError("Invalid counters")
        if not (player.level >= 1 and 0 <= player.xp < player.xp_needed(rules)
                and 0 < player.hp <= player.max_hp(rules)):
            raise ValueError("Invalid player")
        if not (state.wave >= 1
                and len(state.enemies) <= state.spawned <= self.rules.enemy_count(state.wave)):
            raise ValueError("Invalid battle")
        numbers = [state.spawn_timer, state.shot_timer, player.hp, player.multiplier(rules)]
        for enemy in state.enemies:
            if enemy.kind not in self.rules.enemies or enemy.hp <= 0 or enemy.distance() < HALF_SIZE:
                raise ValueError("Invalid enemy")
            numbers.extend((enemy.hp, enemy.x, enemy.y, enemy.cooldown))
        for bullet in state.bullets:
            numbers.extend(vars(bullet).values())
        if not all(type(n) in (int, float) and isfinite(n) for n in numbers):
            raise ValueError("Invalid number")
