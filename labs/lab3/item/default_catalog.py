
from .item_catalog import ItemCatalog
from .sword import Sword
from .staff import Staff
from .armor import Armor


def create_default_catalog():
    catalog = ItemCatalog()

    # Стартовые предметы
    catalog.register(Sword("training-sword", "Тренировочный меч", 20, 12))
    catalog.register(Staff("apprentice-staff", "Посох ученика", 20, 14, 0.3))
    catalog.register(Armor("chainmail", "Кольчуга", 40, 0.3))
    catalog.register(Armor("linen-robe", "Льняная роба", 15, 0.1))

    # Товары торговца и добыча
    catalog.register(Sword("iron-sword", "Железный меч", 80, 17))
    catalog.register(Staff("ember-staff", "Тлеющий посох", 90, 20, 0.3))
    catalog.register(Armor("leather-armor", "Кожаная броня", 30, 0.2))
    catalog.register(Sword("knight-blade", "Клинок рыцаря", 150, 23))
    catalog.register(Armor("crypt-mail", "Кольчуга склепа", 160, 0.45))
    catalog.register(Sword("dawn-blade", "Клинок рассвета", 500, 35))
    catalog.register(Armor("dragonscale-armor", "Драконья чешуя", 500, 0.55))

    return catalog
