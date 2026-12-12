
from .enemy_decorator import EnemyDecorator


class ArmoredEnemy(EnemyDecorator):
    @property
    def name(self):
        return "Бронированный " + super().name

    def receive_hit(self, damage):
        if damage < 0:
            raise ValueError("Урон не может быть отрицательным")
        if damage == 0:
            return 0
        return super().receive_hit(damage - damage // 2)
