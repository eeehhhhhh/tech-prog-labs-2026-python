from unittest.mock import create_autospec
from types import SimpleNamespace

from labs.lab3.storage.hero_repository import HeroRepository
from labs.lab3.storage.caching_hero_repository import CachingHeroRepository


class TestCachingHeroRepository:

    def test_lazy_loading(self):
        storage = create_autospec(HeroRepository, instance=True)
        cache = CachingHeroRepository(storage)

        assert storage.mock_calls == []

    def test_reads_storage_once(self):
        storage = create_autospec(HeroRepository, instance=True)
        hero = SimpleNamespace(name="Arthur")
        storage.find_all.return_value = [hero]

        cache = CachingHeroRepository(storage)

        assert cache.find_by_name("Arthur") is hero
        assert cache.find_by_name("Arthur") is hero

        storage.find_all.assert_called_once_with()

    def test_empty_storage(self):
        storage = create_autospec(HeroRepository, instance=True)
        storage.find_all.return_value = []

        cache = CachingHeroRepository(storage)

        assert cache.find_by_name("Nobody") is None
        assert cache.find_by_name("Nobody") is None

        storage.find_all.assert_called_once_with()

    def test_find_all(self):
        storage = create_autospec(HeroRepository, instance=True)
        heroes = [
            SimpleNamespace(name="Arthur"),
            SimpleNamespace(name="Merlin"),
        ]
        storage.find_all.return_value = heroes

        cache = CachingHeroRepository(storage)

        assert cache.find_all() == heroes
        assert cache.find_all() == heroes

        storage.find_all.assert_called_once_with()

    def test_save_updates_cache(self):
        storage = create_autospec(HeroRepository, instance=True)
        old_hero = SimpleNamespace(name="Arthur", gold=100)
        new_hero = SimpleNamespace(name="Arthur", gold=200)
        storage.find_all.return_value = [old_hero]

        cache = CachingHeroRepository(storage)

        assert cache.find_by_name("Arthur") is old_hero

        cache.save(new_hero)

        storage.save.assert_called_once_with(new_hero)
        assert cache.find_by_name("Arthur") is new_hero
        storage.find_all.assert_called_once_with()

    def test_save_new_hero(self):
        storage = create_autospec(HeroRepository, instance=True)
        storage.find_all.return_value = []
        cache = CachingHeroRepository(storage)

        hero = SimpleNamespace(name="Arthur")
        cache.save(hero)

        storage.save.assert_called_once_with(hero)
        assert cache.find_by_name("Arthur") is hero