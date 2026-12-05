
from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..core.dice import Dice
from ..enemy.enemies import Goblin, Skeleton, Dragon


@dataclass
class ExpeditionResult:
    location: str
    enemy: str
    victory: bool
    events: list[str]
    experience: int
    gold: int
    levels_gained: int
    loot: object | None = None


class Location(ABC):
    def __init__(self, name, catalog=None):
        self.name = name
        self._catalog = catalog

    @abstractmethod
    def _create_enemy(self):
        pass

    @property
    @abstractmethod
    def _loot_table(self):
        pass

    def explore(self, hero, seed=None):
        dice = Dice()

        if seed is not None:
            dice.reseed(seed)

        hero.restore_health()
        enemy = self._create_enemy()

        events = []
        round_number = 0

        while hero.is_alive() and enemy.is_alive():
            round_number += 1

            damage = hero.roll_damage()
            dealt = enemy.receive_hit(damage)

            events.append(
                f"Раунд {round_number}: {hero.name} "
                f"наносит {dealt} урона. "
                f"У врага {enemy.health} HP"
            )

            if enemy.is_alive():
                damage = enemy.roll_damage()
                dealt = hero.receive_hit(damage)

                events.append(
                    f"Раунд {round_number}: {enemy.name} "
                    f"наносит {dealt} урона. "
                    f"У героя {hero.health} HP"
                )

        victory = hero.is_alive()
        experience = 0
        gold = 0
        levels_gained = 0
        loot = None

        if victory:
            experience = enemy.experience_reward
            gold = dice.roll(
                enemy.gold_reward // 2,
                enemy.gold_reward
            )

            hero.add_gold(gold)
            levels_gained = hero.gain_experience(experience)

            # С вероятностью 60% выпадает предмет
            if self._catalog is not None and dice.chance(0.6):
                code = dice.pick(self._loot_table)
                loot = self._catalog.create(code)
                hero.add_item(loot)

        else:
            gold = -(hero.gold // 2)
            hero.add_gold(gold)

        return ExpeditionResult(
            self.name,
            enemy.name,
            victory,
            events,
            experience,
            gold,
            levels_gained,
            loot
        )


class Forest(Location):
    def __init__(self, catalog=None):
        super().__init__("Мистический лес", catalog)

    def _create_enemy(self):
        return Goblin()

    @property
    def _loot_table(self):
        return ("iron-sword", "leather-armor")


class Crypt(Location):
    def __init__(self, catalog=None):
        super().__init__("Заброшенный склеп", catalog)

    def _create_enemy(self):
        return Skeleton()

    @property
    def _loot_table(self):
        return ("knight-blade", "crypt-mail", "ember-staff")


class DragonLair(Location):
    def __init__(self, catalog=None):
        super().__init__("Логово дракона", catalog)

    def _create_enemy(self):
        return Dragon()

    @property
    def _loot_table(self):
        return ("dawn-blade", "dragonscale-armor")

