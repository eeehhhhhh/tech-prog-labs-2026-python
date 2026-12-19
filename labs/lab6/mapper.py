from labs.lab3.item.sword import Sword
from labs.lab3.item.staff import Staff
from labs.lab3.item.armor import Armor
from labs.lab3.item.enchantment import SHARP, FIERY

from . import responses as dto


class ApiMapper:
    def __init__(self, game):
        self.game = game

    def to_item_response(self, item):
        damage = None
        min_damage = None
        max_damage = None
        defense = None

        if isinstance(item, Staff):
            damage = item.damage
            min_damage = item.min_damage
            max_damage = item.max_damage

        elif isinstance(item, Sword):
            damage = item.roll_damage()
            min_damage = damage
            max_damage = damage

        elif isinstance(item, Armor):
            defense = item.defense

        enchantments = [
            dto.EnchantmentResponse(
                code="sharp" if e == SHARP else "fiery",
                name=e.name,
                bonus_damage=e.bonus_damage,
                bonus_defense=0.0,
                bonus_price=e.bonus_price
            )
            for e in item.enchantments
        ]

        return dto.ItemResponse(
            code=item.code,
            name=item.name,
            type="armor" if isinstance(item, Armor) else "weapon",
            description=item.description,
            price=item.price,
            sell_price=item.price // 2,
            damage=damage,
            min_damage=min_damage,
            max_damage=max_damage,
            critical_chance=None,
            defense=defense,
            enchantments=enchantments
        )

    def to_hero_class_response(self, hero_class):
        kit = self.game.get_starter_kit(hero_class.code)

        return dto.HeroClassResponse(
            code=hero_class.code,
            name=hero_class.display_name,
            base_health=hero_class.base_health,
            evasion=hero_class.evasion(),
            barrier=hero_class.barrier(),
            starter_kit=[
                self.to_item_response(item) for item in kit
            ]
        )

    def to_location_response(self, location):
        return dto.LocationResponse(
            code=location.code,
            name=location.name,
            recommended_level=location.recommended_level
        )

    def to_tactic_response(self, tactic):
        return dto.TacticResponse(
            code=tactic.code,
            name=tactic.display_name,
            description=tactic.description
        )

    def to_hero_response(self, hero):
        hero_class = hero.hero_class

        return dto.HeroResponse(
            name=hero.name,
            hero_class_code=hero_class.code,
            hero_class_name=hero_class.display_name,
            level=hero.level,
            level_damage_bonus=hero.level_damage_bonus,
            evasion=hero_class.evasion(hero.level),
            barrier=hero_class.barrier(hero.level),
            health=hero.health,
            max_health=hero.max_health,
            experience=hero.experience,
            experience_to_next_level=hero.experience_to_next_level,
            gold=hero.gold,
            weapon=self.to_item_response(hero.weapon),
            armor=self.to_item_response(hero.armor),
            inventory=[
                dto.InventoryEntryResponse(
                    inventory_index=index,
                    item=self.to_item_response(item)
                )
                for index, item in enumerate(hero.inventory)
            ],
            achievements=[
                dto.AchievementResponse(
                    code=a.name.lower(),
                    name=a.value,
                    description=a.value
                )
                for a in hero.achievements
            ]
        )

    def to_trade_response(self, item, gold_change, hero):
        return dto.TradeResponse(
            item=self.to_item_response(item),
            gold_change=gold_change,
            hero=self.to_hero_response(hero)
        )

    def to_equipment_response(self, item, hero):
        return dto.EquipmentChangeResponse(
            item=self.to_item_response(item),
            hero=self.to_hero_response(hero)
        )

    def to_expedition_response(self, report):
        return dto.ExpeditionResponse(
            seed=str(report.seed),
            location_code=report.location_code,
            tactic_code=report.tactic_code,
            battle=dto.BattleResponse(
                hero=dto.ParticipantResponse(
                    code=report.hero_code,
                    name=report.hero_name,
                    max_health=report.hero_max_health
                ),
                enemy=dto.ParticipantResponse(
                    code=report.enemy_code,
                    name=report.enemy,
                    max_health=report.enemy_max_health
                ),
                outcome="victory" if report.victory else "defeat",
                events=[
                    dto.BattleEventResponse.model_validate(event)
                    for event in report.battle_events
                ]
            ),
            rewards=dto.RewardsResponse(
                experience=report.experience,
                gold=report.gold,
                levels_gained=report.levels_gained,
                loot=[
                    self.to_item_response(report.loot)
                ] if report.loot is not None else []
            )
        )

    def to_expedition_result_response(self, report, hero):
        return dto.ExpeditionResultResponse(
            expedition=self.to_expedition_response(report),
            hero=self.to_hero_response(hero)
        )