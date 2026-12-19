from ..event.game_events import GameEvent, GameEventType
from ..core.game_errors import HeroNotFoundError, HeroAlreadyExistsError
from ..hero.hero import Hero
from ..hero.hero_class import HeroClass
from ..item.default_catalog import create_default_catalog


class GameFacade:
    def __init__(self, repository, locations, merchant,
                 publisher, journal, catalog=None):
        self._repository = repository
        self._locations = locations
        self._merchant = merchant
        self._publisher = publisher
        self._journal = journal
        self._catalog = (
            catalog if catalog is not None else create_default_catalog()
        )

    @property
    def heroes(self):
        return self._repository.find_all()

    @property
    def hero_classes(self):
        return tuple(HeroClass)

    @property
    def locations(self):
        return self._locations

    @property
    def showcase(self):
        return self._merchant.showcase

    def get_hero(self, name):
        hero = self._repository.find_by_name(name)

        if hero is None:
            raise HeroNotFoundError(name)

        return hero

    def create_hero(self, name, code):
        if self._repository.find_by_name(name) is not None:
            raise HeroAlreadyExistsError(name)

        hero_class = HeroClass.by_code(code)

        hero = (
            Hero.Builder()
            .set_name(name)
            .set_hero_class(hero_class)
            .set_starter_kit(hero_class.starter_kit(self._catalog))
            .build()
        )

        self.save(hero)
        return hero

    def get_starter_kit(self, code):
        factory = HeroClass.by_code(code).starter_kit(self._catalog)
        return factory.create_weapon(), factory.create_armor()

    def explore(self, hero, location_index, tactic):
        result = self._locations[location_index].explore(
            hero, tactic=tactic
        )

        event_type = (
            GameEventType.VICTORY
            if result.victory
            else GameEventType.DEFEAT
        )

        self._publisher.publish(
            GameEvent(event_type, hero, result)
        )

        if result.levels_gained:
            self._publisher.publish(
                GameEvent(GameEventType.LEVEL_UP, hero, result)
            )

        self.save(hero)
        return result

    def save(self, hero):
        self._repository.save(hero)

    def get_journal(self, hero_name):
        return self._journal.get_entries(hero_name)

    def equip(self, hero, item):
        hero.equip(item)
        self.save(hero)

    def buy(self, hero, code):
        item = self._merchant.buy(hero, code)
        self.save(hero)
        return item

    def sell(self, hero, item):
        price = self._merchant.sell(hero, item)
        self.save(hero)
        return price