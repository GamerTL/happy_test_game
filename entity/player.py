from dataclasses import dataclass


@dataclass
class Player:
    hp: float
    level: int = 1
    xp: int = 0

    def max_hp(self, rules):
        return rules.max_hp + (self.level - 1) * rules.hp_per_level

    def xp_needed(self, rules):
        return self.level * rules.xp_per_level

    def multiplier(self, rules):
        return (1 + rules.growth_rate) ** (self.level - 1)

    def gain_xp(self, amount, rules):
        self.xp += amount
        if self.xp >= self.xp_needed(rules):
            self.level += 1
            self.xp = 0
            self.hp = self.max_hp(rules)
