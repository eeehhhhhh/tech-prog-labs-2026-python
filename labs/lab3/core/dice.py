

import random


class Dice:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._random = random.Random()

        return cls._instance

    def reseed(self, seed):
        self._random.seed(seed)

    def next_seed(self):
        return self._random.randrange(1_000_000)

    def roll(self, low, high):
        return self._random.randint(low, high)

    def chance(self, probability):
        return self._random.random() < probability

    def pick(self, options):
        return self._random.choice(options)
