class HeroNotFoundError(ValueError):
    def __init__(self, name):
        super().__init__(f"Герой {name} не найден")


class HeroAlreadyExistsError(ValueError):
    def __init__(self, name):
        super().__init__(f"Герой {name} уже существует")


class InsufficientGoldError(ValueError):
    def __init__(self, price, gold):
        super().__init__(
            f"Не хватает золота: нужно {price}, есть {gold}"
        )


class UnknownCodeError(ValueError):
    def __init__(self, resource, code):
        super().__init__(f"{resource}: неизвестный код {code}")