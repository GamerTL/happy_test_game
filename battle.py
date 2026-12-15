from dataclasses import dataclass, field
from math import hypot

PLAYER = (256, 360)
MAX_HP = 100
SHOT_DAMAGE = 5
SHOT_SPEED = 360
SHOT_INTERVAL = 0.5
ENEMY_SPEED = 60
ATTACK_INTERVAL = 1
SPAWN_INTERVAL = 0.85
LANES = (360, 160, 560, 260, 460, 110, 610)


@dataclass
class Enemy:
    x: float
    y: float
    hp: int
    cooldown: float = 0

    def distance(self):
        return hypot(self.x - PLAYER[0], self.y - PLAYER[1])


@dataclass
class Bullet:
    x: float
    y: float
    vx: float
    vy: float


@dataclass
class Battle:
    wave: int = 1
    hp: int = MAX_HP
    spawned: int = 0
    spawn_timer: float = 0
    shot_timer: float = 0
    enemies: list = field(default_factory=list)
    bullets: list = field(default_factory=list)

    def update(self, dt):
        if self.hp <= 0:
            return
        self.spawn_timer -= dt
        if self.spawned < 5 * self.wave and self.spawn_timer <= 0:
            y = LANES[self.spawned % len(LANES)]
            self.enemies.append(Enemy(1248, y, 5 * self.wave))
            self.spawned += 1
            self.spawn_timer += SPAWN_INTERVAL

        self.shot_timer = max(0, self.shot_timer - dt)
        if self.enemies and self.shot_timer <= 1e-9:
            target = min(self.enemies, key=Enemy.distance)
            scale = SHOT_SPEED / target.distance()
            self.bullets.append(Bullet(*PLAYER, (target.x - PLAYER[0]) * scale,
                                       (target.y - PLAYER[1]) * scale))
            self.shot_timer = SHOT_INTERVAL

        self.move_bullets(dt)
        for enemy in self.enemies:
            distance = enemy.distance()
            # Stop the circle at the edge of the player's square.
            dx, dy = enemy.x - PLAYER[0], enemy.y - PLAYER[1]
            contact = 32 + 32 * distance / max(abs(dx), abs(dy))
            step = min(ENEMY_SPEED * dt, distance - contact)
            enemy.x -= dx * step / distance
            enemy.y -= dy * step / distance
            enemy.cooldown -= dt
            if distance - step <= contact + 1e-8 and enemy.cooldown <= 1e-9:
                self.hp = max(0, self.hp - self.wave)
                enemy.cooldown = ATTACK_INTERVAL

        if not self.enemies and self.spawned == 5 * self.wave:
            self.wave += 1
            self.spawned = 0
            self.spawn_timer = 1
            self.bullets.clear()

    def move_bullets(self, dt):
        active = []
        for bullet in self.bullets:
            bullet.x += bullet.vx * dt
            bullet.y += bullet.vy * dt
            for enemy in self.enemies:
                if hypot(enemy.x - bullet.x, enemy.y - bullet.y) <= 36:
                    enemy.hp -= SHOT_DAMAGE
                    if enemy.hp <= 0:
                        self.enemies.remove(enemy)
                    break
            else:
                if 0 <= bullet.x <= 1280 and 0 <= bullet.y <= 720:
                    active.append(bullet)
        self.bullets = active
