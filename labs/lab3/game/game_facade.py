
from ..event.game_events import GameEvent, GameEventType


class GameFacade:
    def __init__(self, repository, locations, merchant,
                 publisher, journal):
        self._repository = repository
        self._locations = locations
        self._merchant = merchant
        self._publisher = publisher
        self._journal = journal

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

        self._repository.save(hero)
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
        price = item.price // 2
        self._merchant.sell(hero, item)
        self.save(hero)
        return price
