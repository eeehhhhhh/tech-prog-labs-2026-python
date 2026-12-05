
from abc import ABC, abstractmethod


class StarterKitFactory(ABC):
    @abstractmethod
    def create_weapon(self):
        pass

    @abstractmethod
    def create_armor(self):
        pass


class WarriorKitFactory(StarterKitFactory):
    def __init__(self, catalog):
        self._catalog = catalog

    def create_weapon(self):
        return self._catalog.create("training-sword")

    def create_armor(self):
        return self._catalog.create("chainmail")


class MageKitFactory(StarterKitFactory):
    def __init__(self, catalog):
        self._catalog = catalog

    def create_weapon(self):
        return self._catalog.create("apprentice-staff")

    def create_armor(self):
        return self._catalog.create("linen-robe")
