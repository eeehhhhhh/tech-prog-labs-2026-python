
from .enemies import Enemy


class HauntedWeapon(Enemy):
    def __init__(self, weapon):
        self._weapon = weapon

        damage = weapon.damage

        super().__init__(
            name=f"Одержимый {weapon.name}",
            health=damage * 5,
            min_damage=damage,
            max_damage=damage,
            experience=weapon.price // 2,
            gold=weapon.price // 2
        )

    def roll_damage(self):
        return self._weapon.roll_damage()
