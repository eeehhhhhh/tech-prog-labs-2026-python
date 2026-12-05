
import copy
from abc import ABC, abstractmethod


class Item(ABC):
    def __init__(self, code, name, base_price):
        self._code = code
        self._name = name
        self._base_price = base_price
        self._enchantments = []

    def copy(self):
        clone = copy.copy(self)
        clone._enchantments = self._enchantments.copy()
        return clone

    def enchant(self, enchantment):
        self._enchantments.append(enchantment)

    @property
    def code(self):
        return self._code

    @property
    def name(self):
        return self._name

    @property
    def price(self):
        return self._base_price + sum(
            e.bonus_price for e in self._enchantments
        )

    @property
    def enchantments(self):
        return tuple(self._enchantments)

    @property
    @abstractmethod
    def description(self):
        pass
