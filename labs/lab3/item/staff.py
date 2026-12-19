from .item import Item
from ..core.dice import Dice


class Staff(Item):
    def __init__(self, code, name, base_price, damage, scatter):
        super().__init__(code, name, base_price)
        self._damage = damage
        self._scatter = scatter

    @property
    def damage(self):
        return self._damage

    @property
    def min_damage(self):
        return round(self.damage * (1 - self._scatter))

    @property
    def max_damage(self):
        return round(self.damage * (1 + self._scatter))

    def roll_damage(self):
        return Dice().roll(self.min_damage, self.max_damage)

    @property
    def description(self):
        return (
            f"{self.name}, урон {self.min_damage}-{self.max_damage}, "
            f"цена {self.price}"
        )
