
from dataclasses import dataclass


@dataclass(frozen=True)
class Enchantment:
    name: str
    bonus_damage: int
    bonus_price: int


SHARP = Enchantment("Острое", 3, 20)
FIERY = Enchantment("Огненное", 6, 50)
