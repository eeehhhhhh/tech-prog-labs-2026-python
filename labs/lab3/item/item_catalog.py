
class ItemCatalog:
    def __init__(self):
        self._prototypes = {}

    def register(self, item):
        self._prototypes[item.code] = item

    def create(self, code):
        prototype = self._prototypes.get(code)

        if prototype is None:
            raise ValueError(f"Предмет {code} не найден")

        return prototype.copy()
