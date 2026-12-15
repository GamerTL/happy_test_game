import json
from dataclasses import dataclass, fields
from math import isfinite
from pathlib import Path
from typing import Tuple

ROOT = Path(__file__).resolve().parents[1]
SIZE = (1280, 720)
PLAYER = (SIZE[0] // 5, SIZE[1] // 2)
HALF_SIZE = 32
BULLET_RADIUS = 4


@dataclass(frozen=True)
class BattleRules:
    max_hp: int
    shot_damage: int
    shot_speed: float
    shot_interval: float
    enemy_speed: float
    enemy_hp_per_wave: int
    enemy_damage_per_wave: int
    attack_interval: float
    enemies_per_wave: int
    spawn_interval: float
    wave_delay: float
    lanes: Tuple[int, ...]

    def __post_init__(self):
        for field in fields(self):
            if field.name == "lanes":
                continue
            value = getattr(self, field.name)
            allowed = (int,) if field.type is int else (int, float)
            if type(value) not in allowed or not isfinite(value) or value <= 0:
                raise ValueError(f"Invalid battle setting: {field.name}")
        if not self.lanes or any(type(y) is not int or not HALF_SIZE <= y <= SIZE[1] - HALF_SIZE
                                 for y in self.lanes):
            raise ValueError("Invalid enemy lanes")

    def enemy_count(self, wave):
        return self.enemies_per_wave * wave


class DataManager:
    def __init__(self, directory=ROOT / "data"):
        path = Path(directory) / "battle.json"
        try:
            values = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(values["lanes"], list):
                raise ValueError("lanes must be an array")
            values["lanes"] = tuple(values["lanes"])
            self.rules = BattleRules(**values)
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{path}: {exc}") from exc
