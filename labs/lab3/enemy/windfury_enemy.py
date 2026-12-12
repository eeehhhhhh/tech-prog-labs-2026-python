
from .enemy_decorator import EnemyDecorator


class WindfuryEnemy(EnemyDecorator):
    @property
    def name(self):
        return "Неистовый " + super().name

    def roll_damage(self):
        return super().roll_damage() + super().roll_damage()

    @property
    def experience_reward(self):
        return super().experience_reward * 3 // 2

    @property
    def gold_reward(self):
        return super().gold_reward * 3 // 2
