
from .item import Item


class Armor(Item):
    def __init__(self, code, name, base_price, defense):
        super().__init__(code, name, base_price)
        self._defense = defense

    @property
    def defense(self):
        return self._defense

    @property
    def description(self):
        return f"{self.name}, защита {self.defense * 100:.0f}%, цена {self.price}"
