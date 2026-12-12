
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from .item.default_catalog import create_default_catalog
from .hero.hero import Hero
from .hero.hero_class import HeroClass
from .kit.factories import WarriorKitFactory
from .core.dice import Dice

from .enemy.enemies import Goblin
from .enemy.haunted_weapon import HauntedWeapon
from .enemy.legendary_enemy import LegendaryEnemy
from .enemy.windfury_enemy import WindfuryEnemy
from .enemy.armored_enemy import ArmoredEnemy

from .tactic.tactics import (
    BalancedTactic, AggressiveTactic, CautiousTactic
)
from .defense.damage import Damage
from .defense.handlers import EvasionHandler, ArmorHandler, BarrierHandler

from .event.game_events import GameEvent, GameEventType, GameEventPublisher
from .progress.expedition_journal import ExpeditionJournal
from .progress.achievement_tracker import AchievementTracker

from .storage.file_hero_repository import FileHeroRepository
from .storage.caching_hero_repository import CachingHeroRepository
from .game.game_facade import GameFacade
from .world.locations import Forest
from .camp.merchant import Merchant


def main():
    catalog = create_default_catalog()
    Dice().reseed(42)

    print("\n===== ADAPTER =====")
    sword = catalog.create("iron-sword")
    haunted = HauntedWeapon(sword)
    print(sword.name, "->", haunted.name)
    print("HP:", haunted.health, "Урон:", haunted.roll_damage())

    print("\n===== DECORATOR =====")
    enemy = ArmoredEnemy(WindfuryEnemy(LegendaryEnemy(Goblin())))
    print("Враг:", enemy.name)
    print("Опыт:", enemy.experience_reward)
    print("Урон от удара 20:", enemy.receive_hit(20))
    print("Урон врага:", enemy.roll_damage())

    print("\n===== STRATEGY =====")
    h = SimpleNamespace(health=20, max_health=100)
    e = SimpleNamespace(health=70)
    for tactic in (BalancedTactic(), AggressiveTactic(), CautiousTactic()):
        print(type(tactic).__name__, "->",
              tactic.choose_action(2, h, e).name)

    print("\n===== CHAIN OF RESPONSIBILITY =====")
    chain = EvasionHandler(0)
    chain.set_next(ArmorHandler(0.25)).set_next(BarrierHandler(20))

    hit = Damage(100)
    chain.handle(hit)
    print("Из 100 урона прошло:", hit.amount)
    print("Барьер поглотил:", hit.absorbed)

    print("\n===== OBSERVER =====")
    hero = (
        Hero.Builder()
        .set_name("Артур")
        .set_hero_class(HeroClass.WARRIOR)
        .set_starter_kit(WarriorKitFactory(catalog))
        .set_level(3)
        .build()
    )

    publisher = GameEventPublisher()
    journal = ExpeditionJournal()
    tracker = AchievementTracker()

    publisher.subscribe(GameEventType.VICTORY, journal)
    publisher.subscribe(GameEventType.DEFEAT, journal)
    publisher.subscribe(GameEventType.VICTORY, tracker)
    publisher.subscribe(GameEventType.LEVEL_UP, tracker)

    example = SimpleNamespace(location="Лес", enemy="Гоблин", loot=None)
    publisher.publish(GameEvent(GameEventType.VICTORY, hero, example))
    print("Записей в журнале:", len(journal.get_entries(hero.name)))
    print("Достижения:", [a.value for a in hero.achievements])

    with TemporaryDirectory() as directory:
        print("\n===== PROXY =====")
        file_repo = FileHeroRepository(
            Path(directory) / "heroes.json", catalog
        )
        file_repo.save(hero)

        print("Без Proxy один объект:",
              file_repo.find_by_name("Артур") is file_repo.find_by_name("Артур"))

        repo = CachingHeroRepository(file_repo)
        saved = repo.find_by_name("Артур")
        print("С Proxy один объект:",
              saved is repo.find_by_name("Артур"))

        print("\n===== FACADE =====")
        game = GameFacade(
            repo,
            [Forest(catalog)],
            Merchant(catalog, ["iron-sword"]),
            publisher,
            journal
        )
        result = game.explore(saved, 0, BalancedTactic())
        print("Экспедиция:", result.location)
        print("Победа:", result.victory)
        print("Записей в журнале:", len(game.get_journal(saved.name)))
        print("Герой сохранён:", file_repo.find_by_name("Артур") is not None)


if __name__ == "__main__":
    main()
