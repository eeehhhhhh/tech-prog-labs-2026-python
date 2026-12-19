from ..core.game_errors import UnknownCodeError

class Merchant:
    def __init__(self, catalog, assortment):
        self._catalog = catalog
        self._assortment = tuple(assortment)

    @property
    def showcase(self):
        return [
            self._catalog.create(code)
            for code in self._assortment
        ]

    def buy(self, hero, code):
        if code not in self._assortment:
            raise UnknownCodeError("Товар", code)

        item = self._catalog.create(code)

        hero.spend_gold(item.price)
        hero.add_item(item)

        return item

    def sell(self, hero, item):
        price = item.price // 2

        hero.remove_item(item)
        hero.add_gold(price)

        return price
