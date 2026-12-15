from dataclasses import dataclass
from math import hypot

from core.data_manager import PLAYER


@dataclass
class Enemy:
    x: float
    y: float
    hp: float
    cooldown: float = 0
    kind: str = "circle"

    def distance(self):
        return hypot(self.x - PLAYER[0], self.y - PLAYER[1])


@dataclass
class Bullet:
    x: float
    y: float
    vx: float
    vy: float
