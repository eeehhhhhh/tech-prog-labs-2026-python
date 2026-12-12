
from .enemy_decorator import EnemyDecorator


class LegendaryEnemy(EnemyDecorator):
    @property
    def name(self):
        return "Легендарный " + super().name

    def roll_damage(self):
        return super().roll_damage() * 2

    @property
    def experience_reward(self):
        return super().experience_reward * 2

    @property
    def gold_reward(self):
        return super().gold_reward * 2
