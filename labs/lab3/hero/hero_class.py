
from enum import Enum


class HeroClass(Enum):
    WARRIOR = ("Воин", 120)
    MAGE = ("Маг", 85)

    def __init__(self, display_name, base_health):
        self.display_name = display_name
        self.base_health = base_health
