
from .item import Item


class Sword(Item):
    def __init__(self, code, name, base_price, damage):
        super().__init__(code, name, base_price)
        self._damage = damage

    @property
    def damage(self):
        return self._damage + sum(
            e.bonus_damage for e in self.enchantments
        )

    @property
    def description(self):
        return f"{self.name}, урон {self.damage}, цена {self.price}"

    def roll_damage(self):
        return self.damage
