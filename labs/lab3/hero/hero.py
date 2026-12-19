from ..defense.damage import Damage
from ..defense.handlers import (
    ArmorHandler,
    BarrierHandler,
    EvasionHandler
)
from ..core.game_errors import InsufficientGoldError
from ..item.sword import Sword
from ..item.staff import Staff
from ..item.armor import Armor
from .hero_class import HeroClass


class Hero:
    def __init__(self, builder):
        self._name = builder.name
        self._hero_class = builder.hero_class
        self._weapon = builder.weapon
        self._armor = builder.armor
        self._level = builder.level
        self._gold = builder.gold
        self._experience = builder.experience
        self._inventory = list(builder.inventory)
        self._achievements = list(builder.achievements)

        self._max_health = (
            self._hero_class.base_health
            + (self._level - 1) * 15
        )
        self._health = self._max_health
        self._defense_chain = self._build_defense()

    def unlock(self, achievement):
        if achievement in self._achievements:
            return False

        self._achievements.append(achievement)
        return True

    @property
    def achievements(self):
        return tuple(self._achievements)

    class Builder:
        def __init__(self):
            self.name = None
            self.hero_class = None
            self.weapon = None
            self.armor = None
            self.level = 1
            self.gold = 50
            self.experience = 0
            self.inventory = []
            self.achievements = []

        def set_name(self, name):
            self.name = name
            return self

        def set_hero_class(self, hero_class):
            self.hero_class = hero_class
            return self

        def set_starter_kit(self, factory):
            self.weapon = factory.create_weapon()
            self.armor = factory.create_armor()
            return self

        def set_level(self, level):
            self.level = level
            return self

        def set_weapon(self, weapon):
            self.weapon = weapon
            return self

        def set_armor(self, armor):
            self.armor = armor
            return self

        def set_gold(self, gold):
            self.gold = gold
            return self

        def set_experience(self, experience):
            self.experience = experience
            return self

        def set_inventory(self, inventory):
            self.inventory = list(inventory)
            return self

        def set_achievements(self, achievements):
            self.achievements = list(achievements)
            return self

        def build(self):
            if not self.name or not self.name.strip():
                raise ValueError("У героя должно быть имя")

            if self.hero_class is None:
                raise ValueError("Не выбран класс героя")

            if self.weapon is None or self.armor is None:
                raise ValueError("Нет оружия или брони")

            if self.level < 1:
                raise ValueError("Уровень должен быть положительным")

            if self.gold < 0:
                raise ValueError("Золото не может быть отрицательным")

            return Hero(self)

    @property
    def name(self):
        return self._name

    @property
    def hero_class(self):
        return self._hero_class

    @property
    def level(self):
        return self._level

    @property
    def gold(self):
        return self._gold

    @property
    def health(self):
        return self._health

    @property
    def max_health(self):
        return self._max_health

    @property
    def weapon(self):
        return self._weapon

    @property
    def armor(self):
        return self._armor

    @property
    def level_damage_bonus(self):
        return (self._level - 1) * 3

    @property
    def experience_to_next_level(self):
        return self._level * 100

    def roll_damage(self):
        return self._weapon.roll_damage() + self.level_damage_bonus

    def _build_defense(self):
        armor = ArmorHandler(self._armor.defense)

        evasion_chance = self._hero_class.evasion(self._level)
        barrier_strength = self._hero_class.barrier(self._level)

        first = armor

        if evasion_chance > 0:
            first = EvasionHandler(evasion_chance)
            first.set_next(armor)

        if barrier_strength > 0:
            armor.set_next(BarrierHandler(barrier_strength))

        return first

    def receive_hit_details(self, damage):
        hit = Damage(damage)
        self._defense_chain.handle(hit)

        self._health = max(0, self._health - hit.amount)
        return hit

    def receive_hit(self, damage):
        return self.receive_hit_details(damage).amount

    def is_alive(self):
        return self._health > 0

    @property
    def experience(self):
        return self._experience

    def restore_health(self):
        self._health = self._max_health
        self._defense_chain = self._build_defense()

    def add_gold(self, amount):
        self._gold = max(0, self._gold + amount)

    def gain_experience(self, amount):
        self._experience += amount
        levels_gained = 0

        while self._experience >= self.experience_to_next_level:
            self._experience -= self.experience_to_next_level
            self._level += 1
            self._max_health += 15
            levels_gained += 1

        return levels_gained

    @property
    def inventory(self):
        return tuple(self._inventory)

    def add_item(self, item):
        self._inventory.append(item)

    def remove_item(self, item):
        if item not in self._inventory:
            raise ValueError("Предмета нет в инвентаре")

        self._inventory.remove(item)

    def equip(self, item):
        if item not in self._inventory:
            raise ValueError("Предмета нет в инвентаре")

        if isinstance(item, (Sword, Staff)):
            old_item = self._weapon
            self._weapon = item

        elif isinstance(item, Armor):
            old_item = self._armor
            self._armor = item
            self._defense_chain = self._build_defense()

        else:
            raise ValueError("Этот предмет нельзя экипировать")

        self._inventory.remove(item)
        self._inventory.append(old_item)

    def spend_gold(self, amount):
        if amount < 0:
            raise ValueError("Сумма не может быть отрицательной")

        if amount > self._gold:
            raise InsufficientGoldError(amount, self._gold)

        self._gold -= amount


