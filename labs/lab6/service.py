from labs.lab3.core.game_errors import UnknownCodeError
from labs.lab3.tactic.tactics import (
    BalancedTactic,
    AggressiveTactic,
    CautiousTactic
)

from .mapper import ApiMapper
from .inventory_errors import InventoryIndexError


class GameApiService:
    def __init__(self, game):
        self.game = game
        self.mapper = ApiMapper(game)
        self._tactics = (
            BalancedTactic(),
            AggressiveTactic(),
            CautiousTactic()
        )

    def heroes(self):
        return [
            self.mapper.to_hero_response(hero)
            for hero in self.game.heroes
        ]

    def hero(self, name):
        return self.mapper.to_hero_response(
            self.game.get_hero(name)
        )

    def create_hero(self, request):
        hero = self.game.create_hero(
            request.name,
            request.hero_class_code
        )
        return self.mapper.to_hero_response(hero)

    def hero_classes(self):
        return [
            self.mapper.to_hero_class_response(hero_class)
            for hero_class in self.game.hero_classes
        ]

    def locations(self):
        return [
            self.mapper.to_location_response(location)
            for location in self.game.locations
        ]

    def tactics(self):
        return [
            self.mapper.to_tactic_response(tactic)
            for tactic in self._tactics
        ]

    def shop(self):
        return [
            self.mapper.to_item_response(item)
            for item in self.game.showcase
        ]

    def buy(self, name, request):
        hero = self.game.get_hero(name)
        old_gold = hero.gold

        item = self.game.buy(hero, request.item_code)

        return self.mapper.to_trade_response(
            item, hero.gold - old_gold, hero
        )

    def sell(self, name, request):
        hero = self.game.get_hero(name)
        item = self._check_inventory(hero, request)
        price = self.game.sell(hero, item)

        return self.mapper.to_trade_response(
            item, price, hero
        )

    def equip(self, name, request):
        hero = self.game.get_hero(name)
        item = self._check_inventory(hero, request)

        self.game.equip(hero, item)

        return self.mapper.to_equipment_response(item, hero)

    def explore(self, name, request):
        hero = self.game.get_hero(name)

        location_index = next(
            (
                index
                for index, location in enumerate(self.game.locations)
                if location.code == request.location_code
            ),
            None
        )

        if location_index is None:
            raise UnknownCodeError(
                "Локация", request.location_code
            )

        tactic = next(
            (
                tactic for tactic in self._tactics
                if tactic.code == request.tactic_code
            ),
            None
        )

        if tactic is None:
            raise UnknownCodeError(
                "Тактика", request.tactic_code
            )

        report = self.game.explore(
            hero, location_index, tactic
        )

        return self.mapper.to_expedition_result_response(
            report, hero
        )

    def journal(self, name):
        self.game.get_hero(name)

        return [
            self.mapper.to_expedition_response(report)
            for report in self.game.get_journal(name)
        ]

    def _check_inventory(self, hero, request):
        index = request.inventory_index

        if not 0 <= index < len(hero.inventory):
            raise InventoryIndexError()

        return hero.inventory[index]