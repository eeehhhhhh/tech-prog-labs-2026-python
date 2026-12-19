from enum import Enum

from ..core.game_errors import UnknownCodeError
from ..kit.factories import WarriorKitFactory, MageKitFactory


class HeroClass(Enum):
    WARRIOR = ("Воин", 120)
    MAGE = ("Маг", 85)

    def __init__(self, display_name, base_health):
        self.display_name = display_name
        self.base_health = base_health

    @property
    def code(self):
        return self.name.lower()

    @classmethod
    def by_code(cls, code):
        for hero_class in cls:
            if hero_class.code == code:
                return hero_class

        raise UnknownCodeError("Класс героя", code)

    def starter_kit(self, catalog):
        if self == HeroClass.WARRIOR:
            return WarriorKitFactory(catalog)

        return MageKitFactory(catalog)

    def evasion(self, level=1):
        if self == HeroClass.MAGE and level >= 3:
            return 0.10

        return 0.0

    def barrier(self, level=1):
        if self == HeroClass.MAGE:
            return 30

        if self == HeroClass.WARRIOR and level >= 3:
            return 20

        return 0
