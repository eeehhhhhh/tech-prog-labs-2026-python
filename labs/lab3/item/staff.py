
from .item import Item
from ..core.dice import Dice


class Staff(Item):
    def __init__(self, code, name, base_price, damage, scatter):
        super().__init__(code, name, base_price)
        self._damage = damage
        self._scatter = scatter

    def roll_damage(self):
        low = round(self._damage * (1 - self._scatter))
        high = round(self._damage * (1 + self._scatter))
        return Dice().roll(low, high)

    @property
    def description(self):
        return f"{self.name}, урон {self._damage}, цена {self.price}"
