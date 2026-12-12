
from .enemies import Enemy


class EnemyDecorator(Enemy):
    def __init__(self, wrapped):
        self._wrapped = wrapped

    @property
    def name(self):
        return self._wrapped.name

    @property
    def health(self):
        return self._wrapped.health

    @property
    def max_health(self):
        return self._wrapped.max_health

    @property
    def experience_reward(self):
        return self._wrapped.experience_reward

    @property
    def gold_reward(self):
        return self._wrapped.gold_reward

    def roll_damage(self):
        return self._wrapped.roll_damage()

    def receive_hit(self, damage):
        return self._wrapped.receive_hit(damage)

    def is_alive(self):
        return self._wrapped.is_alive()

    def __getattr__(self, name):
        return getattr(self._wrapped, name)
