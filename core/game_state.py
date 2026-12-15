from dataclasses import dataclass, field
from math import hypot

from core.data_manager import BULLET_RADIUS, HALF_SIZE, PLAYER, SIZE
from entity.combat import Bullet, Enemy
from entity.player import Player


@dataclass
class GameState:
    player: Player
    wave: int = 1
    spawned: int = 0
    spawn_timer: float = 0
    shot_timer: float = 0
    enemies: list = field(default_factory=list)
    bullets: list = field(default_factory=list)

    def update(self, dt, rules):
        if self.player.hp <= 0:
            return
        self.spawn_timer -= dt
        if self.spawned < rules.enemy_count(self.wave) and self.spawn_timer <= 0:
            y = rules.lanes[self.spawned % len(rules.lanes)]
            kind = rules.spawn_order[self.spawned % len(rules.spawn_order)]
            hp = rules.enemies[kind].hp_per_wave * self.wave
            self.enemies.append(Enemy(SIZE[0] - HALF_SIZE, y, hp, kind=kind))
            self.spawned += 1
            self.spawn_timer += rules.spawn_interval

        if self.shot_timer > 0:
            self.shot_timer -= dt
        if not self.enemies:
            self.shot_timer = max(0, self.shot_timer)
        if self.enemies and self.shot_timer <= 1e-9:
            target = min(self.enemies, key=Enemy.distance)
            scale = rules.player.shot_speed / target.distance()
            vx = (target.x - PLAYER[0]) * scale
            vy = (target.y - PLAYER[1]) * scale
            interval = rules.player.shot_interval / self.player.multiplier(rules.player)
            while self.shot_timer <= 1e-9:
                self.bullets.append(Bullet(*PLAYER, vx, vy))
                self.shot_timer += interval

        self.move_bullets(dt, rules)
        for enemy in self.enemies:
            stats = rules.enemies[enemy.kind]
            distance = enemy.distance()
            # Stop the circle at the edge of the player's square.
            dx, dy = enemy.x - PLAYER[0], enemy.y - PLAYER[1]
            contact = HALF_SIZE + HALF_SIZE * distance / max(abs(dx), abs(dy))
            step = min(stats.speed * dt, distance - contact)
            enemy.x -= dx * step / distance
            enemy.y -= dy * step / distance
            enemy.cooldown -= dt
            if distance - step <= contact + 1e-8 and enemy.cooldown <= 1e-9:
                self.player.hp = max(0, self.player.hp - stats.damage_per_wave * self.wave)
                enemy.cooldown = stats.attack_interval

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
                    enemy.hp -= rules.player.shot_damage * self.player.multiplier(rules.player)
                    self.player.gain_xp(rules.enemies[enemy.kind].xp, rules.player)
                    if enemy.hp <= 0:
                        self.enemies.remove(enemy)
                    break
            else:
                if 0 <= bullet.x <= SIZE[0] and 0 <= bullet.y <= SIZE[1]:
                    active.append(bullet)
        self.bullets = active
