
from abc import ABC, abstractmethod

from .damage import Damage
from ..core.dice import Dice


class DamageHandler(ABC):
    def __init__(self):
        self._next = None

    def set_next(self, handler):
        self._next = handler
        return handler

    @abstractmethod
    def handle(self, damage):
        pass

    def _pass_next(self, damage):
        if self._next is not None:
            self._next.handle(damage)


class EvasionHandler(DamageHandler):
    def __init__(self, chance):
        super().__init__()
        self._chance = chance

    def handle(self, damage):
        if Dice().chance(self._chance):
            damage.evade()
            return
        self._pass_next(damage)


class ArmorHandler(DamageHandler):
    def __init__(self, defense):
        super().__init__()
        self._defense = defense

    def handle(self, damage):
        damage.reduce_to(
            max(1, int(damage.amount * (1 - self._defense) + 0.5))
        )
        self._pass_next(damage)


class BarrierHandler(DamageHandler):
    def __init__(self, strength):
        super().__init__()
        self._strength = strength

    def handle(self, damage):
        absorbed = min(self._strength, damage.amount)
        self._strength -= absorbed
        damage.absorb(absorbed)
        self._pass_next(damage)
