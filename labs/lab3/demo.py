from .enemy.haunted_weapon import HauntedWeapon
from .camp.merchant import Merchant
from .world.locations import Forest, Crypt, DragonLair
from .hero.hero import Hero
from .hero.hero_class import HeroClass
from .item.armor import Armor
from .item.staff import Staff
from .kit.factories import WarriorKitFactory, MageKitFactory
from .item.sword import Sword
from .item.item_catalog import ItemCatalog
from .item.enchantment import FIERY
from .core.dice import Dice


def main():
    first = Dice()
    second = Dice()

    print("Один объект:", first is second)

    first.reseed(42)
    a = first.roll(1, 6)

    second.reseed(42)
    b = second.roll(1, 6)

    print("Первый бросок:", a)
    print("Повторный бросок:", b)
    print("Совпадают:", a == b)


if __name__ == "__main__":
    main()

print("\n===== Prototype =====")

catalog = ItemCatalog()
catalog.register(
    Sword("iron-sword", "Железный меч", 80, 17)
)

catalog.register(
    Sword("training-sword", "Тренировочный меч", 20, 12)
)
catalog.register(
    Armor("chainmail", "Кольчуга", 40, 0.3)
)
catalog.register(
    Staff("apprentice-staff", "Посох ученика", 20, 14, 0.3)
)
catalog.register(
    Armor("linen-robe", "Льняная роба", 15, 0.1)
)

sword1 = catalog.create("iron-sword")
sword2 = catalog.create("iron-sword")

sword2.enchant(FIERY)

print("Первый:", sword1.description)
print("Второй:", sword2.description)
print("Новый:", catalog.create("iron-sword").description)
print("Разные объекты:", sword1 is not sword2)


print("\n===== Abstract Factory =====")

warrior_factory = WarriorKitFactory(catalog)
mage_factory = MageKitFactory(catalog)

for name, factory in [
    ("Воин", warrior_factory),
    ("Маг", mage_factory)
]:
    weapon = factory.create_weapon()
    armor = factory.create_armor()

    print(f"{name}:")
    print("  Оружие:", weapon.description)
    print("  Броня:", armor.description)


print("\n===== Builder =====")

hero = (
    Hero.Builder()
    .set_name("Артур")
    .set_hero_class(HeroClass.WARRIOR)
    .set_starter_kit(WarriorKitFactory(catalog))
    .set_level(3)
    .build()
)

print("Имя:", hero.name)
print("Класс:", hero.hero_class.display_name)
print("Уровень:", hero.level)
print("Здоровье:", hero.health)
print("Золото:", hero.gold)
print("Оружие:", hero.weapon.description)
print("Броня:", hero.armor.description)

try:
    broken_hero = Hero.Builder().set_level(5).build()
except ValueError as error:
    print("Ошибка создания:", error)


print("\n===== Factory Method =====")

locations = [
    Forest(),
    Crypt(),
    DragonLair()
]

for location in locations:
    result = location.explore(hero, seed=42)

    print(f"\nЛокация: {result.location}")
    print(f"Создан враг: {result.enemy}")
    print(
        "Результат:",
        "Победа" if result.victory else "Поражение"
    )
    print("Опыт:", result.experience)
    print("Изменение золота:", result.gold)

    
print("\n===== Инвентарь и торговец =====")

merchant = Merchant(
    catalog,
    ["iron-sword", "chainmail", "apprentice-staff"]
)

hero.add_gold(100)

print("Золото до покупки:", hero.gold)

sword = merchant.buy(hero, "iron-sword")
print("Куплено:", sword.description)
print("Золото после покупки:", hero.gold)

print("Инвентарь:")
for item in hero.inventory:
    print("-", item.description)

hero.equip(sword)

print("Новое оружие:", hero.weapon.description)
print("Старое оружие в инвентаре:")
for item in hero.inventory:
    print("-", item.description)

old_sword = hero.inventory[0]
price = merchant.sell(hero, old_sword)

print("Продано за:", price)
print("Золото после продажи:", hero.gold)


print("\n===== Adapter =====")

sword = catalog.create("iron-sword")
enemy = HauntedWeapon(sword)

print("Исходный предмет:", sword.name)
print("Новый враг:", enemy.name)
print("Здоровье:", enemy.health)

print("Урон:", enemy.roll_damage())

enemy.receive_hit(10)
print("Здоровье после удара:", enemy.health)





