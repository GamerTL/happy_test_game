import json
from dataclasses import dataclass, fields
from math import isfinite
from pathlib import Path
from typing import Mapping, Tuple

ROOT = Path(__file__).resolve().parents[1]
SIZE = (1280, 720)
PLAYER = (SIZE[0] // 5, SIZE[1] // 2)
HALF_SIZE = 32
BULLET_RADIUS = 4


def validate_numbers(settings):
    for field in fields(settings):
        if field.type not in (int, float):
            continue
        value = getattr(settings, field.name)
        allowed = (int,) if field.type is int else (int, float)
        if type(value) not in allowed or not isfinite(value) or value <= 0:
            raise ValueError(f"Invalid setting: {field.name}")


@dataclass(frozen=True)
class PlayerRules:
    max_hp: int
    shot_damage: float
    shot_speed: float
    shot_interval: float
    hp_per_level: int
    growth_rate: float
    xp_per_level: int

    __post_init__ = validate_numbers


@dataclass(frozen=True)
class EnemyRules:
    speed: float
    hp_per_wave: int
    damage_per_wave: float
    attack_interval: float
    xp: int

    __post_init__ = validate_numbers


@dataclass(frozen=True)
class BattleRules:
    player: PlayerRules
    enemies: Mapping[str, EnemyRules]
    enemies_per_wave: int
    spawn_interval: float
    wave_delay: float
    lanes: Tuple[int, ...]
    spawn_order: Tuple[str, ...]

    def __post_init__(self):
        validate_numbers(self)
        if not self.lanes or any(type(y) is not int or not HALF_SIZE <= y <= SIZE[1] - HALF_SIZE
                                 for y in self.lanes):
            raise ValueError("Invalid enemy lanes")
        if not self.spawn_order or any(k not in self.enemies for k in self.spawn_order):
            raise ValueError("Invalid spawn_order")

    def enemy_count(self, wave):
        return self.enemies_per_wave * wave


class DataManager:
    def __init__(self, directory=ROOT / "data"):
        def read(name):
            path = Path(directory) / name
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError(f"{path}: expected an object")
            return data

        try:
            player = PlayerRules(**read("player.json"))
            enemies = read("enemies.json")
            if set(enemies) != {"circle", "triangle"}:
                raise ValueError("Expected circle and triangle in enemies.json")
            kinds = {name: EnemyRules(**values) for name, values in enemies.items()}
            battle = read("battle.json")
            for key in ("lanes", "spawn_order"):
                if not isinstance(battle[key], list):
                    raise ValueError(f"{key} must be an array")
                battle[key] = tuple(battle[key])
            self.rules = BattleRules(player, kinds, **battle)
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{directory}: {exc}") from exc
