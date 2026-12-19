from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from ..tactic.tactics import BalancedTactic
from ..enemy.legendary_enemy import LegendaryEnemy
from ..enemy.windfury_enemy import WindfuryEnemy
from ..enemy.armored_enemy import ArmoredEnemy
from ..enemy.haunted_weapon import HauntedWeapon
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

    seed: int | str | None = None
    location_code: str = ""
    tactic_code: str = ""
    hero_name: str = ""
    hero_code: str = ""
    hero_max_health: int = 0
    enemy_code: str = ""
    enemy_max_health: int = 0
    battle_events: list[dict] = field(default_factory=list)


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

    def explore(self, hero, seed=None, tactic=None):
        dice = Dice()

        if tactic is None:
            tactic = BalancedTactic()

        if seed is None:
            seed = dice.next_seed()

        dice.reseed(seed)

        hero.restore_health()
        enemy = self._create_enemy()

        if dice.chance(0.2):
            enemy = self._make_elite(enemy)

        hero_max_health = hero.max_health
        enemy_max_health = enemy.health

        events = []
        battle_events = []
        round_number = 0

        def record_event(event_type, source, target,
                         amount, health):
            battle_events.append({
                "round": round_number,
                "type": event_type,
                "source": source,
                "target": target,
                "amount": amount,
                "target_health_after": health
            })

        while hero.is_alive() and enemy.is_alive():
            round_number += 1

            action = tactic.choose_action(
                round_number, hero, enemy
            )

            if action.attack_multiplier > 1:
                events.append("Герой использует мощный удар!")

                record_event(
                    "power_strike", "hero", "enemy",
                    0, enemy.health
                )

            elif action.attack_multiplier < 1:
                events.append("Герой принимает защитную стойку!")

                record_event(
                    "defend", "hero", "hero",
                    0, hero.health
                )

            damage = max(1, int(
                hero.roll_damage() * action.attack_multiplier + 0.5
            ))

            dealt = enemy.receive_hit(damage)

            events.append(
                f"Раунд {round_number}: {hero.name} "
                f"наносит {dealt} урона. "
                f"У врага {enemy.health} HP"
            )

            record_event(
                "hit", "hero", "enemy",
                dealt, enemy.health
            )

            if not enemy.is_alive():
                record_event(
                    "death", "hero", "enemy",
                    0, enemy.health
                )

            if enemy.is_alive():
                damage = max(1, int(
                    enemy.roll_damage() *
                    action.incoming_multiplier + 0.5
                ))

                health_before = hero.health
                hit = hero.receive_hit_details(damage)
                dealt = hit.amount

                events.append(
                    f"Раунд {round_number}: {enemy.name} "
                    f"наносит {dealt} урона. "
                    f"У героя {hero.health} HP"
                )

                if getattr(hit, "evaded", False):
                    record_event(
                        "evade", "enemy", "hero",
                        0, hero.health
                    )
                else:
                    absorbed = getattr(hit, "absorbed", 0)

                    if absorbed > 0:
                        record_event(
                            "absorb", "enemy", "hero",
                            absorbed, health_before
                        )

                    if dealt > 0 or absorbed == 0:
                        record_event(
                            "hit", "enemy", "hero",
                            dealt, hero.health
                        )

                if not hero.is_alive():
                    record_event(
                        "death", "enemy", "hero",
                        0, hero.health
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

            if self._catalog is not None and dice.chance(0.6):
                code = dice.pick(self._loot_table)
                loot = self._catalog.create(code)
                hero.add_item(loot)

        else:
            gold = -(hero.gold // 2)
            hero.add_gold(gold)

        return ExpeditionResult(
            location=self.name,
            enemy=enemy.name,
            victory=victory,
            events=events,
            experience=experience,
            gold=gold,
            levels_gained=levels_gained,
            loot=loot,
            seed=seed,
            location_code=self.code,
            tactic_code=tactic.code,
            hero_name=hero.name,
            hero_code=hero.hero_class.code,
            hero_max_health=hero_max_health,
            enemy_code=self.enemy_code,
            enemy_max_health=enemy_max_health,
            battle_events=battle_events
        )

    def _make_elite(self, enemy):
        dice = Dice()
        both = dice.chance(0.25)

        if dice.chance(0.5):
            enemy = LegendaryEnemy(enemy)

            if both:
                enemy = WindfuryEnemy(enemy)
        else:
            enemy = WindfuryEnemy(enemy)

            if both:
                enemy = LegendaryEnemy(enemy)

        if dice.chance(0.3):
            enemy = ArmoredEnemy(enemy)

        return enemy


class Forest(Location):
    code = "forest"
    recommended_level = 1
    enemy_code = "goblin"

    def __init__(self, catalog=None):
        super().__init__("Мистический лес", catalog)

    def _create_enemy(self):
        return Goblin()

    @property
    def _loot_table(self):
        return ("iron-sword", "leather-armor")


class Crypt(Location):
    code = "crypt"
    recommended_level = 3
    enemy_code = "skeleton"

    def __init__(self, catalog=None):
        super().__init__("Заброшенный склеп", catalog)

    def _create_enemy(self):
        return Skeleton()

    @property
    def _loot_table(self):
        return ("knight-blade", "crypt-mail", "ember-staff")


class DragonLair(Location):
    code = "dragon-lair"
    recommended_level = 5
    enemy_code = "dragon"

    def __init__(self, catalog=None):
        super().__init__("Логово дракона", catalog)

    def _create_enemy(self):
        return Dragon()

    @property
    def _loot_table(self):
        return ("dawn-blade", "dragonscale-armor")


class HauntedManor(Location):
    code = "haunted-manor"
    recommended_level = 2
    enemy_code = "haunted-weapon"

    def __init__(self, catalog):
        super().__init__("Проклятый особняк", catalog)

    def _create_enemy(self):
        code = Dice().pick(
            ("iron-sword", "knight-blade")
        )

        weapon = self._catalog.create(code)
        return HauntedWeapon(weapon)

    @property
    def _loot_table(self):
        return ("iron-sword", "knight-blade")

