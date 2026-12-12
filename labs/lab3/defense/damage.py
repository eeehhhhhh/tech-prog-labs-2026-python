
from dataclasses import dataclass


@dataclass
class Damage:
    amount: int
    evaded: bool = False
    absorbed: int = 0

    def reduce_to(self, amount):
        self.amount = amount

    def evade(self):
        self.amount = 0
        self.evaded = True

    def absorb(self, value):
        self.amount -= value
        self.absorbed += value
