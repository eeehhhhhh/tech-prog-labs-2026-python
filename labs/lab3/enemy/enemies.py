
from ..core.dice import Dice


class Enemy:
    def __init__(self, name, health, min_damage,
                 max_damage, experience, gold):
        self.name = name
        self.health = health
        self.max_health = health
        self.min_damage = min_damage
        self.max_damage = max_damage
        self.experience_reward = experience
        self.gold_reward = gold

    def is_alive(self):
        return self.health > 0

    def roll_damage(self):
        return Dice().roll(
            self.min_damage, self.max_damage
        )

    def receive_hit(self, damage):
        actual_damage = max(
            1, self._reduce_damage(damage)
        )
        self.health = max(0, self.health - actual_damage)
        return actual_damage

    def _reduce_damage(self, damage):
        return damage


class Goblin(Enemy):
    def __init__(self):
        super().__init__(
            "Гоблин", 50, 6, 14, 40, 30
        )


class Skeleton(Enemy):
    def __init__(self):
        super().__init__(
            "Скелет", 110, 10, 24, 90, 70
        )

    def _reduce_damage(self, damage):
        return round(damage * 0.7)


class Dragon(Enemy):
    def __init__(self):
        super().__init__(
            "Дракон", 260, 16, 22, 500, 400
        )

    def roll_damage(self):
        damage = super().roll_damage()

        if Dice().chance(0.25):
            return damage * 2

        return damage

    def _reduce_damage(self, damage):
        return round(damage * 0.75)
