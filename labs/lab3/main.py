from .game.game_facade import GameFacade
from .event.game_events import GameEvent, GameEventType, GameEventPublisher
from .progress.achievement_tracker import AchievementTracker
from .progress.expedition_journal import ExpeditionJournal

from .tactic.tactics import (
    BalancedTactic,
    AggressiveTactic,
    CautiousTactic
)
from pathlib import Path

from .storage.file_hero_repository import FileHeroRepository
from .storage.caching_hero_repository import CachingHeroRepository

from .hero.hero import Hero
from .hero.hero_class import HeroClass
from .kit.factories import WarriorKitFactory, MageKitFactory
from .item.default_catalog import create_default_catalog
from .camp.merchant import Merchant
from .world.locations import Forest, Crypt, DragonLair, HauntedManor


def choose(options):
    for i, option in enumerate(options, 1):
        print(f"{i}. {option}")

    print("0. Назад")

    try:
        choice = int(input("> "))
        if 1 <= choice <= len(options):
            return choice - 1
    except ValueError:
        pass

    return None


def create_hero(catalog):
    classes = [
        (HeroClass.WARRIOR, WarriorKitFactory),
        (HeroClass.MAGE, MageKitFactory)
    ]

    while True:
        print("\nВыбери класс героя:")
        index = choose([
            hero_class.display_name
            for hero_class, _ in classes
        ])

        if index is None:
            continue

        hero_class, factory_class = classes[index]
        name = input("Имя героя: ").strip()

        try:
            return (
                Hero.Builder()
                .set_name(name)
                .set_hero_class(hero_class)
                .set_starter_kit(factory_class(catalog))
                .build()
            )
        except ValueError as error:
            print("Ошибка:", error)


def print_hero(hero):
    print(f"\n===== {hero.name} =====")
    print("Класс:", hero.hero_class.display_name)
    print("Уровень:", hero.level)
    print("Опыт:", hero.experience)
    print(f"Здоровье: {hero.health}/{hero.max_health}")
    print("Золото:", hero.gold)
    print("Оружие:", hero.weapon.description)
    print("Броня:", hero.armor.description)


def expedition(hero, locations, game):
    print("\nКуда отправимся?")

    index = choose([
        location.name for location in locations
    ])

    if index is None:
        return

    
    tactics = [
        BalancedTactic(),
        AggressiveTactic(),
        CautiousTactic()
    ]

    tactic_index = choose([
        "Баланс",
        "Натиск",
        "Осторожность"
    ])

    if tactic_index == -1:
        return

    tactic = tactics[tactic_index]
    result = game.explore(hero, index, tactic)

    print(f"\n===== {result.location} =====")
    print("Встречен враг:", result.enemy)

    for event in result.events:
        print(event)

    if result.victory:
        print("\nПобеда!")
        print(f"+{result.experience} опыта")
        print(f"+{result.gold} золота")

        if result.levels_gained:
            print("Повышен уровень!")

        if result.loot is not None:
            print("Найдена добыча:", result.loot.description)

        if isinstance(locations[index], DragonLair):
            print("Дракон повержен! Ты победил!")

    else:
        print("\nПоражение!")
        print(f"Потеряно {-result.gold} золота")


def manage_inventory(hero, game):
    print("\n===== Инвентарь =====")
    print("Экипированное оружие:", hero.weapon.description)
    print("Экипированная броня:", hero.armor.description)

    items = hero.inventory

    if not items:
        print("Инвентарь пуст")
        return

    print("\nВыбери предмет для экипировки:")

    index = choose([
        item.description for item in items
    ])

    if index is None:
        return

    try:
        game.equip(hero, items[index])
        print("Экипировано:", items[index].description)
    except ValueError as error:
        print("Ошибка:", error)


def visit_merchant(hero, merchant, game):
    while True:
        print(f"\n===== Торговец | Золото: {hero.gold} =====")
        index = choose(["Купить", "Продать"])

        if index is None:
            return

        if index == 0:
            items = merchant.showcase

            print("\nТовары:")
            choice = choose([
                f"{item.description}"
                for item in items
            ])

            if choice is None:
                continue

            try:
                item = game.buy(hero, items[choice].code)
                print("Куплено:", item.description)
            except ValueError as error:
                print("Ошибка:", error)

        elif index == 1:
            items = hero.inventory

            if not items:
                print("Продавать нечего")
                continue

            choice = choose([
                f"{item.description}, продажа за {item.price // 2}"
                for item in items
            ])

            if choice is None:
                continue

            price = game.sell(hero, items[choice])
            print(f"Продано за {price} золота")

            
def load_or_create_hero(catalog, repository):
    heroes = repository.find_all()

    if heroes:
        print("\nСохранённые герои:")
        for i, hero in enumerate(heroes, 1):
            print(f"{i}. {hero.name}, уровень {hero.level}")

        print("0. Создать нового героя")

        while True:
            choice = input("Выбор: ").strip()

            if choice == "0":
                break

            if choice.isdigit() and 1 <= int(choice) <= len(heroes):
                return heroes[int(choice) - 1]

            print("Неверный выбор")

    hero = create_hero(catalog)

    if repository.find_by_name(hero.name) is not None:
        print("Герой с таким именем уже существует.")
        return load_or_create_hero(catalog, repository)

    repository.save(hero)
    return hero


def main():
    catalog = create_default_catalog()

    repository = CachingHeroRepository(
    FileHeroRepository(Path("saves/heroes.json"), catalog)
    )

    publisher = GameEventPublisher()
    journal = ExpeditionJournal()
    tracker = AchievementTracker()

    publisher.subscribe(GameEventType.VICTORY, journal)
    publisher.subscribe(GameEventType.DEFEAT, journal)

    publisher.subscribe(GameEventType.VICTORY, tracker)
    publisher.subscribe(GameEventType.LEVEL_UP, tracker)

    locations = [
        Forest(catalog),
        HauntedManor(catalog),
        Crypt(catalog),
        DragonLair(catalog)
    ]

    merchant = Merchant(
        catalog,
        [
            "iron-sword",
            "chainmail",
            "leather-armor",
            "ember-staff",
            "knight-blade",
            "crypt-mail"
        ]
    )
    game = GameFacade(
        repository, locations, merchant, publisher, journal
    )
    hero = load_or_create_hero(catalog, repository)

    print(f"\n{hero.name} разбивает лагерь у мистического леса.")

    while True:
        print_hero(hero)

        print("\n===== ЛАГЕРЬ =====")

        choice = choose([
            "Отправиться в экспедицию",
            "Инвентарь и снаряжение",
            "Посетить торговца",
            "Журнал и достижения"
        ])

        if choice == 0:
            expedition(hero, locations, game)
        elif choice == 1:
            manage_inventory(hero, game)
        elif choice == 2:
            visit_merchant(hero, merchant, game)
        elif choice == 3:
            print("\nЖурнал экспедиций:")

            for entry in journal.get_entries(hero.name):
                status = "Победа" if entry.victory else "Поражение"
                print(f"{entry.location}: {status}")

            print("\nДостижения:")
            for achievement in hero.achievements:
                print("-", achievement.value)
        else:
            repository.save(hero)
            print("До встречи!")
            return

        repository.save(hero)


if __name__ == "__main__":
    main()

