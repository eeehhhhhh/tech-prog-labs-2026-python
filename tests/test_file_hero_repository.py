from labs.lab3.hero.hero import Hero
from labs.lab3.hero.hero_class import HeroClass
from labs.lab3.kit.factories import WarriorKitFactory
from labs.lab3.item.default_catalog import create_default_catalog
from labs.lab3.item.enchantment import SHARP
from labs.lab3.progress.achievement import Achievement
from labs.lab3.storage.file_hero_repository import FileHeroRepository


class TestFileHeroRepository:

    def test_save_and_restore(self, tmp_path):
        catalog = create_default_catalog()
        path = tmp_path / "heroes.json"

        writer = FileHeroRepository(path, catalog)

        original = (
            Hero.Builder()
            .set_name("Arthur")
            .set_hero_class(HeroClass.WARRIOR)
            .set_starter_kit(WarriorKitFactory(catalog))
            .set_level(3)
            .set_experience(35)
            .set_gold(175)
            .set_inventory([catalog.create("iron-sword")])
            .set_achievements([Achievement.FIRST_BLOOD])
            .build()
        )

        original.weapon.enchant(SHARP)

        writer.save(original)

        reader = FileHeroRepository(path, create_default_catalog())
        restored = reader.find_by_name("Arthur")

        assert path.exists()
        assert restored is not None
        assert restored is not original

        assert restored.name == "Arthur"
        assert restored.hero_class == HeroClass.WARRIOR
        assert restored.level == 3
        assert restored.experience == 35
        assert restored.gold == 175

        assert restored.weapon.code == original.weapon.code
        assert restored.armor.code == original.armor.code
        assert SHARP in restored.weapon.enchantments

        assert len(restored.inventory) == 1
        assert restored.inventory[0].code == "iron-sword"
        assert restored.achievements == (Achievement.FIRST_BLOOD,)

    def test_missing_file(self, tmp_path):
        repository = FileHeroRepository(
            tmp_path / "missing.json",
            create_default_catalog()
        )

        assert repository.find_all() == []
        assert repository.find_by_name("Arthur") is None

    def test_empty_file(self, tmp_path):
        path = tmp_path / "heroes.json"
        path.write_text("", encoding="utf-8")

        repository = FileHeroRepository(
            path, create_default_catalog()
        )

        assert repository.find_all() == []