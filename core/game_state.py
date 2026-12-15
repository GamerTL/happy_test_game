from dataclasses import dataclass, field
from math import hypot

from core.data_manager import BULLET_RADIUS, HALF_SIZE, PLAYER, SIZE
from entity.combat import Bullet, Enemy


@dataclass
class GameState:
    hp: int
    wave: int = 1
    spawned: int = 0
    spawn_timer: float = 0
    shot_timer: float = 0
    enemies: list = field(default_factory=list)
    bullets: list = field(default_factory=list)

    def update(self, dt, rules):
        if self.hp <= 0:
            return
        self.spawn_timer -= dt
        if self.spawned < rules.enemy_count(self.wave) and self.spawn_timer <= 0:
            y = rules.lanes[self.spawned % len(rules.lanes)]
            self.enemies.append(Enemy(SIZE[0] - HALF_SIZE, y, rules.enemy_hp_per_wave * self.wave))
            self.spawned += 1
            self.spawn_timer += rules.spawn_interval

        self.shot_timer = max(0, self.shot_timer - dt)
        if self.enemies and self.shot_timer <= 1e-9:
            target = min(self.enemies, key=Enemy.distance)
            scale = rules.shot_speed / target.distance()
            self.bullets.append(Bullet(*PLAYER, (target.x - PLAYER[0]) * scale,
                                       (target.y - PLAYER[1]) * scale))
            self.shot_timer = rules.shot_interval

        self.move_bullets(dt, rules)
        for enemy in self.enemies:
            distance = enemy.distance()
            # Stop the circle at the edge of the player's square.
            dx, dy = enemy.x - PLAYER[0], enemy.y - PLAYER[1]
            contact = HALF_SIZE + HALF_SIZE * distance / max(abs(dx), abs(dy))
            step = min(rules.enemy_speed * dt, distance - contact)
            enemy.x -= dx * step / distance
            enemy.y -= dy * step / distance
            enemy.cooldown -= dt
            if distance - step <= contact + 1e-8 and enemy.cooldown <= 1e-9:
                self.hp = max(0, self.hp - rules.enemy_damage_per_wave * self.wave)
                enemy.cooldown = rules.attack_interval

        if not self.enemies and self.spawned == rules.enemy_count(self.wave):
            self.wave += 1
            self.spawned = 0
            self.spawn_timer = rules.wave_delay
            self.bullets.clear()

    def move_bullets(self, dt, rules):
        active = []
        for bullet in self.bullets:
            bullet.x += bullet.vx * dt
            bullet.y += bullet.vy * dt
            for enemy in self.enemies:
                if hypot(enemy.x - bullet.x, enemy.y - bullet.y) <= HALF_SIZE + BULLET_RADIUS:
                    enemy.hp -= rules.shot_damage
                    if enemy.hp <= 0:
                        self.enemies.remove(enemy)
                    break
            else:
                if 0 <= bullet.x <= SIZE[0] and 0 <= bullet.y <= SIZE[1]:
                    active.append(bullet)
        self.bullets = active
